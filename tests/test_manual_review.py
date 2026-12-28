from zipfile import ZipFile
from pathlib import Path
import pytest
from para.review import review_file
from para.quality import quality_check
from para.batch import batch_convert
from para.cli import main
Z='ေတာင္';U='တောင်';SHAN='ၵႂၢမ်း'

def test_text_locations_no_excerpts_and_privacy(tmp_path):
    p=tmp_path/'input.txt';p.write_text('English\nabc '+Z+' '+SHAN+'\n'+U,encoding='utf8');before=p.read_bytes()
    r=review_file(str(p));assert r['finding_count']==2 and r['status']=='review_required' and p.read_bytes()==before
    first=r['findings'][0];assert first['line']==2 and first['column']==5 and first['location']=='Line 2, column 5' and 'text' not in first
    assert review_file(str(p),show_text=True)['findings'][0]['text']==Z
    assert review_file(str(p),max_findings=1)['truncated']
    assert quality_check(str(p))['review']['finding_count']==2

def test_word_paragraph_location(tmp_path):
    from docx import Document
    p=tmp_path/'input.docx';d=Document();d.add_paragraph('English');r=d.add_paragraph().add_run(Z);r.font.name='Zawgyi-One';d.save(p)
    result=review_file(str(p));f=result['findings'][0];assert f['part']=='word/document.xml' and f['paragraph']==2 and f['run']==1 and f['legacy_font_hint']
    assert 'page' not in f['location']

def test_excel_sheet_cell_location_formula_skipped(tmp_path):
    from openpyxl import Workbook
    p=tmp_path/'input.xlsx';w=Workbook();w.active.title='Market';w.active['B3']=SHAN;w.active['C4']='="'+Z+'"';w.save(p);w.close()
    report=review_file(str(p));assert report['finding_count']==1
    assert report['findings'][0]['location']=='Market!B3'

def test_pptx_reordered_slide_index_and_notes(tmp_path):
    from pptx import Presentation
    from pptx.util import Inches
    p=tmp_path/'slides.pptx';d=Presentation();a=d.slides.add_slide(d.slide_layouts[6]);a.shapes.add_textbox(0,0,Inches(2),Inches(1)).text=SHAN;a.notes_slide.notes_text_frame.text=Z
    b=d.slides.add_slide(d.slide_layouts[6]);b.shapes.add_textbox(0,0,Inches(2),Inches(1)).text='English'
    # Move slide1.xml to second position without renaming its package part.
    ids=d.slides._sldIdLst;first=ids[0];ids.remove(first);ids.append(first);d.save(p)
    report=review_file(str(p));assert report['finding_count']==2
    assert {item['slide'] for item in report['findings']}=={2}
    assert any('speaker notes' in item['location'] for item in report['findings'])

def test_odt_paragraph_location(tmp_path):
    from odf.opendocument import OpenDocumentText
    from odf.text import P,Span
    p=tmp_path/'input.odt';d=OpenDocumentText();d.text.addElement(P(text='English'));q=P();q.addElement(Span(text=SHAN));d.text.addElement(q);d.save(str(p))
    r=review_file(str(p));assert r['finding_count']==1 and r['findings'][0]['paragraph']==2 and 'content.xml' in r['findings'][0]['location']

def test_batch_mixed_formats_review_and_safety(tmp_path):
    from docx import Document
    from openpyxl import Workbook,load_workbook
    from pptx import Presentation
    from pptx.util import Inches
    from odf.opendocument import OpenDocumentText
    from odf.text import P
    source=tmp_path/'input';source.mkdir();nested=source/'nested';nested.mkdir();out=tmp_path/'output';out.mkdir()
    doc=Document();doc.add_paragraph(Z+' '+SHAN);doc.save(source/'word.docx')
    wb=Workbook();wb.active['B3']=Z;wb.active['C4']=SHAN;wb.active['D5']='=1+1';wb.save(source/'excel.xlsx');wb.close()
    ppt=Presentation();slide=ppt.slides.add_slide(ppt.slide_layouts[6]);slide.shapes.add_textbox(0,0,Inches(3),Inches(1)).text=Z+' '+SHAN;ppt.save(nested/'slides.pptx')
    odt=OpenDocumentText();odt.text.addElement(P(text=Z+' '+SHAN));odt.save(str(source/'doc.odt'))
    (source/'text.txt').write_text(Z+' '+SHAN);(source/'skip.pdf').write_bytes(b'%PDF mock');(source/'existing.txt').write_text(Z);(out/'existing.txt').write_text('keep existing');(source/'clean.txt').write_text(U)
    originals={p.relative_to(source):p.read_bytes() for p in source.rglob('*') if p.is_file()}
    dry=batch_convert(str(source),str(tmp_path/'dry'),recursive=True,dry_run=True);assert dry['converted']==6 and not (tmp_path/'dry').exists()
    result=batch_convert(str(source),str(out),recursive=True)
    assert result['converted']==5 and result['unchanged']==1 and result['skipped']==2 and result['failed']==0
    for e in result['files']:
        if e['status']=='converted':
            assert e['quality']['zawgyi_runs']==0 and e['quality']['review']['finding_count']==1
            assert 'text' not in e['quality']['review']['findings'][0]
    assert (out/'existing.txt').read_text()=='keep existing';assert (out/'clean.txt').read_text()==U
    assert load_workbook(out/'excel.xlsx').active['D5'].value=='=1+1'
    assert (out/'nested'/'slides.pptx').exists()
    assert all((source/path).read_bytes()==value for path,value in originals.items())

def test_cli_and_api_review(tmp_path,capsys):
    from fastapi.testclient import TestClient
    from para.api import app
    src=tmp_path/'input.txt';src.write_text(Z);assert main(['review','--input',str(src)])==1
    assert 'Line 1, column 1' in capsys.readouterr().out
    r=TestClient(app).post('/api/v1/review',files={'file':('input.txt',Z.encode(),'text/plain')});assert r.status_code==200 and r.json()['path']=='uploaded.txt' and 'text' not in r.json()['findings'][0]
