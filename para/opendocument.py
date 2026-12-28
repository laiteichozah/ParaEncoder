"""Edit ODT XML text and clone local styles without rebuilding the ZIP."""
from __future__ import annotations
from copy import deepcopy
from zipfile import ZipFile
from pathlib import Path
from para.word import is_legacy_font, safe_to_migrate_font, UNICODE_FONT, parse_xml
from para.fonts import font_segments, resolve_font
O="{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
S="{urn:oasis:names:tc:opendocument:xmlns:style:1.0}"
T="{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
F="{urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0}"
V="{urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0}"
FONT_ATTRS=(S+"font-name-complex",S+"font-name",S+"font-name-asian",
            S+"font-family-complex",F+"font-family",S+"font-family-asian")
TARGETS={T+"p",T+"h",T+"span",T+"a"}

def convert_odt(input_path: Path,output_path: Path,converter,legacy_converter=None,font_plan=None):
    from lxml import etree
    plan=font_plan or resolve_font()
    with ZipFile(input_path) as src,ZipFile(output_path,"w") as dst:
        if "content.xml" not in src.namelist():raise ValueError("Invalid ODT document: content XML missing.")
        roots={n:parse_xml(src.read(n)) for n in ("content.xml","styles.xml") if n in src.namelist()}
        styles={};defaults={};faces={}
        for root in roots.values():
            for el in root.iter(S+"font-face"):
                faces[el.get(S+"name")]=el.get(V+"font-family",el.get(S+"name","")).strip("\"'")
            for el in root.iter(S+"style"):styles[el.get(S+"name")]=el
            for el in root.iter(S+"default-style"):defaults[el.get(S+"family")]=el
        def font_props(el):
            family="paragraph" if el.tag in {T+"p",T+"h"} else "text"
            props=[]
            for node in [el,*el.iterancestors()]:
                sid=node.get(T+"style-name");seen=set()
                while sid and sid not in seen:
                    seen.add(sid);st=styles.get(sid)
                    if st is None:break
                    child=st.find(S+"text-properties")
                    if child is not None:props.append(child)
                    sid=st.get(S+"parent-style-name")
            default=defaults.get(family)
            if default is not None:
                child=default.find(S+"text-properties")
                if child is not None:props.append(child)
            return props
        def font_evidence(el):
            props=font_props(el);effective={}
            for prop in props:
                for k in FONT_ATTRS:
                    v=prop.get(k)
                    if v:
                        name=faces.get(v,v).strip("\"'")
                        effective.setdefault(k,name)
            hint=next((effective[k] for k in FONT_ATTRS if k in effective),None)
            return is_legacy_font(hint),effective
        # Snapshot evidence before adding inline spans or local styles.
        nodes={part:[(el,*font_evidence(el)) for el in root.iter()
               if el.tag in TARGETS and any(a.tag in {O+"body",S+"header",S+"footer",S+"header-left",S+"footer-left"}
                                            for a in el.iterancestors())] for part,root in roots.items()}
        changes={};counter=0
        for part,root in roots.items():
            changed=False;cache={}
            def local_style(original,family,target,*,inline=False):
                nonlocal counter
                key=(original,family,target,inline)
                if key in cache:return cache[key]
                auto=root.find(O+"automatic-styles")
                if auto is None:
                    auto=etree.Element(O+"automatic-styles")
                    ix=next((i for i,c in enumerate(root) if c.tag in {O+"body",O+"master-styles"}),len(root))
                    root.insert(ix,auto)
                decl=root.find(O+"font-face-decls")
                if decl is None:
                    decl=etree.Element(O+"font-face-decls");root.insert(list(root).index(auto),decl)
                # A document may use the desired family under another font-face alias.
                face_name=next((f.get(S+"name") for f in decl.findall(S+"font-face")
                                if f.get(V+"font-family","").strip("\"'")==target),None)
                if not face_name:
                    face_name=target
                    existing={f.get(S+"name") for f in decl.findall(S+"font-face")}
                    n=1
                    while face_name in existing:
                        face_name=f"{target} {n}";n+=1
                    f=etree.SubElement(decl,S+"font-face");f.set(S+"name",face_name);f.set(V+"font-family",target)
                base=styles.get(original)
                new=deepcopy(base) if base is not None and not inline else etree.Element(S+"style")
                counter+=1;name=f"ParaUnicode{counter}"
                while name in styles:counter+=1;name=f"ParaUnicode{counter}"
                new.set(S+"name",name);new.set(S+"family",family);new.attrib.pop(S+"display-name",None)
                props=new.find(S+"text-properties")
                if props is None:props=etree.SubElement(new,S+"text-properties")
                for k in FONT_ATTRS:
                    # Local text spans affect only the script segment. Preserve
                    # inherited paragraph and formatting on their parent.
                    existing=props.get(k)
                    if inline or not existing or is_legacy_font(faces.get(existing,existing).strip("\"'")) or k in (S+"font-name-complex",S+"font-family-complex"):
                        props.set(k,face_name if "font-name" in k else target)
                auto.append(new);styles[name]=new;cache[key]=name
                return name
            def target_for(kind,effective):
                if kind=="myanmar":return plan.myanmar
                keys={
                    "latin":(S+"font-name",F+"font-family"),
                    "han":(S+"font-name-asian",S+"font-family-asian"),
                    "devanagari":(S+"font-name-complex",S+"font-family-complex"),
                    "thai":(S+"font-name-complex",S+"font-family-complex"),
                }.get(kind)
                if not keys:return None
                original=next((effective[k] for k in keys if k in effective),None)
                # Leave a good inherited font untouched.
                return None if original and not is_legacy_font(original) else plan.for_script(kind)
            def insert_spans(el,node,attr,segments,effective):
                index=0 if attr=="text" else el.index(node)+1
                holder=node;holder_attr=attr
                setattr(holder,holder_attr,None)
                added=False
                for kind,value in segments:
                    target=target_for(kind,effective)
                    if target:
                        span=etree.Element(T+"span")
                        span.set(T+"style-name",local_style(None,"text",target,inline=True))
                        span.text=value;el.insert(index,span);index+=1
                        holder=span;holder_attr="tail";added=True
                    else:
                        setattr(holder,holder_attr,(getattr(holder,holder_attr) or "")+value)
                return added
            for el,hint,effective in nodes[part]:
                conv=legacy_converter if hint and legacy_converter else converter
                work=[]
                for node,attr in [(el,"text")]+[(child,"tail") for child in list(el)]:
                    old=getattr(node,attr)
                    if not old:continue
                    new=conv(old)
                    if new!=old:setattr(node,attr,new);changed=True
                    if hint:work.append((node,attr,font_segments(old,new)))
                if not work or not hint:continue
                good=[item for item in work if item[2] is not None]
                kinds={kind for _,_,segments in good for kind,value in segments if value}
                if "myanmar" not in kinds:continue
                if (len(el)==0 and len(good)==len(work) and kinds=={"myanmar"} and el.tag!=T+"a"):
                    original=el.get(T+"style-name");family="paragraph" if el.tag in {T+"p",T+"h"} else "text"
                    el.set(T+"style-name",local_style(original,family,plan.myanmar));changed=True
                else:
                    for node,attr,segments in good:
                        if any(kind=="myanmar" for kind,_ in segments):
                            changed |= insert_spans(el,node,attr,segments,effective)
            if changed:changes[part]=etree.tostring(root,encoding="UTF-8",xml_declaration=True)
        for info in src.infolist():dst.writestr(info,changes.get(info.filename,src.read(info.filename)))
        dst.comment=src.comment
