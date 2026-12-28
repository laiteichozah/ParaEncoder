import io
from unittest.mock import patch
from para.cli import main
from para import terminal_ui as ui
from para.branding import support_qr

class Terminal(io.StringIO):
    def isatty(self):return True

def test_mode_menu_color_and_plain(monkeypatch):
    monkeypatch.delenv('NO_COLOR',raising=False);monkeypatch.setenv('TERM','xterm')
    out=Terminal()
    with patch('sys.stdout',out):ui.menu('Choose usage mode',{'1':'Command-line mode','2':'Guided interactive mode','0':'Quit'},'2')
    assert '\x1b[1;36m' in out.getvalue() and '\x1b[1;32m[recommended]' in out.getvalue()
    monkeypatch.setenv('NO_COLOR','1');out=Terminal()
    with patch('sys.stdout',out):ui.menu('Guided mode',{'1':'Convert','0':'Back'},'1')
    assert '\x1b' not in out.getvalue() and '[recommended]' in out.getvalue()

def test_guided_help(capsys):
    with patch('builtins.input',side_effect=['2','8','0','0']):assert main([])==0
    out=capsys.readouterr().out
    assert 'Guided mode | Help' in out and 'Output name' in out and 'Overwrite defaults to No' in ' '.join(out.split())

def test_command_help_mode(capsys):
    with patch('builtins.input',side_effect=['1','help','help convert','back','0']):assert main([])==0
    out=capsys.readouterr().out
    assert 'Quick commands' in out and 'Quick start:' in out and '--overwrite' in out

def test_guided_report_no_control_escape(capsys):
    rep={'path':'a\x1b[31m.txt','format':'txt','syntax':'passed','zawgyi_runs':2,'unicode_runs':3,'unknown_runs':1,'message':'Review manually','samples':[{'before':'old','after':'new'}]}
    ui.format_report(rep);out=capsys.readouterr().out
    assert '\x1b' not in out and 'File inspection' in out and 'Manual-review runs: 1' in out and 'Before: old' in out

def test_guided_file_browser_selection(tmp_path, monkeypatch, capsys):
    from para import interactive
    src=tmp_path/'sample.txt';src.write_text('hello');monkeypatch.setattr(interactive,'initial_folder',lambda:tmp_path)
    with patch('builtins.input',side_effect=['1']):assert interactive.browse()==src
    out=capsys.readouterr().out
    assert 'File browser' in out and 'sample.txt' in out

def test_compact_qr():
    qr=support_qr();assert len(qr)==17 and all(len(row)==33 for row in qr)

def test_quit_confirmed_from_guided_menu(capsys):
    with patch('builtins.input',side_effect=['2','Q','yes']):assert main([])==0
    out=capsys.readouterr().out;assert 'Quit' in out and 'Goodbye!' in out

def test_quit_cancel_stays_at_current_prompt(capsys):
    with patch('builtins.input',side_effect=['2','q','','8','0','0']):assert main([])==0
    out=capsys.readouterr().out;assert 'Quit cancelled.' in out and 'Guided mode | Help' in out

def test_quit_from_file_input_and_command_mode(capsys):
    with patch('builtins.input',side_effect=['2','1','q','y']):assert main([])==0
    assert 'Goodbye!' in capsys.readouterr().out
    with patch('builtins.input',side_effect=['1','q','no','help','Q','y']):assert main([])==0
    out=capsys.readouterr().out;assert 'Quit cancelled.' in out and 'Quick start:' in out and 'Goodbye!' in out
