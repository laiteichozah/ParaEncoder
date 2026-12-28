"""Edit text and legacy font metadata in OOXML without rebuilding runs."""
from __future__ import annotations
import re
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile
from para.detect import MYANMAR_RUN, detect_legacy_font_run
from para.fonts import is_legacy_font, safe_to_migrate_font, font_segments, resolve_font, MYANMAR_DEFAULT, LEGACY_FONTS

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PART = re.compile(r"word/(?:document|header[0-9]+|footer[0-9]+|footnotes|endnotes|comments)\.xml")
FONT_KEYS = ("cs", "hAnsi", "ascii", "eastAsia")
UNICODE_FONT = MYANMAR_DEFAULT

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

def _font_maps(run,styles,default_style,default_fonts):
    maps=[];rpr=run.find(W+"rPr");direct=_fonts(rpr)
    if direct is not None:maps.append(direct)
    if rpr is not None:maps.extend(_style_fonts(styles,_style_id(rpr,W+"rStyle")))
    para=next(run.iterancestors(W+"p"),None)
    if para is not None:
        ppr=para.find(W+"pPr")
        pid=_style_id(ppr,W+"pStyle") if ppr is not None else None
        maps.extend(_style_fonts(styles,pid or default_style))
    if default_fonts is not None:maps.append(default_fonts)
    return maps

def _run_font(run,styles,default_style,default_fonts):
    # Resolve each font slot across its own inheritance chain first.
    # A direct Latin face does not hide an inherited Myanmar complex font.
    slots=_effective_slots(_font_maps(run,styles,default_style,default_fonts))
    return next((slots[key] for key in FONT_KEYS if key in slots),None)

def _effective_slots(maps):
    slots={}
    for key in FONT_KEYS:
        for fonts in maps:
            val=fonts.get(W+key)
            theme=fonts.get(W+key+"Theme")
            if val:
                slots[key]=val;break
            if theme:
                slots[key]="theme:"+theme;break
    return slots

def _set_unicode_font(run,target=UNICODE_FONT,*,script="myanmar",effective=None):
    from lxml import etree
    rpr=run.find(W+"rPr")
    if rpr is None:
        rpr=etree.Element(W+"rPr");run.insert(0,rpr)
    fonts=_fonts(rpr)
    if fonts is None:
        fonts=etree.Element(W+"rFonts");rpr.insert(0,fonts)
    effective=effective or {}
    for key in FONT_KEYS:
        current=fonts.get(W+key) or effective.get(key)
        if (script=="myanmar" and key=="cs") or not current or is_legacy_font(current):
            fonts.set(W+key,target);fonts.attrib.pop(W+key+"Theme",None)

def _set_script_font(run,kind,plan,effective):
    if kind=="myanmar":
        _set_unicode_font(run,plan.myanmar,script=kind,effective=effective);return
    slot={"latin":"ascii","han":"eastAsia","devanagari":"cs","thai":"cs"}.get(kind)
    if slot:
        existing=effective.get(slot)
        # Leave theme/nonlegacy font declarations intact when they already own this script.
        target=existing if existing and not existing.startswith("theme:") and not is_legacy_font(existing) else plan.for_script(kind)
        if target:
            _set_unicode_font(run,target,script=kind,effective=effective)

def _replace_simple_run(run,segments,plan,effective):
    # Split only text-only runs. Keep tabs, fields, drawings and other complex
    # run children intact instead of speculatively rebuilding them.
    if any(child.tag not in {W+"rPr",W+"t"} for child in run):
        return False
    texts=run.findall(W+"t")
    if len(texts)!=1:return False
    parent=run.getparent()
    if parent is None:return False
    index=parent.index(run)
    for kind,value in segments:
        clone=deepcopy(run)
        node=clone.find(W+"t");node.text=value
        if value and (value[0].isspace() or value[-1].isspace()):
            node.set("{http://www.w3.org/XML/1998/namespace}space","preserve")
        _set_script_font(clone,kind,plan,effective)
        parent.insert(index,clone);index+=1
    parent.remove(run)
    return True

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

def convert_word(input_path: Path,output_path: Path,converter,legacy_converter=None,font_plan=None):
    from lxml import etree
    plan=font_plan or resolve_font()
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
                for run in list(root.iter(W+"r")):
                    hint=is_legacy_font(_run_font(run,styles,default_style,default_fonts))
                    convert=legacy_converter if hint and legacy_converter else converter
                    effective=_effective_slots(_font_maps(run,styles,default_style,default_fonts))
                    node_plans=[]
                    for node in run.findall(W+"t"):
                        original=node.text
                        if not original:continue
                        result=convert(original)
                        if result!=original:node.text=result;changed=True
                        if hint:node_plans.append(font_segments(original,result))
                    if not hint or not node_plans or any(x is None for x in node_plans):continue
                    kinds={kind for segments in node_plans for kind,value in segments if value}
                    if "myanmar" not in kinds:continue
                    if kinds=={"myanmar"}:
                        _set_unicode_font(run,plan.myanmar,effective=effective);changed=True
                    elif len(node_plans)==1 and _replace_simple_run(run,node_plans[0],plan,effective):
                        changed=True
                if changed:data=etree.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)
            dst.writestr(info,data)
        dst.comment=src.comment
