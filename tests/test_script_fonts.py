"""Font selection and script-aware Office behavior are deterministic, local and conservative."""
from pathlib import Path
from zipfile import ZipFile
import json
import pytest

from para import fonts
from para.fonts import FontInventory, resolve_font, saved_font, save_font
from para.io import convert_file

Z="ေတာင္"
U="တောင်"
SHAN="ၵႂၢမ်း"
MIX=Z+" 123 ABC 你好 नमस्ते สวัสดี "+SHAN
EXPECTED=U+" 123 ABC 你好 नमस्ते สวัสดี "+SHAN
FAMILIES=("Pyidaungsu","Noto Sans Myanmar","Custom Myanmar","Arial","SimSun",
          "Mangal","Tahoma","Calibri")
INVENTORY=FontInventory(FAMILIES,("Pyidaungsu","Noto Sans Myanmar","Custom Myanmar"),"test fontconfig")


@pytest.fixture(autouse=True)
def mock_font_inventory(monkeypatch,tmp_path):
    monkeypatch.setattr(fonts,"discover_fonts",lambda:INVENTORY)
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))


def test_preferred_and_fallback_fonts():
    assert resolve_font().myanmar=="Pyidaungsu"
    backup=FontInventory(("Noto Sans Myanmar","Arial"),("Noto Sans Myanmar",),"mock")
    assert resolve_font(inventory=backup).myanmar=="Noto Sans Myanmar"
    absent=resolve_font("not installed",inventory=backup)
    assert absent.myanmar=="Noto Sans Myanmar" and "not installed" in absent.warning
    unverified=resolve_font(inventory=FontInventory())
    assert unverified.myanmar=="Noto Sans Myanmar" and "fallback" in unverified.warning
    explicit=resolve_font("Custom Myanmar")
    assert explicit.myanmar=="Custom Myanmar"
    assert not fonts.preference_path().exists(), "Conversion font discovery must not write settings"
    with pytest.raises(ValueError):
        resolve_font("Arial",strict=True)


def test_save_preference_is_opt_in_and_override_is_not_persisted():
    assert saved_font() is None
    save_font("Custom Myanmar")
    assert saved_font()=="Custom Myanmar" and resolve_font().myanmar=="Custom Myanmar"
    assert resolve_font("Pyidaungsu").myanmar=="Pyidaungsu" and saved_font()=="Custom Myanmar"
    assert json.loads(fonts.preference_path().read_text())=={"myanmar_font":"Custom Myanmar"}
    with pytest.raises(ValueError):
        save_font("Missing Font")
    assert saved_font()=="Custom Myanmar"
    save_font(None)
    assert not fonts.preference_path().exists()


def test_script_segmentation_never_alters_non_myanmar():
    plan=fonts.font_segments(MIX,EXPECTED)
    assert "".join(text for _,text in plan)==EXPECTED
    assert {"myanmar","latin","han","devanagari","thai","protected"}<={kind for kind,_ in plan}
    assert any(kind=="protected" and SHAN in value for kind,value in plan)
    assert fonts.font_segments("ABC "+Z,"ABD "+U) is None
    assert fonts.font_segments("၁၂၃၄","၁၂၃၄")==[("myanmar","၁၂၃၄")]
    assert any(kind=="other" and "🙂" in value for kind,value in fonts.font_segments(Z+" 🙂",U+" 🙂"))


def _convert(src,dst,*,name=None):
    before=src.read_bytes()
    convert_file(input_path=str(src),output_path=str(dst),myanmar_font=name)
    assert src.read_bytes()==before


def test_docx_script_runs_and_protected_text(tmp_path):
    docx=pytest.importorskip("docx")
    src=tmp_path/"mixed.docx";dst=tmp_path/"out.docx"
    d=docx.Document();r=d.add_paragraph().add_run(MIX);r.font.name="Zawgyi-One";r.bold=True
    d.add_paragraph().add_run("English 123").font.name="Calibri"
    d.save(src);_convert(src,dst,name="Custom Myanmar")
    d=docx.Document(dst);runs=d.paragraphs[0].runs
    assert d.paragraphs[0].text==EXPECTED
    assert all(r.bold for r in runs)
    mapping={r.text.strip():r.font.name for r in runs}
    assert mapping[U]=="Custom Myanmar"
    assert mapping["123 ABC"]=="Arial"
    assert mapping["你好"]=="SimSun"
    assert mapping["नमस्ते"]=="Mangal"
    assert mapping["สวัสดี"]=="Tahoma"
    assert mapping[SHAN]=="Zawgyi-One"
    assert d.paragraphs[1].runs[0].font.name=="Calibri"
    assert not fonts.preference_path().exists()


def test_pptx_script_runs_and_preservation(tmp_path):
    pptx=pytest.importorskip("pptx")
    from pptx.util import Inches,Pt
    src=tmp_path/"mixed.pptx";dst=tmp_path/"out.pptx"
    d=pptx.Presentation();s=d.slides.add_slide(d.slide_layouts[6])
    box=s.shapes.add_textbox(Inches(1),Inches(1),Inches(5),Inches(3))
    r=box.text_frame.paragraphs[0].add_run();r.text=MIX;r.font.name="Zawgyi-One";r.font.size=Pt(20)
    p=box.text_frame.add_paragraph();r=p.add_run();r.text="English 123";r.font.name="Calibri"
    d.save(src);_convert(src,dst)
    b=pptx.Presentation(dst).slides[0].shapes[0]
    assert b.left==box.left and b.top==box.top and b.width==box.width
    r=b.text_frame.paragraphs[0].runs
    assert b.text_frame.paragraphs[0].text==EXPECTED
    assert all(x.font.size==Pt(20) for x in r)
    mapping={x.text.strip():x.font.name for x in r}
    assert mapping[U]=="Pyidaungsu" and mapping["123 ABC"]=="Arial"
    assert mapping["你好"]=="SimSun" and mapping["नमस्ते"]=="Mangal" and mapping["สวัสดี"]=="Tahoma"
    assert mapping[SHAN]=="Zawgyi-One"
    assert b.text_frame.paragraphs[1].runs[0].font.name=="Calibri"
    with ZipFile(src) as before,ZipFile(dst) as after:
        assert before.namelist()==after.namelist()
        assert all(before.read(n)==after.read(n) for n in before.namelist() if n!="ppt/slides/slide1.xml")


def test_xlsx_rich_text_and_formula_recalculation(tmp_path):
    op=pytest.importorskip("openpyxl")
    from openpyxl.styles import Font
    from openpyxl.cell.rich_text import CellRichText,TextBlock
    from openpyxl.cell.text import InlineFont
    src=tmp_path/"mixed.xlsx";dst=tmp_path/"out.xlsx"
    w=op.Workbook();s=w.active
    s["A1"]=MIX;s["A1"].font=Font(name="Zawgyi-One",bold=True)
    s["A2"]=42;s["A2"].font=Font(name="Calibri")
    s["A3"]="=SUM(A2,8)"
    s["B1"]=CellRichText([TextBlock(InlineFont(rFont="Calibri",b=True),"Keep 123 "),
                          TextBlock(InlineFont(rFont="Zawgyi-One",i=True),Z)])
    w.calculation.calcMode="manual";w.calculation.fullCalcOnLoad=False
    w.save(src);_convert(src,dst)
    w2=op.load_workbook(dst,rich_text=True);s2=w2.active
    assert str(s2["A1"].value)==EXPECTED
    mapping={block.text.strip():block.font.rFont for block in s2["A1"].value if isinstance(block,TextBlock)}
    assert mapping[U]=="Pyidaungsu" and mapping["123 ABC"]=="Arial"
    assert mapping["你好"]=="SimSun" and mapping["नमस्ते"]=="Mangal" and mapping["สวัสดี"]=="Tahoma"
    assert mapping[SHAN]=="Zawgyi-One"
    assert all(block.font.b for block in s2["A1"].value if isinstance(block,TextBlock))
    assert s2["A2"].value==42 and s2["A2"].font.name=="Calibri"
    assert s2["A3"].value=="=SUM(A2,8)"
    assert w2.calculation.calcMode=="auto"
    assert w2.calculation.fullCalcOnLoad and w2.calculation.forceFullCalc and w2.calculation.calcOnSave
    rich=s2["B1"].value
    assert str(rich)=="Keep 123 "+U
    assert rich[0].font.rFont=="Calibri" and rich[0].font.b
    assert rich[1].font.rFont=="Pyidaungsu" and rich[1].font.i
    assert op.load_workbook(src).calculation.calcMode=="manual"


def test_odt_preserves_mixed_scripts_and_local_styles(tmp_path):
    pytest.importorskip("odf")
    from odf.opendocument import OpenDocumentText,load
    from odf.style import Style,TextProperties
    from odf.text import P
    from odf.teletype import extractText
    from para.opendocument import S,T
    from para.word import parse_xml
    src=tmp_path/"mixed.odt";dst=tmp_path/"out.odt"
    d=OpenDocumentText();st=Style(name="Legacy",family="paragraph")
    st.addElement(TextProperties(fontname="Zawgyi-One",fontweight="bold"));d.styles.addElement(st)
    d.text.addElement(P(stylename=st,text=MIX));d.save(str(src))
    _convert(src,dst)
    assert extractText(load(str(dst)).getElementsByType(P)[0])==EXPECTED
    with ZipFile(dst) as z:
        root=parse_xml(z.read("content.xml"))
        styles={n.get(S+"name"):n for n in root.iter(S+"style")}
        mapping={}
        for span in root.iter(T+"span"):
            name=span.get(T+"style-name");prop=styles[name].find(S+"text-properties")
            mapping[(span.text or "").strip()]=prop.get(S+"font-name-complex")
        assert mapping[U]=="Pyidaungsu" and mapping["123 ABC"]=="Arial"
        assert mapping["你好"]=="SimSun" and mapping["नमस्ते"]=="Mangal" and mapping["สวัสดี"]=="Tahoma"
        assert SHAN not in mapping


def test_unchanged_xlsx_preserves_existing_formula_cache_bytes(tmp_path):
    op=pytest.importorskip("openpyxl")
    original=tmp_path/"base.xlsx";src=tmp_path/"cached.xlsx";dst=tmp_path/"out.xlsx"
    w=op.Workbook();s=w.active;s["A1"]=42;s["A2"]="=SUM(A1,8)"
    w.calculation.calcMode="manual";w.calculation.fullCalcOnLoad=False;w.save(original)
    # A valid cached result from a spreadsheet program, simulated at OOXML level.
    from lxml import etree
    namespace="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with ZipFile(original) as a,ZipFile(src,"w") as b:
        for info in a.infolist():
            data=a.read(info.filename)
            if info.filename=="xl/worksheets/sheet1.xml":
                root=etree.fromstring(data)
                cell=next(c for c in root.iter(namespace+"c") if c.get("r")=="A2")
                cell.find(namespace+"v").text="50"
                data=etree.tostring(root)
            b.writestr(info,data)
    assert op.load_workbook(src,data_only=True).active["A2"].value==50
    _convert(src,dst)
    assert dst.read_bytes()==src.read_bytes()
    assert op.load_workbook(dst,data_only=True).active["A2"].value==50


def test_formula_changed_xlsx_does_not_reconstruct_stale_cache(tmp_path):
    op=pytest.importorskip("openpyxl")
    from openpyxl.styles import Font
    from lxml import etree
    original=tmp_path/"base.xlsx";src=tmp_path/"cached.xlsx";dst=tmp_path/"out.xlsx"
    w=op.Workbook();s=w.active;s["A1"]=Z;s["A1"].font=Font(name="Zawgyi-One");s["A2"]="=LEN(A1)"
    w.calculation.calcMode="manual";w.calculation.fullCalcOnLoad=False;w.save(original)
    namespace="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with ZipFile(original) as a,ZipFile(src,"w") as b:
        for info in a.infolist():
            data=a.read(info.filename)
            if info.filename=="xl/worksheets/sheet1.xml":
                root=etree.fromstring(data)
                cell=next(c for c in root.iter(namespace+"c") if c.get("r")=="A2")
                cell.find(namespace+"v").text="99"
                data=etree.tostring(root)
            b.writestr(info,data)
    _convert(src,dst)
    assert op.load_workbook(src,data_only=True).active["A2"].value==99
    assert op.load_workbook(dst,data_only=True).active["A2"].value is None
    out=op.load_workbook(dst)
    assert out.active["A2"].value=="=LEN(A1)" and out.active["A1"].value==U
    assert out.calculation.calcMode=="auto" and out.calculation.forceFullCalc
    assert out.calculation.fullCalcOnLoad and out.calculation.calcOnSave


def test_cli_font_setting_is_explicit(capsys):
    from para.cli import main
    assert main(["fonts","list"])==0
    listing=json.loads(capsys.readouterr().out)
    assert listing["selected"]=="Pyidaungsu" and "Custom Myanmar" in listing["myanmar_supported"]
    assert main(["fonts","set","Custom Myanmar"])==0
    assert saved_font()=="Custom Myanmar"
    assert main(["fonts","reset"])==0
    assert saved_font() is None


def test_api_font_override_does_not_save(tmp_path):
    docx=pytest.importorskip("docx")
    pytest.importorskip("fastapi")
    from fastapi.testclient import TestClient
    from para.api import app
    src=tmp_path/"api.docx";d=docx.Document();d.add_paragraph().add_run(Z).font.name="Zawgyi-One";d.save(src)
    save_font("Custom Myanmar")
    with TestClient(app) as client:
        r=client.post("/api/v1/convert-file",files={"file":("api.docx",src.read_bytes(),"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},data={"myanmar_font":"Pyidaungsu"})
        assert r.status_code==200 and r.headers["X-Para-Myanmar-Font"]=="Pyidaungsu"
        from io import BytesIO
        assert docx.Document(BytesIO(r.content)).paragraphs[0].runs[0].font.name=="Pyidaungsu"
        assert saved_font()=="Custom Myanmar"
        r=client.post("/api/v1/convert-file",files={"file":("api.docx",src.read_bytes(),"application/vnd.openxmlformats-officedocument.wordprocessingml.document")},data={"myanmar_font":"Missing Font"})
        assert r.status_code==200 and r.headers["X-Para-Myanmar-Font"]=="Pyidaungsu"
        assert "not installed" in r.headers["X-Para-Font-Notice"] and saved_font()=="Custom Myanmar"
