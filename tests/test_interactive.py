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
    with patch("builtins.input",side_effect=["2","1",str(p),"2","n","n","y",str(out),"0","0"]):
        assert main([])==0
    assert out.read_text()=="တောင်" and p.read_text()=="ေတာင္"

def test_command_mode(capsys):
    with patch("builtins.input",side_effect=["1","--version","0","0"]):
        assert main([])==0
    assert __version__ in capsys.readouterr().out

def test_guided_force_default_and_auto_preserve(tmp_path,capsys):
    raw="မဂၤလာပါ"
    protected="ၵႂၢမ်းတႆး မင်္ဂလာပါ"
    p=tmp_path/"legacy.txt";p.write_text(raw,encoding="utf8")
    out=tmp_path/"converted.txt"
    # Enter selects Force. Preview and actual conversion must share the mode.
    with patch("builtins.input",side_effect=["2","1",str(p),"","n","n","y",str(out),"0","0"]):
        assert main([])==0
    assert out.read_text()=="မင်္ဂလာပါ" and p.read_text()==raw
    logs=capsys.readouterr().out
    assert "Force can corrupt valid text" in logs
    assert "Force Zawgyi" in logs
    p=tmp_path/"mixed.txt";p.write_text(protected,encoding="utf8")
    # Auto explicitly selected, mixed content must stay unchanged.
    with patch("builtins.input",side_effect=["2","1",str(p),"2","n","n","0","0"]):
        assert main([])==0
    assert p.read_text()==protected
    assert not (tmp_path/"mixed_unicode.txt").exists()
    assert "Nothing to convert" in capsys.readouterr().out


def test_guided_force_preview_dry_run_and_back(tmp_path,capsys):
    p=tmp_path/"legacy.txt";p.write_text("မဂၤလာပါ",encoding="utf8")
    with patch("builtins.input",side_effect=["2","3",str(p),"1","y","n","3",str(p),"0","0","0"]):
        assert main([])==0
    logs=capsys.readouterr().out
    assert "မင်္ဂလာပါ" in logs
    assert p.read_text()=="မဂၤလာပါ"
    assert list(tmp_path.iterdir())==[p]


def test_guided_pasted_force_auto_and_back(capsys):
    with patch("builtins.input",side_effect=["2","5","မဂၤလာပါ","","5","ၵႂၢမ်းတႆး မင်္ဂလာပါ","2","5","မဂၤလာပါ","0","0","0"]):
        assert main([])==0
    logs=capsys.readouterr().out
    assert "မင်္ဂလာပါ" in logs and "ၵႂၢမ်းတႆး မင်္ဂလာပါ" in logs
    assert logs.count("Converted text")==2


def test_guided_force_still_requires_overwrite(tmp_path):
    p=tmp_path/"legacy.txt";p.write_text("မဂၤလာပါ",encoding="utf8")
    out=tmp_path/"converted.txt";out.write_text("existing",encoding="utf8")
    with patch("builtins.input",side_effect=["2","1",str(p),"1","n","n","y",str(out),"n","0","0","0"]):
        assert main([])==0
    assert p.read_text()=="မဂၤလာပါ" and out.read_text()=="existing"
