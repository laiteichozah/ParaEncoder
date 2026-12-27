from pathlib import Path
import pytest
from para.convert import zg_to_unicode
from para.detect import detect_encoding
from para.io import convert_file

def test_short_prefix_zawgyi():
    assert detect_encoding("ေတာင္") == "zawgyi"
    assert zg_to_unicode("ေတာင္") == "တောင်"

def test_shan_preserved():
    for text in ("ၵႂၢမ်း", "မြန်မာ ၵႂၢမ်း", "\u106A", "\uAA60"):
        assert detect_encoding(text) != "zawgyi"
        assert zg_to_unicode(text) == text

def test_mixed_runs():
    assert detect_encoding("မင်္ဂလာပါ ျမန္မာျပည္") == "unknown"
    assert zg_to_unicode("မင်္ဂလာပါ ျမန္မာျပည္") == "မင်္ဂလာပါ မြန်မာပြည်"

def test_valid_unicode_preserved():
    for text in ("တောင်", "မြန်မာပြည်ကိုချစ်တယ်", "မင်္ဂလာပါ"):
        assert zg_to_unicode(text) == text

def test_office_missing_output_leaves_source(tmp_path):
    docx=pytest.importorskip("docx")
    src=tmp_path/"input.docx"
    doc=docx.Document();doc.add_paragraph("ျမန္မာျပည္ကိုခ်စ္တယ္");doc.save(src)
    before=src.read_bytes()
    with pytest.raises(ValueError,match="--output"):
        convert_file(input_path=str(src))
    assert src.read_bytes()==before
    with pytest.raises(ValueError,match="separate"):
        convert_file(input_path=str(src),output_path=str(src))
    assert src.read_bytes()==before

def test_word_conversion(tmp_path):
    docx=pytest.importorskip("docx")
    src=tmp_path/"input.docx";dst=tmp_path/"output.docx"
    d=docx.Document();p=d.add_paragraph();p.add_run("ျမန္မာျပည္ကိုခ်စ္တယ္").bold=True;d.save(src)
    before=src.read_bytes()
    convert_file(input_path=str(src),output_path=str(dst))
    r=docx.Document(dst).paragraphs[0].runs[0]
    assert r.text=="မြန်မာပြည်ကိုချစ်တယ်" and r.bold
    assert src.read_bytes()==before

def test_excel_formula_preserved(tmp_path):
    op=pytest.importorskip("openpyxl")
    src=tmp_path/"input.xlsx";dst=tmp_path/"output.xlsx"
    w=op.Workbook();w.active["A1"]="ျမန္မာျပည္ကိုခ်စ္တယ္"
    f='="မင်္ဂလာပါ ျမန္မာျပည္"';w.active["A2"]=f;w.save(src)
    convert_file(input_path=str(src),output_path=str(dst))
    w2=op.load_workbook(dst)
    assert w2.active["A1"].value=="မြန်မာပြည်ကိုချစ်တယ်"
    assert w2.active["A2"].value==f
    assert op.load_workbook(src).active["A1"].value=="ျမန္မာျပည္ကိုခ်စ္တယ္"

def test_odt_conversion(tmp_path):
    pytest.importorskip("odf")
    from odf.opendocument import OpenDocumentText,load
    from odf.text import P,H
    from odf.teletype import extractText
    src=tmp_path/"input.odt";dst=tmp_path/"output.odt"
    d=OpenDocumentText();d.text.addElement(H(outlinelevel=1,text="ေတာင္"));d.text.addElement(P(text="ျမန္မာျပည္ကိုခ်စ္တယ္"));d.save(str(src))
    before=src.read_bytes()
    converted=convert_file(input_path=str(src),output_path=str(dst))
    assert "တောင်" in converted and "မြန်မာပြည်ကိုချစ်တယ်" in converted
    assert extractText(load(str(dst)).getElementsByType(P)[0])=="မြန်မာပြည်ကိုချစ်တယ်"
    assert src.read_bytes()==before

def test_office_detect(tmp_path,capsys):
    from para.cli import main
    docx=pytest.importorskip("docx")
    src=tmp_path/"input.docx";d=docx.Document();d.add_paragraph("ေတာင္");d.save(src)
    assert main(["detect","--input",str(src)])==0
    assert capsys.readouterr().out=="zawgyi\n"
