"""Read-only, format-aware localization and encoding verification."""
from __future__ import annotations
import csv
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

from para.detect import MYANMAR_RUN,detect_run
from para.handlers import is_verifiable,get_handler,PlainTextHandler
from para.odf_verify import is_verify_only,odf_units,SCOPES,LIMITATION

def report_message(zawgyi: int, unicode: int, unknown: int) -> str:
    if not (zawgyi or unicode or unknown):
        return "No Myanmar text found; nothing to convert."
    if zawgyi:
        return "Zawgyi text detected; conversion recommended." if not unknown else "Zawgyi and uncertain text detected; uncertain runs may be legitimate Shan, Mon, Karen or other Myanmar-script Unicode. Please review manually."
    if unknown:
        return "Unknown or ambiguous Myanmar text. This may be legitimate Shan, Mon, Karen (including Pwo Karen), another Myanmar-script language, or Zawgyi. Please review manually; no automatic conversion."
    return "Already Unicode; no conversion needed."

def _values(obj,seen=None):
    """Extract string values only, without treating translation keys as content."""
    seen=set() if seen is None else seen
    if isinstance(obj,str):
        yield obj
    elif isinstance(obj,(dict,list)):
        if id(obj) in seen:return
        seen.add(id(obj))
        for value in obj.values() if isinstance(obj,dict) else obj:
            yield from _values(value,seen)

def _json_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise ValueError(f"Duplicate JSON key: {key}")
        result[key]=value
    return result

def _xml_values(raw,ext):
    if re.search(r"<!\s*(DOCTYPE|ENTITY)\b",raw,re.I):
        raise ValueError("DTD/entity declarations are not checked for safety.")
    root=ET.fromstring(raw)
    def name(element): return element.tag.rsplit("}",1)[-1]
    if ext in (".xlf",".xliff",".sdlxliff"):
        if name(root)!="xliff":raise ValueError("Expected an XLIFF root element.")
        return ["".join(e.itertext()) for e in root.iter() if name(e)=="target"]
    if ext==".resx":
        if name(root)!="root":raise ValueError("Expected a RESX root element.")
        return ["".join(e.itertext()) for e in root.iter() if name(e)=="value"]
    if ext==".ts":
        if name(root)!="TS":raise ValueError("Expected a Qt TS root element.")
        return ["".join(e.itertext()) for e in root.iter() if name(e)=="translation"]
    return list(root.itertext())

def _js_check(raw,ext):
    node=shutil.which("node")
    if not node:
        return "unavailable","Node.js not installed; JavaScript syntax not checked."
    # Parsing only, never execute code or load project scripts.
    env=dict(os.environ)
    env.pop("NODE_OPTIONS",None)
    env.pop("NODE_PATH",None)
    modes=["module"] if ext==".mjs" else ["commonjs"] if ext==".cjs" else ["commonjs","module"]
    errors=[]
    for mode in modes:
        result=subprocess.run([node,"--check","--input-type="+mode],input=raw,text=True,
                              capture_output=True,timeout=15,env=env)
        if result.returncode==0:return "passed","JavaScript syntax parsed; source text scanned without execution."
        errors.append(result.stderr.splitlines()[-1] if result.stderr else "Syntax error")
    return "failed","JavaScript syntax error."

def verify_file(path: str) -> dict:
    source=Path(path)
    ext=source.suffix.lower()
    result={"path":str(source),"extension":ext,"supported":False,
            "format":None,"syntax":"not_checked","scope":"text",
            "zawgyi_runs":0,"unicode_runs":0,"unknown_runs":0,"warnings":[],"message":""}
    if not source.is_file() or not is_verifiable(source):
        result["message"]="Unsupported file type or file not found."
        return result
    result["supported"]=True
    try:
        if is_verify_only(source):
            values=[value for value, _, _ in odf_units(source)]
            result.update(format=ext[1:],syntax="passed",scope=SCOPES[ext])
            result["warnings"].append(LIMITATION)
            for value in values:
                for m in MYANMAR_RUN.finditer(value):
                    result[detect_run(m.group())+"_runs"]+=1
            result["message"]=report_message(result["zawgyi_runs"],result["unicode_runs"],result["unknown_runs"])
            if result["zawgyi_runs"]:
                result["message"]="Zawgyi-like text detected; use manual review. This format is verification-only."
                if result["unknown_runs"]:
                    result["message"]+=" Uncertain runs may be legitimate Shan, Mon, Karen or other Myanmar-script Unicode."
            return result
        handler=get_handler(source)
        if not isinstance(handler,PlainTextHandler):
            # Use the same format/font-aware inspection as conversion.
            # The temporary output is discarded; source bytes never change.
            from para.batch import preview_file
            inspected=preview_file(str(source))
            for key in ("zawgyi_runs","unicode_runs","unknown_runs"):
                result[key]=inspected[key]
            values=[]
            result.update(format=ext[1:],syntax="passed",scope="PowerPoint slide text, tables, grouped shapes, and speaker-note runs; explicit legacy font hints" if ext==".pptx" else "document text and explicit legacy font hints")
        else:
            raw=source.read_text(encoding="utf-8-sig")
            values=[raw]
            result.update(format=ext.lstrip(".") or "text",syntax="not_applicable")
            if ext in (".json",".arb"):
                values=list(_values(json.loads(raw,object_pairs_hook=_json_pairs)))
                result.update(syntax="passed",scope="JSON string values")
            elif ext in (".xml",".xlf",".xliff",".sdlxliff",".resx",".tmx",".tbx") or (ext==".ts" and raw.lstrip().startswith("<")):
                values=_xml_values(raw,ext)
                result.update(syntax="passed",scope="XML text or translation targets")
            elif ext in (".csv",".tsv"):
                rows=list(csv.reader(io.StringIO(raw,newline=""),delimiter="\t" if ext==".tsv" else ",",strict=True))
                values=[value for row in rows for value in row]
                result.update(syntax="passed",scope="table cells")
                if len({len(row) for row in rows if row})>1:
                    result["warnings"].append("Rows have inconsistent column counts.")
            elif ext in (".po",".pot"):
                try:import polib
                except ImportError:
                    result.update(syntax="unavailable",scope="raw text")
                    result["warnings"].append("Install paraencoder[verify] to parse PO/POT.")
                else:
                    # polib parses a string locally and never executes source code.
                    po=polib.pofile(raw)
                    values=[]
                    for entry in po:
                        if entry.obsolete:continue
                        if entry.msgstr:values.append(entry.msgstr)
                        values.extend(entry.msgstr_plural.values())
                    result.update(syntax="passed",scope="PO translation values")
            elif ext in (".yaml",".yml"):
                try:import yaml
                except ImportError:
                    result.update(syntax="unavailable",scope="raw text")
                    result["warnings"].append("Install paraencoder[verify] to parse YAML.")
                else:
                    values=list(_values(yaml.safe_load(raw)))
                    result.update(syntax="passed",scope="YAML string values")
            elif ext in (".js",".mjs",".cjs"):
                syntax,message=_js_check(raw,ext)
                result.update(syntax=syntax,scope="raw JavaScript source")
                result["warnings"].append(message)
            elif ext==".ts":
                result.update(syntax="unavailable",scope="raw TypeScript source")
                result["warnings"].append("TypeScript parser not available.")
            elif ext in (".properties",".strings",".ftl",".ini"):
                result.update(syntax="unavailable",scope="raw text")
                result["warnings"].append("Format-specific syntax parser not available; text scanned only.")
        for value in values:
            for m in MYANMAR_RUN.finditer(value):
                result[detect_run(m.group())+"_runs"]+=1
        result["message"]=report_message(result["zawgyi_runs"],result["unicode_runs"],result["unknown_runs"])
    except (OSError,UnicodeError,ValueError,ET.ParseError,csv.Error,subprocess.TimeoutExpired,ImportError) as exc:
        result["syntax"]="failed"
        result["message"]=f"Verification failed: {exc}"
    except Exception as exc:
        result["syntax"]="failed"
        result["message"]=f"Verification failed: {type(exc).__name__}: {exc}"
    return result
