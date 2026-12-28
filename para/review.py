"""Read-only manual review findings with format-specific stable locations."""
from __future__ import annotations
from pathlib import Path
from zipfile import ZipFile
import posixpath
from para.detect import MYANMAR_RUN, detect_run, detect_legacy_font_run
from para.handlers import PLAIN_TEXT_EXTENSIONS, is_verifiable
from para.odf_verify import odf_units, is_verify_only, SCOPES, LIMITATION
from para.word import W, PART as WORD_PART, parse_xml, is_legacy_font, _run_font
from para.powerpoint import A, PART as PPT_PART, legacy_hint, check_presentation

MAX_FINDINGS=500
R='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
P='{http://schemas.openxmlformats.org/presentationml/2006/main}'


def _word_units(path):
    with ZipFile(path) as z:
        if 'word/document.xml' not in z.namelist():raise ValueError('Word document XML missing.')
        styles={};default_style=None;default_fonts=None
        if 'word/styles.xml' in z.namelist():
            root=parse_xml(z.read('word/styles.xml'))
            for el in root.findall(W+'style'):
                styles[el.get(W+'styleId')]=el
                if el.get(W+'type')=='paragraph' and el.get(W+'default') in ('1','true'):default_style=el.get(W+'styleId')
            default_fonts=root.find(W+'docDefaults/'+W+'rPrDefault/'+W+'rPr/'+W+'rFonts')
        for part in z.namelist():
            if not WORD_PART.fullmatch(part):continue
            root=parse_xml(z.read(part))
            for n,p in enumerate(root.iter(W+'p'),1):
                runs=[r for r in p.iter(W+'r') if next(r.iterancestors(W+'p'),None) is p]
                for rn,run in enumerate(runs,1):
                    hint=is_legacy_font(_run_font(run,styles,default_style,default_fonts))
                    for tn,node in enumerate(run.findall(W+'t'),1):
                        if node.text:yield node.text,hint,{'part':part,'paragraph':n,'run':rn,'text_node':tn,'location':f'{part}: paragraph {n}, run {rn}, text {tn}'}


def _excel_units(path):
    from openpyxl import load_workbook
    from openpyxl.cell.rich_text import CellRichText,TextBlock
    wb=load_workbook(path,data_only=False,keep_vba=False,rich_text=True)
    try:
        for sheet in wb.worksheets:
            for row in sheet.iter_rows():
                for cell in row:
                    loc={'sheet':sheet.title,'cell':cell.coordinate,'location':f'{sheet.title}!{cell.coordinate}'}
                    if cell.data_type!='f' and isinstance(cell.value,str):yield cell.value,is_legacy_font(cell.font.name),loc
                    elif cell.data_type!='f' and isinstance(cell.value,CellRichText):
                        for idx,block in enumerate(cell.value,1):
                            value=block.text if isinstance(block,TextBlock) else str(block)
                            name=(block.font.rFont if isinstance(block,TextBlock) else None) or cell.font.name
                            if value:yield value,is_legacy_font(name),{**loc,'run':idx,'location':loc['location']+f' (rich text run {idx})'}
                    if cell.comment and cell.comment.text:
                        yield cell.comment.text,False,{**loc,'location':loc['location']+' (comment)'}
            for attr,sides in [('oddHeader',('left','center','right')),('oddFooter',('center',))]:
                header=getattr(sheet,attr,None)
                for side in sides:
                    value=getattr(getattr(header,side,None),'text',None)
                    if value:yield value,False,{'sheet':sheet.title,'location':f'{sheet.title}: {attr} {side}'}
    finally:wb.close()


def _relationships(z,part):
    parent=posixpath.dirname(part);relname=posixpath.join(parent,'_rels',posixpath.basename(part)+'.rels')
    if relname not in z.namelist():return {}
    links={}
    for el in parse_xml(z.read(relname)):
        target=el.get('Target','')
        if not target or el.get('TargetMode')=='External':continue
        dest=posixpath.normpath(target.lstrip('/') if target.startswith('/') else posixpath.join(parent,target))
        if dest in z.namelist():links[el.get('Id')]=(dest,el.get('Type',''))
    return links


def _ppt_units(path):
    with ZipFile(path) as z:
        check_presentation(z);presentation=parse_xml(z.read('ppt/presentation.xml'));rels=_relationships(z,'ppt/presentation.xml');slide_order={};notes_order={}
        ids=presentation.find(P+'sldIdLst')
        if ids is not None:
            for number,el in enumerate(ids.findall(P+'sldId'),1):
                part,kind=rels.get(el.get(R+'id'),('',''))
                if not part or not kind.endswith('/slide'):continue
                slide_order[part]=number
                for target,kind in _relationships(z,part).values():
                    if kind.endswith('/notesSlide'):notes_order[target]=number
        for part in z.namelist():
            if not PPT_PART.fullmatch(part):continue
            root=parse_xml(z.read(part));number=slide_order.get(part) or notes_order.get(part);kind='speaker notes' if 'notesSlides/' in part else 'slide text'
            for index,run in enumerate(root.iter(A+'r'),1):
                for tn,node in enumerate(run.findall(A+'t'),1):
                    if not node.text:continue
                    loc=f'Slide {number}, {kind}, text run {index}, node {tn}' if number else f'{part}, text run {index}, node {tn}'
                    yield node.text,legacy_hint(run),{'slide':number,'part':part,'run':index,'text_node':tn,'location':loc}


def _odt_units(path):
    from para.opendocument import O,S,T,V,FONT_ATTRS,TARGETS
    with ZipFile(path) as z:
        if 'content.xml' not in z.namelist():raise ValueError('ODT content XML missing.')
        roots={part:parse_xml(z.read(part)) for part in ('content.xml','styles.xml') if part in z.namelist()}
        styles={};defaults={};faces={}
        for root in roots.values():
            for el in root.iter(S+'font-face'):faces[el.get(S+'name')]=el.get(V+'font-family',el.get(S+'name','')).strip("\"'")
            for el in root.iter(S+'style'):styles[el.get(S+'name')]=el
            for el in root.iter(S+'default-style'):defaults[el.get(S+'family')]=el
        def hint(el):
            for node in [el,*el.iterancestors()]:
                sid=node.get(T+'style-name');seen=set()
                while sid and sid not in seen:
                    seen.add(sid);style=styles.get(sid)
                    if style is None:break
                    props=style.find(S+'text-properties')
                    if props is not None:
                        for key in FONT_ATTRS:
                            value=props.get(key)
                            if value:return is_legacy_font(faces.get(value,value))
                    sid=style.get(S+'parent-style-name')
            default=defaults.get('paragraph' if el.tag in (T+'p',T+'h') else 'text')
            if default is not None:
                props=default.find(S+'text-properties')
                if props is not None:
                    for key in FONT_ATTRS:
                        value=props.get(key)
                        if value:return is_legacy_font(faces.get(value,value))
            return False
        for part,root in roots.items():
            paragraphs=[el for el in root.iter() if el.tag in (T+'p',T+'h')];indices={el:i for i,el in enumerate(paragraphs,1)}
            for index,el in enumerate(root.iter(),1):
                if el.tag not in TARGETS or not any(a.tag in {O+'body',S+'header',S+'footer',S+'header-left',S+'footer-left'} for a in el.iterancestors()):continue
                para=el if el in indices else next((a for a in el.iterancestors() if a in indices),None);n=indices.get(para)
                for segment,(node,attr) in enumerate([(el,'text')]+[(child,'tail') for child in el],1):
                    value=getattr(node,attr)
                    if value:yield value,hint(el),{'part':part,'paragraph':n,'element':index,'segment':segment,'location':f'{part}: paragraph {n}, element {index}, segment {segment}'}


def _plain_units(path):
    with path.open('r',encoding='utf-8-sig',newline='') as stream:
        for line,value in enumerate(stream,1):yield value,False,{'line':line,'location':f'Line {line}'}


def review_file(path: str, *, show_text=False, max_findings=MAX_FINDINGS):
    """Return bounded locations, not source excerpts unless explicitly requested."""
    source=Path(path);ext=source.suffix.lower();limit=min(MAX_FINDINGS,max(1,int(max_findings)))
    report={'path':str(source),'status':'ok','finding_count':0,'findings':[],'truncated':False,
            'scope':'Office text runs or raw text lines; Word/ODT paragraph indices are not page numbers.',
            'limitation':'Heuristic detection; unknown text may be valid ethnic-language Unicode. Unexamined content is not certified.'}
    units={'.docx':_word_units,'.xlsx':_excel_units,'.xlsm':_excel_units,'.pptx':_ppt_units,'.odt':_odt_units}
    try:
        if not source.is_file() or not is_verifiable(source):raise ValueError('Missing or unsupported input.')
        if is_verify_only(source):
            report['scope']=SCOPES[ext]+'; stored-cell indices are XML order, not A1 coordinates.' if ext=='.ods' else SCOPES[ext]
            report['limitation']+=' '+LIMITATION
            iterator=odf_units(source)
        else:
            iterator=units.get(ext,_plain_units)(source)
        for text,legacy,location in iterator:
            for m in MYANMAR_RUN.finditer(text):
                label=(detect_legacy_font_run if legacy else detect_run)(m.group())
                if label not in ('zawgyi','unknown'):continue
                report['finding_count']+=1
                if len(report['findings'])>=limit:report['truncated']=True;continue
                item={**location,'offset':m.start()+1,'length':len(m.group()),'label':label,'legacy_font_hint':legacy}
                if 'line' in item:item['column']=m.start()+1;item['location']+=f', column {item["column"]}'
                item['reason']='Possible Zawgyi' if label=='zawgyi' else 'Ambiguous script; may be valid ethnic-language Unicode'
                if show_text:item['text']=m.group()[:200]
                report['findings'].append(item)
        if report['finding_count']:report['status']='review_required'
    except Exception as exc:
        report['status']='failed';report['error']=f'{type(exc).__name__}: {exc}'
    return report
