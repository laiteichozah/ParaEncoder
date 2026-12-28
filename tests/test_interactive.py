from para import __version__
from unittest.mock import patch
from para.cli import main

def test_exit_interactive(capsys):
    with patch("builtins.input", side_effect=["0"]):
        assert main([])==0
    assert "Guided interactive mode" in capsys.readouterr().out

def test_guided_verify_file(tmp_path,capsys):
    p=tmp_path/"input.txt";p.write_text("Hello",encoding="utf-8")
    with patch("builtins.input",side_effect=["2","2",str(p),"n","0","0"]):
        assert main([])==0
    assert "No Myanmar text found" in capsys.readouterr().out

def test_guided_convert_file(tmp_path):
    p=tmp_path/"in.txt";p.write_text("ေတာင္",encoding="utf8")
    out=tmp_path/"out.txt"
    with patch("builtins.input",side_effect=["2","1",str(p),"n","n","y",str(out),"0","0"]):
        assert main([])==0
    assert out.read_text()=="တောင်" and p.read_text()=="ေတာင္"

def test_command_mode(capsys):
    with patch("builtins.input",side_effect=["1","--version","0","0"]):
        assert main([])==0
    assert __version__ in capsys.readouterr().out
