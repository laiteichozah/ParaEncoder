import pytest
from para.batch import preview_file,batch_convert,save_report
from para.cli import main

def test_preview_no_mutation(tmp_path):
    p=tmp_path/"file.txt";p.write_text("မင်္ဂလာပါ ျမန္မာျပည္",encoding="utf-8")
    before=p.read_bytes()
    r=preview_file(str(p),show_text=True)
    assert r["changed_units"]==1 and r["zawgyi_runs"]==1
    assert r["samples"][0]["after"]=="မင်္ဂလာပါ မြန်မာပြည်"
    assert p.read_bytes()==before

def test_recursive_batch(tmp_path):
    src=tmp_path/"input";src.mkdir();(src/"sub").mkdir()
    (src/"sub"/"a.txt").write_text("ေတာင္",encoding="utf-8")
    (src/"b.txt").write_text("မြန်မာစာ",encoding="utf-8")
    (src/"ignored.bin").write_bytes(b"\x00\x01")
    out=tmp_path/"output"
    dry=batch_convert(str(src),str(out),recursive=True,dry_run=True)
    assert dry["converted"]==1 and dry["unchanged"]==1 and dry["skipped"]==1
    assert not out.exists()
    result=batch_convert(str(src),str(out),recursive=True)
    assert result["converted"]==1 and (out/"sub"/"a.txt").read_text()=="တောင်"
    assert (src/"sub"/"a.txt").read_text()=="ေတာင္"
    assert (out/"b.txt").read_bytes()==(src/"b.txt").read_bytes()
    assert not (out/"ignored.bin").exists()
    again=batch_convert(str(src),str(out),recursive=True)
    assert again["skipped"]==3

def test_nested_output_rejected(tmp_path):
    with pytest.raises(ValueError,match="separate"):
        batch_convert(str(tmp_path),str(tmp_path/"out"))

def test_office_preview_and_batch(tmp_path):
    docx=pytest.importorskip("docx")
    src=tmp_path/"input";src.mkdir()
    d=docx.Document();d.add_paragraph("ေတာင္");p=src/"sample.docx";d.save(p)
    before=p.read_bytes()
    r=preview_file(str(p));assert r["changed_units"]==1
    assert p.read_bytes()==before
    out=tmp_path/"output";r=batch_convert(str(src),str(out))
    assert r["converted"]==1
    assert docx.Document(out/"sample.docx").paragraphs[0].text=="တောင်"
    assert p.read_bytes()==before

def test_report_never_overwrites(tmp_path):
    p=tmp_path/"report.json"
    save_report(str(p),{"ok":True})
    with pytest.raises(FileExistsError):
        save_report(str(p),{"ok":False})
    assert "true" in p.read_text()

def test_cli_batch_preview(tmp_path,capsys):
    d=tmp_path/"src";d.mkdir();(d/"x.txt").write_text("ေတာင္",encoding="utf8")
    assert main(["batch","--input",str(d),"--dry-run"])==0
    assert "1 would convert" in capsys.readouterr().out
