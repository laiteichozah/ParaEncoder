"""Surgical PowerPoint text conversion; preserve all unrelated archive parts."""
from __future__ import annotations
from pathlib import Path
from zipfile import ZipFile
import re
from para.word import parse_xml, is_legacy_font, safe_to_migrate_font, UNICODE_FONT
from para.detect import MYANMAR_RUN, detect_legacy_font_run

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
    for source in font_sources(run):
        fonts=[source.find(A+tag) for tag in ('cs','ea','latin')]
        names=[item.get('typeface') for item in fonts if item is not None and item.get('typeface')]
        if names:return any(is_legacy_font(name) for name in names)
    return False


def migrate_font(run):
    from lxml import etree
    rpr=run.find(A+'rPr')
    if rpr is None:rpr=etree.Element(A+'rPr');run.insert(0,rpr)
    # DrawingML requires font elements before hyperlinks and extension lists.
    order={'latin':0,'ea':1,'cs':2,'sym':3,'hlinkClick':4,'hlinkMouseOver':5,'rtl':6,'extLst':7}
    for tag in FONT_TAGS:
        item=rpr.find(A+tag)
        if item is None:
            item=etree.Element(A+tag)
            next_index=next((i for i,child in enumerate(rpr) if order.get(child.tag.split('}')[-1],-1)>order[tag]),len(rpr))
            rpr.insert(next_index,item)
        if tag=='cs' or not item.get('typeface') or is_legacy_font(item.get('typeface')):
            item.set('typeface',UNICODE_FONT)


def read_pptx_text(path: Path):
    text=[]
    with ZipFile(path) as z:
        check_presentation(z)
        for name in z.namelist():
            if PART.fullmatch(name):
                root=parse_xml(z.read(name));text.extend(t.text for t in root.iter(A+'t') if t.text)
    return '\n'.join(text)


def convert_pptx(source: Path, target: Path, converter, legacy_converter=None):
    from lxml import etree
    with ZipFile(source) as src,ZipFile(target,'w') as dst:
        check_presentation(src)
        for info in src.infolist():
            data=src.read(info.filename)
            if PART.fullmatch(info.filename):
                root=parse_xml(data);changed=False
                for run in root.iter(A+'r'):
                    hint=legacy_hint(run);convert=legacy_converter if hint and legacy_converter else converter
                    for node in run.findall(A+'t'):
                        if not node.text:continue
                        original=node.text;result=convert(original)
                        if result!=original:node.text=result;changed=True
                        # Avoid changing a mixed or ambiguous minority-script run's font.
                        if hint and safe_to_migrate_font(original):
                            migrate_font(run);changed=True
                if changed:data=etree.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
            dst.writestr(info,data)
        dst.comment=src.comment
