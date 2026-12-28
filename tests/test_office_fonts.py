from zipfile import ZipFile
import pytest
from para.io import convert_file
from para.batch import preview_file,batch_convert
from para.convert import zg_to_unicode


@pytest.fixture(autouse=True)
def deterministic_font_inventory(monkeypatch,tmp_path):
    from para import fonts
    monkeypatch.setattr(fonts,"discover_fonts",lambda:fonts.FontInventory(
        ("Noto Sans Myanmar","Arial"),("Noto Sans Myanmar",),"test"))
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))

@pytest.mark.parametrize("source,expected", [
 ("အရည္အေသြး","အရည်အသွေး"),("စားသံုးသူ အုပ္စုမ်ား","စားသုံးသူ အုပ်စုများ"),
 ("အႏွစ္ခ်ဳပ္","အနှစ်ချုပ်"),("ပစၥည္း","ပစ္စည်း"),
 ("မင်္ဂလာပါ ျမန္မာျပည္","မင်္ဂလာပါ မြန်မာပြည်"),("မြန်မာစာ","မြန်မာစာ"),
 ("တက္ကသိုလ်","တက္ကသိုလ်"),("ၵႂၢမ်း","ၵႂၢမ်း"),("ꩠꩡ","ꩠꩡ"),
 ("တိက်စြာ","တိကျစွာ"),
])
def test_font_hint(source,expected):
    assert zg_to_unicode(source,legacy_font=True)==expected

def test_docx_preserves_run_and_package(tmp_path):
    docx=pytest.importorskip("docx")
    from docx.oxml import OxmlElement
    from docx.shared import Inches
    from base64 import b64decode
    src=tmp_path/"source.docx";dst=tmp_path/"converted.docx"
    img=tmp_path/"chart.png";img.write_bytes(b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aY1kAAAAASUVORK5CYII="))
    d=docx.Document();r=d.add_paragraph().add_run("အရည္အေသြး")
    r.font.name="Zawgyi-One";r.bold=True
    r.add_picture(str(img),width=Inches(.2));r.add_break();r.add_text("စားသံုးသူ")
    field=OxmlElement("w:fldChar");r._r.append(field)
    c=d.add_table(rows=1,cols=1).cell(0,0)
    c.add_table(rows=1,cols=1).cell(0,0).paragraphs[0].add_run("ပစၥည္း").font.name="Zawgyi-One"
    d.add_paragraph().add_run("ၵႂၢမ်း").font.name="Zawgyi-One"
    d.sections[0].header.paragraphs[0].add_run("အႏွစ္ခ်ဳပ္").font.name="Zawgyi-One"
    d.save(src);before=src.read_bytes()
    assert preview_file(str(src),show_text=True)["changed_units"]>=3
    convert_file(input_path=str(src),output_path=str(dst))
    out=docx.Document(dst);rr=out.paragraphs[0].runs[0]
    assert rr.text=="အရည်အသွေး\nစားသုံးသူ" and rr.font.name=="Noto Sans Myanmar" and rr.bold
    assert len(out.inline_shapes)==1 and rr._r.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}fldChar") is not None
    assert out.tables[0].cell(0,0).tables[0].cell(0,0).text=="ပစ္စည်း"
    assert out.paragraphs[1].text=="ၵႂၢမ်း"
    assert out.sections[0].header.paragraphs[0].text=="အနှစ်ချုပ်" and src.read_bytes()==before
    with ZipFile(src) as a,ZipFile(dst) as b:
        assert set(a.namelist())==set(b.namelist())
        assert all(a.read(n)==b.read(n) for n in a.namelist() if n not in {"word/document.xml","word/header1.xml"})

def test_docx_inherited_font(tmp_path):
    docx=pytest.importorskip("docx")
    d=docx.Document();d.styles["Normal"].font.name="Zawgyi-One";d.add_paragraph("အရည္အေသြး")
    src=tmp_path/"s.docx";dst=tmp_path/"o.docx";d.save(src)
    convert_file(input_path=str(src),output_path=str(dst))
    r=docx.Document(dst).paragraphs[0].runs[0]
    assert r.text=="အရည်အသွေး" and r.font.name=="Noto Sans Myanmar"

def test_docx_font_only_batch(tmp_path):
    docx=pytest.importorskip("docx")
    d=docx.Document();d.add_paragraph().add_run("မြန်မာစာ").font.name="Zawgyi-One"
    src=tmp_path/"src";src.mkdir();d.save(src/"s.docx")
    out=tmp_path/"out";assert batch_convert(str(src),str(out))["converted"]==1
    r=docx.Document(out/"s.docx").paragraphs[0].runs[0]
    assert r.text=="မြန်မာစာ" and r.font.name=="Noto Sans Myanmar"

@pytest.mark.parametrize("ext",["xlsx","xlsm"])
def test_excel_font_chart_style_and_formula(tmp_path,ext):
    op=pytest.importorskip("openpyxl")
    from openpyxl.styles import Font,PatternFill
    from openpyxl.chart import BarChart,Reference
    src=tmp_path/("source."+ext);dst=tmp_path/("converted."+ext)
    w=op.Workbook();s=w.active;s["A1"]="အရည္အေသြး";s["A1"].font=Font(name="Zawgyi-One",bold=True,color="FF0033")
    s["A1"].fill=PatternFill("solid",fgColor="AABBCC");s["B1"]=12;s["B2"]=17;s["B3"]="=SUM(B1:B2)"
    s["C1"]="ၵႂၢမ်း";s["C1"].font=Font(name="Zawgyi-One")
    c=BarChart();c.add_data(Reference(s,min_col=2,min_row=1,max_row=2));s.add_chart(c,"E1")
    w.save(src);before=src.read_bytes()
    convert_file(input_path=str(src),output_path=str(dst))
    o=op.load_workbook(dst,keep_vba=ext=="xlsm").active
    assert o["A1"].value=="အရည်အသွေး" and o["A1"].font.name=="Noto Sans Myanmar"
    assert o["A1"].font.bold and o["A1"].font.color.rgb=="00FF0033" and o["A1"].fill.fgColor.rgb=="00AABBCC"
    assert o["B3"].value=="=SUM(B1:B2)" and o["C1"].value=="ၵႂၢမ်း" and len(o._charts)==1
    assert src.read_bytes()==before

def test_odt_font_nested_span_table_and_package(tmp_path):
    pytest.importorskip("odf")
    from odf.opendocument import OpenDocumentText,load
    from odf.style import Style,TextProperties,ParagraphProperties
    from odf.text import P,Span
    from odf.table import Table,TableRow,TableCell
    from odf.teletype import extractText
    from lxml import etree
    from para.opendocument import S,T
    d=OpenDocumentText()
    sty=Style(name="Legacy",family="paragraph");sty.addElement(TextProperties(fontname="Zawgyi-One",fontweight="bold"));sty.addElement(ParagraphProperties(marginbottom="0.3in"));d.styles.addElement(sty)
    p=P(stylename=sty,text="အရည္အေသြး ");p.addElement(Span(text="စားသံုးသူ"));d.text.addElement(p)
    table=Table(name="Fixture");row=TableRow();cell=TableCell();cell.addElement(P(stylename=sty,text="ပစၥည္း"));row.addElement(cell);table.addElement(row);d.text.addElement(table)
    d.text.addElement(P(stylename=sty,text="ၵႂၢမ်း"))
    src=tmp_path/"source.odt";dst=tmp_path/"converted.odt";d.save(str(src));before=src.read_bytes()
    convert_file(input_path=str(src),output_path=str(dst));out=load(str(dst))
    values=[extractText(p) for p in out.getElementsByType(P)]
    assert values==["အရည်အသွေး စားသုံးသူ","ပစ္စည်း","ၵႂၢမ်း"]
    with ZipFile(src) as a,ZipFile(dst) as b:
        assert set(a.namelist())==set(b.namelist())
        assert all(a.read(n)==b.read(n) for n in a.namelist() if n not in {"content.xml","styles.xml"})
        root=etree.fromstring(b.read("content.xml"))
        assert any(n.get(S+"font-name-complex")=="Noto Sans Myanmar" for n in root.iter(S+"text-properties"))
        assert any(n.get(T+"style-name","").startswith("ParaUnicode") for n in root.iter(T+"p"))
    assert src.read_bytes()==before


def test_word_detect_and_verify_use_legacy_hint(tmp_path,capsys):
    docx=pytest.importorskip("docx")
    from para.verify import verify_file
    from para.cli import main
    d=docx.Document();d.add_paragraph().add_run("အရည္အေသြး").font.name="Zawgyi-One"
    src=tmp_path/"legacy.docx";d.save(src);before=src.read_bytes()
    r=verify_file(str(src));assert r["syntax"]=="passed" and r["zawgyi_runs"]==1
    assert main(["detect","--input",str(src)])==0 and capsys.readouterr().out=="zawgyi\n"
    assert src.read_bytes()==before

def test_invalid_word_zip_not_verified(tmp_path):
    from para.verify import verify_file
    src=tmp_path/"broken.docx"
    with ZipFile(src,"w") as z:z.writestr("not_word.txt","test")
    assert verify_file(str(src))["syntax"]=="failed"
