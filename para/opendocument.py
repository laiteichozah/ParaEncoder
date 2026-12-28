"""Edit ODT XML text and clone local styles without rebuilding the ZIP."""
from __future__ import annotations
from copy import deepcopy
from zipfile import ZipFile
from pathlib import Path
from para.word import is_legacy_font, safe_to_migrate_font, UNICODE_FONT, parse_xml
O="{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
S="{urn:oasis:names:tc:opendocument:xmlns:style:1.0}"
T="{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
F="{urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0}"
V="{urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0}"
FONT_ATTRS=(S+"font-name-complex",S+"font-name",S+"font-name-asian",
            S+"font-family-complex",F+"font-family",S+"font-family-asian")
TARGETS={T+"p",T+"h",T+"span",T+"a"}

def convert_odt(input_path: Path,output_path: Path,converter,legacy_converter=None):
    from lxml import etree
    with ZipFile(input_path) as src,ZipFile(output_path,"w") as dst:
        if "content.xml" not in src.namelist():raise ValueError("Invalid ODT document: content XML missing.")
        roots={n:parse_xml(src.read(n)) for n in ("content.xml","styles.xml") if n in src.namelist()}
        styles={};defaults={};faces={}
        for root in roots.values():
            for el in root.iter(S+"font-face"):
                faces[el.get(S+"name")]=el.get(V+"font-family",el.get(S+"name","")).strip("\"'")
            for el in root.iter(S+"style"):styles[el.get(S+"name")]=el
            for el in root.iter(S+"default-style"):defaults[el.get(S+"family")]=el
        def font_for(el):
            family="paragraph" if el.tag in {T+"p",T+"h"} else "text"
            for node in [el,*el.iterancestors()]:
                sid=node.get(T+"style-name");seen=set()
                while sid and sid not in seen:
                    seen.add(sid);st=styles.get(sid)
                    if st is None:break
                    props=st.find(S+"text-properties")
                    if props is not None:
                        for key in FONT_ATTRS:
                            name=props.get(key)
                            if name:return faces.get(name,name).strip("\"'")
                    sid=st.get(S+"parent-style-name")
            default=defaults.get(family)
            if default is not None:
                props=default.find(S+"text-properties")
                if props is not None:
                    for key in FONT_ATTRS:
                        name=props.get(key)
                        if name:return faces.get(name,name).strip("\"'")
            return None
        # Snapshot original font evidence before changing any parent styles.
        nodes={part:[(el,is_legacy_font(font_for(el))) for el in root.iter()
               if el.tag in TARGETS and any(a.tag in {O+"body",S+"header",S+"footer",S+"header-left",S+"footer-left"}
                                            for a in el.iterancestors())] for part,root in roots.items()}
        changes={};counter=0
        for part,root in roots.items():
            changed=False;cache={}
            for el,hint in nodes[part]:
                conv=legacy_converter if hint and legacy_converter else converter
                converted_here=False;safe_font=False
                for node,attr in [(el,"text")]+[(child,"tail") for child in el]:
                    old=getattr(node,attr)
                    if not old:continue
                    new=conv(old)
                    if hint:safe_font |= safe_to_migrate_font(old)
                    if new!=old:setattr(node,attr,new);changed=True;converted_here=True
                if hint and (converted_here or safe_font) and el.tag!=T+"a":
                    original=el.get(T+"style-name")
                    family="paragraph" if el.tag in {T+"p",T+"h"} else "text"
                    key=(original,family)
                    if key not in cache:
                        auto=root.find(O+"automatic-styles")
                        if auto is None:
                            auto=etree.Element(O+"automatic-styles")
                            ix=next((i for i,c in enumerate(root) if c.tag in {O+"body",O+"master-styles"}),len(root))
                            root.insert(ix,auto)
                        decl=root.find(O+"font-face-decls")
                        if decl is None:
                            decl=etree.Element(O+"font-face-decls");root.insert(list(root).index(auto),decl)
                        if not any(f.get(S+"name")==UNICODE_FONT for f in decl.findall(S+"font-face")):
                            f=etree.SubElement(decl,S+"font-face");f.set(S+"name",UNICODE_FONT);f.set(V+"font-family",UNICODE_FONT)
                        base=styles.get(original);new=deepcopy(base) if base is not None else etree.Element(S+"style")
                        counter+=1;name=f"ParaUnicode{counter}"
                        while name in styles:counter+=1;name=f"ParaUnicode{counter}"
                        new.set(S+"name",name);new.set(S+"family",family);new.attrib.pop(S+"display-name",None)
                        props=new.find(S+"text-properties")
                        if props is None:props=etree.SubElement(new,S+"text-properties")
                        for k in FONT_ATTRS:props.set(k,UNICODE_FONT)
                        auto.append(new);styles[name]=new;cache[key]=name
                    el.set(T+"style-name",cache[key]);changed=True
            if changed:changes[part]=etree.tostring(root,encoding="UTF-8",xml_declaration=True)
        for info in src.infolist():dst.writestr(info,changes.get(info.filename,src.read(info.filename)))
        dst.comment=src.comment
