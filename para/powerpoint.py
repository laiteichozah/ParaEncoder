"""Surgical PowerPoint text conversion; preserve all unrelated archive parts."""
from __future__ import annotations
from pathlib import Path
from zipfile import ZipFile
import re
from copy import deepcopy
from para.word import parse_xml, is_legacy_font, safe_to_migrate_font, UNICODE_FONT
from para.detect import MYANMAR_RUN, detect_legacy_font_run
from para.fonts import font_segments, resolve_font

A='{http://schemas.openxmlformats.org/drawingml/2006/main}'
PART=re.compile(r'ppt/(?:slides/slide[0-9]+|notesSlides/notesSlide[0-9]+)\.xml')
FONT_TAGS=('latin','ea','cs')


def check_presentation(z):
    names=set(z.namelist())
    if 'ppt/presentation.xml' not in names or '[Content_Types].xml' not in names:
        raise ValueError('Invalid PowerPoint document: presentation XML missing.')
    if any(name.lower().endswith('vbaproject.bin') for name in names):
        raise ValueError('Macro-enabled presentations are not supported safely.')
    if len(z.infolist())!=len(names):raise ValueError('Duplicate archive entries are not supported.')


def font_sources(run):
    rpr=run.find(A+'rPr')
    if rpr is not None:yield rpr
    paragraph=next(run.iterancestors(A+'p'),None)
    if paragraph is not None:
        default=paragraph.find(A+'pPr/'+A+'defRPr')
        if default is not None:yield default


def legacy_hint(run):
    # A direct Latin face must not obscure an inherited complex-script font.
    return any(is_legacy_font(name) for name in effective_fonts(run).values())


def effective_fonts(run):
    slots={}
    for source in font_sources(run):
        for tag in FONT_TAGS:
            item=source.find(A+tag)
            if tag not in slots and item is not None and item.get("typeface"):
                slots[tag]=item.get("typeface")
    return slots


def migrate_font(run,target=UNICODE_FONT,*,script="myanmar",effective=None):
    from lxml import etree
    rpr=run.find(A+'rPr')
    if rpr is None:rpr=etree.Element(A+'rPr');run.insert(0,rpr)
    # DrawingML requires font elements before hyperlinks and extension lists.
    order={'latin':0,'ea':1,'cs':2,'sym':3,'hlinkClick':4,'hlinkMouseOver':5,'rtl':6,'extLst':7}
    effective=effective or {}
    for tag in FONT_TAGS:
        item=rpr.find(A+tag)
        if item is None:
            item=etree.Element(A+tag)
            next_index=next((i for i,child in enumerate(rpr) if order.get(child.tag.split('}')[-1],-1)>order[tag]),len(rpr))
            rpr.insert(next_index,item)
        current=item.get('typeface') or effective.get(tag)
        if (script=='myanmar' and tag=='cs') or not current or is_legacy_font(current):
            item.set('typeface',target)
        elif not item.get('typeface'):
            item.set('typeface',current)


def set_script_font(run,kind,plan,effective):
    if kind=="myanmar":
        migrate_font(run,plan.myanmar,script=kind,effective=effective);return
    slot={"latin":"latin","han":"ea","devanagari":"cs","thai":"cs"}.get(kind)
    if slot:
        existing=effective.get(slot)
        target=existing if existing and not is_legacy_font(existing) else plan.for_script(kind)
        if target:migrate_font(run,target,script=kind,effective=effective)


def split_run(run,segments,plan,effective):
    if any(child.tag not in {A+'rPr',A+'t'} for child in run):return False
    if len(run.findall(A+'t'))!=1:return False
    parent=run.getparent()
    if parent is None:return False
    ix=parent.index(run)
    for kind,value in segments:
        clone=deepcopy(run);clone.find(A+'t').text=value
        set_script_font(clone,kind,plan,effective)
        parent.insert(ix,clone);ix+=1
    parent.remove(run);return True


def read_pptx_text(path: Path):
    text=[]
    with ZipFile(path) as z:
        check_presentation(z)
        for name in z.namelist():
            if PART.fullmatch(name):
                root=parse_xml(z.read(name));text.extend(t.text for t in root.iter(A+'t') if t.text)
    return '\n'.join(text)


def convert_pptx(source: Path, target: Path, converter, legacy_converter=None,font_plan=None):
    from lxml import etree
    plan=font_plan or resolve_font()
    with ZipFile(source) as src,ZipFile(target,'w') as dst:
        check_presentation(src)
        for info in src.infolist():
            data=src.read(info.filename)
            if PART.fullmatch(info.filename):
                root=parse_xml(data);changed=False
                for run in list(root.iter(A+'r')):
                    hint=legacy_hint(run);convert=legacy_converter if hint and legacy_converter else converter
                    effective=effective_fonts(run);node_plans=[]
                    for node in run.findall(A+'t'):
                        if not node.text:continue
                        original=node.text;result=convert(original)
                        if result!=original:node.text=result;changed=True
                        if hint:node_plans.append(font_segments(original,result))
                    if not hint or not node_plans or any(x is None for x in node_plans):continue
                    kinds={kind for segments in node_plans for kind,value in segments if value}
                    if "myanmar" not in kinds:continue
                    if kinds=={"myanmar"}:
                        migrate_font(run,plan.myanmar,effective=effective);changed=True
                    elif len(node_plans)==1 and split_run(run,node_plans[0],plan,effective):
                        changed=True
                if changed:data=etree.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
            dst.writestr(info,data)
        dst.comment=src.comment
