"""Native LibreOffice documents: verification only, no document mutation."""
import io
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import pytest

from para.handlers import is_supported, is_verifiable, get_handler
from para.verify import verify_file
from para.review import review_file
from para.io import convert_file
from para.batch import preview_file, batch_convert
from para.cli import main
from para import odf_verify

NS = (
    'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
    'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
    'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
    'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
    'xmlns:presentation="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0"'
)
MANIFEST = '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"/>'
ODS = f'<office:document-content {NS}><office:body><office:spreadsheet><table:table table:name="ေတာင္"><table:table-row><table:table-cell table:number-columns-repeated="999999999"><text:p>ေ<text:span>တာင္</text:span></text:p><office:annotation><text:p>ေတာင္</text:p></office:annotation></table:table-cell><table:table-cell table:formula="of:=&quot;ေတာင္&quot;"><text:p>ေတောင်</text:p></table:table-cell><table:table-cell office:value-type="string" office:string-value="မင်္ဂလာပါ"/></table:table-row></table:table></office:spreadsheet></office:body></office:document-content>'
ODP = f'<office:document-content {NS}><office:body><office:presentation><draw:page draw:name="ေတာင္"><draw:frame><draw:text-box><text:p>ေတာင္</text:p></draw:text-box></draw:frame><presentation:notes><draw:frame><draw:text-box><text:p>မင်္ဂလာပါ</text:p><office:annotation><text:p>ေတာင္</text:p></office:annotation></draw:text-box></draw:frame></presentation:notes></draw:page></office:presentation></office:body></office:document-content>'


def make_odf(path, content, *, missing=None, mime=None, manifest=MANIFEST):
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        if missing != "mimetype":
            z.writestr("mimetype", mime or odf_verify.MIME_TYPES[path.suffix])
        if missing != "content.xml":
            z.writestr("content.xml", content)
        if missing != "META-INF/manifest.xml":
            z.writestr("META-INF/manifest.xml", manifest)
        z.writestr("meta.xml", "<meta>ေတောင်</meta>")
    return path


@pytest.mark.parametrize("ext,body,location", [
    (".ods", ODS, "Sheet 1, stored XML cell 1"),
    (".odp", ODP, "Slide 1"),
])
def test_verify_native(tmp_path, ext, body, location):
    path = make_odf(tmp_path / ("sample" + ext), body)
    original = path.read_bytes()
    report = verify_file(str(path))
    assert report["supported"] and report["syntax"] == "passed"
    assert report["zawgyi_runs"] == 1 and report["unicode_runs"] == 1
    assert report["unknown_runs"] == 0
    assert "verification-only" in report["message"]
    assert "not full ODF schema" in " ".join(report["warnings"])
    analysis = review_file(str(path))
    assert analysis["finding_count"] == 1
    assert location in analysis["findings"][0]["location"]
    assert path.read_bytes() == original


@pytest.mark.parametrize("ext,body", [(".ods", ODS), (".odp", ODP)])
def test_no_conversion_or_preview(tmp_path, ext, body):
    path = make_odf(tmp_path / ("sample" + ext), body)
    original = path.read_bytes()
    target = tmp_path / ("converted"+ext)
    assert not is_supported(path) and is_verifiable(path)
    with pytest.raises(ValueError, match="verification-only"):
        get_handler(path)
    with pytest.raises(ValueError, match="verification-only"):
        convert_file(input_path=str(path), output_path=str(target))
    with pytest.raises(ValueError):
        preview_file(str(path))
    report = batch_convert(str(tmp_path), str(tmp_path.parent / (tmp_path.name+"-out")), dry_run=True)
    assert report["skipped"] == 1 and report["converted"] == 0
    assert path.read_bytes() == original and not target.exists()


@pytest.mark.parametrize("case", ["missing", "bad-xml", "wrong-mime", "wrong-body", "dtd", "dtd-utf16", "nonzip"])
def test_malformed_odf(tmp_path, case):
    path = tmp_path / "sample.ods"
    if case == "nonzip":
        path.write_bytes(b"not a ZIP")
    elif case == "missing":
        make_odf(path, ODS, missing="content.xml")
    elif case == "bad-xml":
        make_odf(path, "<broken")
    elif case == "wrong-mime":
        make_odf(path, ODS, mime=odf_verify.MIME_TYPES[".odp"])
    elif case == "wrong-body":
        make_odf(path, ODP)
    elif case in ("dtd", "dtd-utf16"):
        content = '<!DOCTYPE office:document-content [<!ENTITY x "ေတာင္">]>' + ODS
        make_odf(path, content.encode("utf-16") if case == "dtd-utf16" else content)
    data = path.read_bytes()
    assert verify_file(str(path))["syntax"] == "failed"
    assert path.read_bytes() == data


def test_bounds(tmp_path, monkeypatch):
    path = make_odf(tmp_path / "sample.ods", ODS)
    monkeypatch.setattr(odf_verify, "MAX_EXPANDED", 20)
    assert verify_file(str(path))["syntax"] == "failed"


def test_cli_and_guided(tmp_path, monkeypatch, capsys):
    from para import interactive
    path = make_odf(tmp_path / "sample.ods", ODS)
    assert main(["verify", "--input", str(path)]) == 0
    assert json.loads(capsys.readouterr().out)["zawgyi_runs"] == 1
    with pytest.raises(SystemExit):
        main(["convert", "--input", str(path), "--output", str(tmp_path / "out.ods")])
    monkeypatch.setattr(interactive, "ask", lambda *a, **k: str(path))
    assert interactive.pick(verify_only_ok=True) == path
    choices = iter([str(path), "0"])
    monkeypatch.setattr(interactive, "ask", lambda *a, **k: next(choices))
    assert interactive.pick() is None


def test_rest_verify_only(tmp_path):
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from para.api import app
    path = make_odf(tmp_path / "sample.odp", ODP)
    client = TestClient(app)

    def post(endpoint):
        return client.post("/api/v1/" + endpoint, files={"file": (path.name, path.read_bytes(), "application/octet-stream")})

    response = post("verify")
    assert response.status_code == 200 and response.json()["zawgyi_runs"] == 1
    assert post("quality").status_code == 200 and post("review").status_code == 200
    assert post("convert-file").status_code == 415
    assert post("preview").status_code == 415


def test_odfpy_authored_documents(tmp_path):
    pytest.importorskip("odf")
    from odf.opendocument import OpenDocumentSpreadsheet, OpenDocumentPresentation
    from odf.table import Table, TableRow, TableCell
    from odf.draw import Page, Frame, TextBox
    from odf.text import P

    spreadsheet = OpenDocumentSpreadsheet()
    table = Table(name="Demo")
    row = TableRow()
    cell = TableCell(valuetype="string")
    cell.addElement(P(text="ေတာင္"))
    row.addElement(cell)
    table.addElement(row)
    spreadsheet.spreadsheet.addElement(table)
    ods = tmp_path / "authored.ods"
    spreadsheet.save(str(ods))

    presentation = OpenDocumentPresentation()
    page = Page(name="Demo", masterpagename="Default")
    frame = Frame(width="5cm", height="3cm", x="0cm", y="0cm")
    box = TextBox()
    box.addElement(P(text="မင်္ဂလာပါ"))
    frame.addElement(box)
    page.addElement(frame)
    presentation.presentation.addElement(page)
    odp = tmp_path / "authored.odp"
    presentation.save(str(odp))

    assert verify_file(str(ods))["zawgyi_runs"] == 1
    assert verify_file(str(odp))["unicode_runs"] == 1
