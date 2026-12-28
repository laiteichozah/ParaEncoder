"""Optional local-only REST API for ParaEncoder."""
from __future__ import annotations
import tempfile
from pathlib import Path
from typing import Optional
import zipfile
from urllib.parse import quote

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from para import __version__
from para.batch import preview_file
from para.convert import zg_to_unicode
from para.detect import detect_encoding, detect_run, MYANMAR_RUN
from para.handlers import is_supported,is_verifiable
from para.odf_verify import VERIFY_ONLY_EXTENSIONS
from para.io import convert_file
from para.fonts import resolve_font
from para.privacy import NOTICE
from para.verify import verify_file, report_message
from para.quality import quality_check
from para.review import review_file

MAX_FILE_BYTES=5*1024*1024
MAX_REQUEST_BYTES=MAX_FILE_BYTES+1024*1024
TEXT_LIMIT=100_000
OFFICE_EXTS={".docx",".xlsx",".xlsm",".odt",".pptx"}
SAFE_CONVERT_EXTS=OFFICE_EXTS|{".txt",".text",".log",".md",".rst",".asc"}
app=FastAPI(title="ParaEncoder API", version=__version__,description=NOTICE+" Local API; no authentication."

)

@app.middleware("http")
async def request_limits(request: Request, call_next):
    # Require explicit framing and bound multipart and JSON before parsing.
    if request.method in ("POST","PUT","PATCH"):
        try:size=int(request.headers.get("content-length","-1"))
        except ValueError:size=-1
        if size<0:return JSONResponse({"detail":"Content-Length required."},status_code=411)
        if size>MAX_REQUEST_BYTES:return JSONResponse({"detail":"Request exceeds 6 MiB."},status_code=413)
    response=await call_next(request)
    response.headers["Cache-Control"]="no-store"
    return response

class TextInput(BaseModel):
    text: str = Field(max_length=TEXT_LIMIT)

class ConvertInput(TextInput):
    force: bool=False
    normalize: bool=True

def _text_report(text):
    counts={"zawgyi":0,"unicode":0,"unknown":0}
    for m in MYANMAR_RUN.finditer(text):counts[detect_run(m.group())]+=1
    return {"encoding":detect_encoding(text),"runs":counts,
            "message":report_message(counts["zawgyi"],counts["unicode"],counts["unknown"]),
            "privacy_notice":NOTICE}

@app.get("/api/v1/health")
def health():
    return {"status":"ok","version":__version__,"privacy_notice":NOTICE}

@app.post("/api/v1/detect")
def detect(body: TextInput):
    return _text_report(body.text)

@app.post("/api/v1/convert")
def convert(body: ConvertInput):
    result=_text_report(body.text)
    output=zg_to_unicode(body.text,force=body.force,normalize=body.normalize)
    result.update(text=output,changed=output!=body.text)
    return result

def _save_upload(file: UploadFile, folder: str, *, verify_only_ok=False) -> Path:
    # Use only the suffix supplied by the caller, never an upload path.
    extension=Path(file.filename or "").suffix.lower()
    if not extension or len(extension)>16 or not (is_verifiable if verify_only_ok else is_supported)(Path("file"+extension)):
        raise HTTPException(status_code=415,detail="Unsupported file extension.")
    data=file.file.read(MAX_FILE_BYTES+1)
    if len(data)>MAX_FILE_BYTES:
        raise HTTPException(status_code=413,detail="File exceeds 5 MiB.")
    path=Path(folder)/("input"+extension)
    path.write_bytes(data)
    if extension in OFFICE_EXTS or extension in VERIFY_ONLY_EXTENSIONS:
        try:
            with zipfile.ZipFile(path) as z:
                infos=z.infolist()
                if len(infos)>2000 or sum(i.file_size for i in infos)>50*1024*1024:
                    raise HTTPException(status_code=413,detail="Expanded Office document too large.")
                if any(i.flag_bits&1 for i in infos):
                    raise HTTPException(status_code=422,detail="Encrypted Office files are unsupported.")
        except zipfile.BadZipFile:
            raise HTTPException(status_code=422,detail="Invalid Office document.")
    return path

@app.post("/api/v1/verify")
def verify(file: UploadFile=File(...)):
    with tempfile.TemporaryDirectory(prefix="para-api-") as td:
        path=_save_upload(file,td,verify_only_ok=True)
        report=verify_file(str(path))
        report["path"]="uploaded"+path.suffix
        report["privacy_notice"]=NOTICE
        return report

@app.post("/api/v1/quality")
def quality(file: UploadFile=File(...)):
    with tempfile.TemporaryDirectory(prefix="para-api-") as td:
        path=_save_upload(file,td,verify_only_ok=True)
        report=quality_check(str(path))
        report["path"]="uploaded"+path.suffix
        if report.get("review"):report["review"]["path"]="uploaded"+path.suffix
        report["privacy_notice"]=NOTICE
        return report

@app.post("/api/v1/review")
def review(file: UploadFile=File(...),show_text: bool=Form(False)):
    with tempfile.TemporaryDirectory(prefix="para-api-") as td:
        path=_save_upload(file,td,verify_only_ok=True)
        report=review_file(str(path),show_text=show_text)
        report["path"]="uploaded"+path.suffix
        report["privacy_notice"]=NOTICE
        return report

@app.post("/api/v1/preview")
def preview(file: UploadFile=File(...),show_text: bool=Form(False),myanmar_font: Optional[str]=Form(None)):
    with tempfile.TemporaryDirectory(prefix="para-api-") as td:
        path=_save_upload(file,td)
        try:
            report=preview_file(str(path),show_text=show_text,myanmar_font=myanmar_font)
        except Exception:
            raise HTTPException(status_code=422,detail="Unable to preview this file.")
        report["path"]="uploaded"+path.suffix
        report["privacy_notice"]=NOTICE
        return report

@app.post("/api/v1/convert-file")
def convert_upload(file: UploadFile=File(...),force: bool=Form(False),myanmar_font: Optional[str]=Form(None)):
    with tempfile.TemporaryDirectory(prefix="para-api-") as td:
        source=_save_upload(file,td)
        if source.suffix not in SAFE_CONVERT_EXTS:
            raise HTTPException(status_code=415,detail="Structured localization files are verify/preview only in this API version.")
        dest=source.with_name("converted"+source.suffix)
        try:
            font_plan=resolve_font(myanmar_font) if source.suffix in OFFICE_EXTS else None
            convert_file(input_path=str(source),output_path=str(dest),assume_zawgyi=force,myanmar_font=myanmar_font)
            output=dest.read_bytes()
        except Exception:
            raise HTTPException(status_code=422,detail="Unable to convert this file.")
        if len(output)>MAX_FILE_BYTES*2:
            raise HTTPException(status_code=413,detail="Converted file is too large.")
        headers={"Content-Disposition":f'attachment; filename="{dest.name}"',"X-Para-Privacy":NOTICE}
        if font_plan is not None:
            headers["X-Para-Myanmar-Font"]=quote(font_plan.myanmar,safe=" ")
            if font_plan.warning:headers["X-Para-Font-Notice"]=font_plan.warning
        if source.suffix in {".xlsx",".xlsm"}:
            headers["X-Para-Excel-Notice"]="Changed files request full formula recalculation in a spreadsheet application."
        return Response(output,media_type="application/octet-stream",headers=headers)
