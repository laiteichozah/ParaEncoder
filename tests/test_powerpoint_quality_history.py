from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch
import pytest
from para.io import convert_file
from para.batch import preview_file,batch_convert
from para.quality import quality_check
from para import history
from para.cli import main
from para.handlers import get_supported_extensions
Z='ေတာင္';U='တောင်';SHAN='ၵႂၢမ်း'

def test_pptx_preserves_parts_text_tables_and_notes(tmp_path):
    pptx=pytest.importorskip('pptx')
    from pptx.util import Inches,Pt
    from pptx.dml.color import RGBColor
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from PIL import Image
    p=pptx.Presentation();slide=p.slides.add_slide(p.slide_layouts[6]);box=slide.shapes.add_textbox(Inches(1),Inches(1),Inches(3),Inches(1));r=box.text_frame.paragraphs[0].add_run();r.text=Z;r.font.name='Zawgyi-One';r.font.bold=True;r.font.size=Pt(24);r.font.color.rgb=RGBColor(0x11,0x22,0x33)
    p2=box.text_frame.add_paragraph();s=p2.add_run();s.text=SHAN;s.font.name='Zawgyi-One'
    t=slide.shapes.add_table(1,1,Inches(1),Inches(2),Inches(2),Inches(1)).table; t.cell(0,0).text=Z
    notes=slide.notes_slide.notes_text_frame;notes.text=Z
    chartdata=CategoryChartData();chartdata.categories=['A','B'];chartdata.add_series('Sales',(1,2));slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,Inches(4),Inches(1),Inches(3),Inches(3),chartdata)
    picture=tmp_path/'demo.png';Image.new('RGB',(10,10),'red').save(picture);slide.shapes.add_picture(str(picture),Inches(1),Inches(4))
    src=tmp_path/'original.pptx';dst=tmp_path/'out.pptx';p.save(src);before=src.read_bytes()
    pv=preview_file(str(src));assert pv['zawgyi_runs']>=3 and pv['changed_units']>=3
    assert '.pptx' in get_supported_extensions()
    convert_file(input_path=str(src),output_path=str(dst.with_suffix('')))
    assert src.read_bytes()==before
    out=pptx.Presentation(dst);s1=out.slides[0];converted=s1.shapes[0].text_frame.paragraphs[0].runs[0]
    assert converted.text==U and converted.font.name=='Noto Sans Myanmar' and converted.font.bold and converted.font.size==Pt(24)
    assert converted.font.color.rgb==RGBColor(0x11,0x22,0x33)
    assert s1.shapes[0].left==box.left and s1.shapes[0].width==box.width
    assert s1.shapes[0].text_frame.paragraphs[1].runs[0].text==SHAN
    assert s1.shapes[0].text_frame.paragraphs[1].runs[0].font.name=='Zawgyi-One'
    assert s1.shapes[1].table.cell(0,0).text==U and s1.notes_slide.notes_text_frame.text==U
    assert s1.shapes[2].has_chart and list(s1.shapes[2].chart.series[0].values)==[1,2]
    with ZipFile(src) as a,ZipFile(dst) as b:
        assert set(a.namelist())==set(b.namelist())
        assert {n for n in a.namelist() if a.read(n)!=b.read(n)}=={'ppt/slides/slide1.xml','ppt/notesSlides/notesSlide1.xml'}
    assert quality_check(str(dst))['status']=='review_required' # Shan is intentionally protected


@pytest.fixture(autouse=True)
def deterministic_font_inventory(monkeypatch,tmp_path):
    from para import fonts
    monkeypatch.setattr(fonts,"discover_fonts",lambda:fonts.FontInventory(
        ("Noto Sans Myanmar","Arial"),("Noto Sans Myanmar",),"test"))
    monkeypatch.setenv("XDG_CONFIG_HOME",str(tmp_path/"config"))

@pytest.mark.parametrize('value,status',[(Z,'review_required'),(U,'no_detected_zawgyi'),('English','no_myanmar'),(SHAN,'review_required')])
def test_quality_categories(tmp_path,value,status):
    p=tmp_path/'test.txt';p.write_text(value,encoding='utf8');original=p.read_bytes();q=quality_check(str(p));assert q['status']==status and p.read_bytes()==original
    assert 'certify' in q['limitation']

def test_invalid_json_quality(tmp_path):
    p=tmp_path/'invalid.json';p.write_text('{nope');assert quality_check(str(p))['status']=='failed'

def test_history_default_off_and_opt_in(tmp_path,monkeypatch):
    monkeypatch.setenv('XDG_DATA_HOME',str(tmp_path));p=history.database_path();assert not history.enabled() and not p.exists()
    assert not history.record('/secret/path/src.txt','/secret/location/output.txt','no_detected_zawgyi');assert not p.exists()
    history.set_enabled(True);assert history.enabled();assert history.record('/secret/path/src.txt','/secret/location/output.txt','no_detected_zawgyi')
    assert history.records()[0]['source']=='src.txt' and history.records()[0]['output']=='output.txt'
    assert '/secret' not in str(history.records())
    history.set_enabled(False);assert not history.record('new','out','unknown');assert len(history.records())==1
    history.clear();assert not history.records() and not history.enabled()

def test_cli_conversion_quality_and_history(tmp_path,monkeypatch,capsys):
    monkeypatch.setenv('XDG_DATA_HOME',str(tmp_path/'data'));src=tmp_path/'source.txt';src.write_text(Z)
    assert main(['history','enable'])==0
    assert main(['convert','--input',str(src),'--output',str(tmp_path/'output')])==0
    assert history.records()[0]['output']=='output.txt' and 'Quality: no_detected_zawgyi' in capsys.readouterr().err
    assert main(['quality','--input',str(tmp_path/'output.txt')])==0
    assert 'no_detected_zawgyi' in capsys.readouterr().out
    assert main(['history','clear','--yes'])==0 and not history.records()

def test_batch_quality(tmp_path):
    src=tmp_path/'source';src.mkdir();(src/'a.txt').write_text(Z);result=batch_convert(str(src),str(tmp_path/'out'))
    assert result['files'][0]['quality']['status']=='no_detected_zawgyi'

def test_api_quality_endpoint():
    from fastapi.testclient import TestClient
    from para.api import app
    r=TestClient(app).post('/api/v1/quality',files={'file':('sample.txt',U.encode(),'text/plain')})
    assert r.status_code==200 and r.json()['status']=='no_detected_zawgyi' and r.json()['path']=='uploaded.txt'
