"""Edit text and legacy font metadata in OOXML without rebuilding runs."""
from __future__ import annotations
import re
from pathlib import Path
from zipfile import ZipFile
from para.detect import MYANMAR_RUN, detect_legacy_font_run

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PART = re.compile(r"word/(?:document|header[0-9]+|footer[0-9]+|footnotes|endnotes|comments)\.xml")
FONT_KEYS = ("cs", "hAnsi", "ascii", "eastAsia")
LEGACY_FONTS = {"zawgyi","zawgyione","zawgyione2008","zawgyione2009","zawgyi2008","zawgyi2009"}
UNICODE_FONT = "Noto Sans Myanmar"

def is_legacy_font(name):
    return bool(name and re.sub(r"[^a-z0-9]", "", name.lower()) in LEGACY_FONTS)

def safe_to_migrate_font(text):
    labels=[detect_legacy_font_run(m.group()) for m in MYANMAR_RUN.finditer(text)]
    return bool(labels) and all(x in {"zawgyi","unicode"} for x in labels)

def parse_xml(data):
    from lxml import etree
    root=etree.fromstring(data,parser=etree.XMLParser(resolve_entities=False,no_network=True,load_dtd=False))
    if root.getroottree().docinfo.doctype:
        raise ValueError("Office XML DTDs are not supported.")
    return root

def _fonts(rpr):
    return None if rpr is None else rpr.find(W+"rFonts")

def _style_id(el, path):
    s=el.find(path)
    return None if s is None else s.get(W+"val")

def _style_fonts(styles,sid):
    seen=set()
    while sid and sid not in seen:
        seen.add(sid);st=styles.get(sid)
        if st is None:break
        fonts=_fonts(st.find(W+"rPr"))
        if fonts is not None:yield fonts
        sid=_style_id(st,W+"basedOn")

def _run_font(run,styles,default_style,default_fonts):
    maps=[];rpr=run.find(W+"rPr");direct=_fonts(rpr)
    if direct is not None:maps.append(direct)
    if rpr is not None:maps.extend(_style_fonts(styles,_style_id(rpr,W+"rStyle")))
    para=next(run.iterancestors(W+"p"),None)
    if para is not None:
        ppr=para.find(W+"pPr")
        pid=_style_id(ppr,W+"pStyle") if ppr is not None else None
        maps.extend(_style_fonts(styles,pid or default_style))
    if default_fonts is not None:maps.append(default_fonts)
    for fonts in maps:
        for key in FONT_KEYS:
            name=fonts.get(W+key)
            if name:return name
            if fonts.get(W+key+"Theme"):break
    return None

def _set_unicode_font(run):
    from lxml import etree
    rpr=run.find(W+"rPr")
    if rpr is None:
        rpr=etree.Element(W+"rPr");run.insert(0,rpr)
    fonts=_fonts(rpr)
    if fonts is None:
        fonts=etree.Element(W+"rFonts");rpr.insert(0,fonts)
    for key in FONT_KEYS:
        if is_legacy_font(fonts.get(W+key)) or key=="cs" or not fonts.get(W+key):
            fonts.set(W+key,UNICODE_FONT);fonts.attrib.pop(W+key+"Theme",None)

def read_word_text(path: Path):
    lines=[]
    with ZipFile(path) as z:
        if "word/document.xml" not in z.namelist():raise ValueError("Invalid Word document: main XML part missing.")
        for name in z.namelist():
            if PART.fullmatch(name):
                for p in parse_xml(z.read(name)).iter(W+"p"):
                    value="".join(t.text or "" for t in p.iter(W+"t")
                                  if next(t.iterancestors(W+"p"),None) is p)
                    if value:lines.append(value)
    return "\n".join(lines)

def convert_word(input_path: Path,output_path: Path,converter,legacy_converter=None):
    from lxml import etree
    with ZipFile(input_path) as src,ZipFile(output_path,"w") as dst:
        if "word/document.xml" not in src.namelist():raise ValueError("Invalid Word document: main XML part missing.")
        styles={};default_style=None;default_fonts=None
        if "word/styles.xml" in src.namelist():
            root=parse_xml(src.read("word/styles.xml"))
            for st in root.findall(W+"style"):
                styles[st.get(W+"styleId")]=st
                if st.get(W+"type")=="paragraph" and st.get(W+"default") in {"1","true"}:
                    default_style=st.get(W+"styleId")
            default_fonts=root.find(W+"docDefaults/"+W+"rPrDefault/"+W+"rPr/"+W+"rFonts")
        for info in src.infolist():
            data=src.read(info.filename)
            if PART.fullmatch(info.filename):
                root=parse_xml(data);changed=False
                for run in root.iter(W+"r"):
                    hint=is_legacy_font(_run_font(run,styles,default_style,default_fonts))
                    convert=legacy_converter if hint and legacy_converter else converter
                    any_changed=False;safe_unicode=False;protected_unknown=False
                    for node in run.findall(W+"t"):
                        original=node.text
                        if not original:continue
                        result=convert(original)
                        if hint:
                            labels=[detect_legacy_font_run(m.group()) for m in MYANMAR_RUN.finditer(original)]
                            safe_unicode |= bool(labels) and all(x in {"zawgyi","unicode"} for x in labels)
                            protected_unknown |= "unknown" in labels
                        if result!=original:node.text=result;changed=True;any_changed=True
                    if hint and (any_changed or (safe_unicode and not protected_unknown)):
                        _set_unicode_font(run);changed=True
                if changed:data=etree.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
            dst.writestr(info,data)
        dst.comment=src.comment
