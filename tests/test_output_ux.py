import io
import os
import re
from pathlib import Path
from unittest.mock import patch
import pytest
from para.cli import main
from para.io import convert_file, output_file_path
from para.interactive import choose_output
from para.privacy import NOTICE, display_notice

@pytest.mark.parametrize('suffix',['.docx','.xlsx','.xlsm','.odt','.csv','.json','.po','.TXT'])
def test_inferred_extension(tmp_path,suffix):
    assert output_file_path(tmp_path/('input'+suffix),tmp_path/'result') == tmp_path/('result'+suffix)
    assert output_file_path(tmp_path/('input'+suffix),tmp_path/('result'+suffix)) == tmp_path/('result'+suffix)

def test_docx_extension_and_overwrite(tmp_path):
    docx=pytest.importorskip('docx'); source=tmp_path/'source.docx'
    d=docx.Document();d.add_paragraph('ေတာင္');d.save(source);before=source.read_bytes()
    dst=tmp_path/'result';actual=dst.with_suffix('.docx')
    convert_file(input_path=str(source),output_path=str(dst))
    assert docx.Document(actual).paragraphs[0].text=='တောင်'
    actual.write_bytes(b'old')
    with pytest.raises(FileExistsError):convert_file(input_path=str(source),output_path=str(dst))
    assert actual.read_bytes()==b'old'
    convert_file(input_path=str(source),output_path=str(dst),overwrite=True)
    assert docx.Document(actual).paragraphs[0].text=='တောင်'
    with pytest.raises(ValueError,match='separate'):convert_file(input_path=str(source),output_path=str(source.with_suffix('')),overwrite=True)
    with pytest.raises(ValueError,match='extension'):convert_file(input_path=str(source),output_path=str(tmp_path/'wrong.xlsx'))
    assert source.read_bytes()==before

def test_cli_noninteractive_overwrite(tmp_path,capsys):
    src=tmp_path/'in.txt';src.write_text('ေတာင္');dst=tmp_path/'out.txt';dst.write_text('old')
    args=['convert','--input',str(src),'--output',str(dst.with_suffix(''))]
    with pytest.raises(SystemExit) as err:main(args)
    assert err.value.code==2 and dst.read_text()=='old'
    assert main(args+['--overwrite'])==0 and dst.read_text()=='တောင်'
    assert 'Saved: '+str(dst) in capsys.readouterr().err

def test_terminal_yes_no_overwrite(tmp_path):
    src=tmp_path/'in.txt';src.write_text('ေတာင္');dst=tmp_path/'out.txt';dst.write_text('old')
    args=['convert','--input',str(src),'--output',str(dst.with_suffix(''))]
    with patch('sys.stdin.isatty',return_value=True),patch('builtins.input',return_value=''):
        assert main(args)==1 and dst.read_text()=='old'
    with patch('sys.stdin.isatty',return_value=True),patch('builtins.input',return_value='yes'):
        assert main(args)==0 and dst.read_text()=='တောင်'

def test_guided_rename_and_overwrite(tmp_path):
    source=tmp_path/'source.docx';source.touch();target=tmp_path/'old.docx';target.write_bytes(b'keep')
    with patch('builtins.input',side_effect=['old','n','new']):
        assert choose_output(source)==(tmp_path/'new.docx',False)
    with patch('builtins.input',side_effect=['old','y']):
        assert choose_output(source)==(target,True)
    with patch('builtins.input',side_effect=['source','different.xlsx','new']):
        assert choose_output(source)==(tmp_path/'new.docx',False)
    assert target.read_bytes()==b'keep'

class Terminal(io.StringIO):
    def isatty(self):return True

def test_privacy_notice_color_border_only(monkeypatch):
    monkeypatch.delenv('NO_COLOR',raising=False);monkeypatch.setenv('TERM','xterm'); monkeypatch.setenv('COLUMNS','40')
    stream=Terminal();display_notice(stream);raw=stream.getvalue();lines=raw.splitlines()
    assert 'PRIVACY NOTICE' in lines[0] and '\x1b[1;31m' in lines[0]
    assert all(len(re.sub(r'\x1b\[[0-9;]+m','',line))==40 for line in lines)
    assert '\x1b[0m ParaEncoder' in raw
    assert '\x1b[1;31mParaEncoder' not in raw

def test_privacy_notice_no_color(monkeypatch):
    monkeypatch.setenv('NO_COLOR','1');stream=Terminal();display_notice(stream)
    assert 'PRIVACY NOTICE' in stream.getvalue() and '\x1b' not in stream.getvalue()
    stream=io.StringIO();display_notice(stream);assert stream.getvalue()==NOTICE+'\n'
