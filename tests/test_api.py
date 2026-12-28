from para import __version__
import pytest
pytest.importorskip("fastapi")
pytest.importorskip("httpx")
pytest.importorskip("multipart")
from fastapi.testclient import TestClient
from para.api import app

client=TestClient(app)

def test_health():
    r=client.get("/api/v1/health")
    assert r.status_code==200 and r.json()["version"]==__version__
    assert r.headers["cache-control"]=="no-store"

def test_detect_and_convert():
    r=client.post("/api/v1/detect",json={"text":"ၵႂၢမ်း"})
    assert r.json()["encoding"]=="unknown"
    assert "Shan" in r.json()["message"]
    r=client.post("/api/v1/convert",json={"text":"မင်္ဂလာပါ ေတာင္"})
    assert r.status_code==200 and r.json()["text"]=="မင်္ဂလာပါ တောင်"
    assert r.json()["changed"] and "Privacy" in r.json()["privacy_notice"]

def test_verify_upload():
    r=client.post("/api/v1/verify",files={"file":("../../my.json",'{"a":"Hello"}',"application/json")})
    assert r.status_code==200
    assert r.json()["syntax"]=="passed" and r.json()["message"].startswith("No Myanmar")
    assert r.json()["path"]=="uploaded.json"

def test_preview_and_convert_text_file():
    files={"file":("sample.txt","ေတာင္".encode("utf-8"),"text/plain")}
    r=client.post("/api/v1/preview",files=files)
    assert r.json()["changed_units"]==1
    r=client.post("/api/v1/convert-file",files=files)
    assert r.status_code==200 and r.content.decode("utf8")=="တောင်"

def test_unsupported_conversion_and_large_request():
    r=client.post("/api/v1/convert-file",files={"file":("my.json",b'{"a":"b"}',"application/json")})
    assert r.status_code==415
    r=client.post("/api/v1/verify",files={"file":("huge.txt",b"a"*(5*1024*1024+1),"text/plain")})
    assert r.status_code==413

def test_invalid_office():
    r=client.post("/api/v1/verify",files={"file":("broken.docx",b"not a zip","application/octet-stream")})
    assert r.status_code==422
