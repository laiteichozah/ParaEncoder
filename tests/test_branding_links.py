import io
import re
from unittest.mock import patch
import pytest
from para.branding import RESOURCES, banner, hyperlinks_supported, resource_text, terminal_link
from para.cli import main

class TTY(io.StringIO):
    def isatty(self): return True

@pytest.fixture
def env(monkeypatch):
    for name in ('PARA_HYPERLINKS','WT_SESSION','KITTY_WINDOW_ID','WEZTERM_PANE','TERM_PROGRAM','VTE_VERSION','KONSOLE_VERSION','TMUX','STY'):
        monkeypatch.delenv(name,raising=False)
    monkeypatch.setenv('TERM','xterm-256color')
    return monkeypatch

def test_link_capable_terminal(env):
    env.setenv('WT_SESSION','yes')
    out=TTY();text=terminal_link('Website','https://laitei.dev',out)
    assert text=='\x1b]8;;https://laitei.dev\x1b\\Website\x1b]8;;\x1b\\: https://laitei.dev'
    assert hyperlinks_supported(out)

def test_plain_fallback(env):
    assert not hyperlinks_supported(TTY())
    env.setenv('PARA_HYPERLINKS','1')
    assert hyperlinks_supported(TTY())
    assert '\x1b' not in resource_text(io.StringIO())
    env.setenv('PARA_HYPERLINKS','0');assert '\x1b' not in resource_text(TTY())
    for _,url in RESOURCES: assert url in resource_text(TTY())

def test_known_terminal_and_multiplexer(env):
    env.setenv('VTE_VERSION','7600');assert hyperlinks_supported(TTY())
    env.setenv('TMUX','session');assert not hyperlinks_supported(TTY())
    env.setenv('PARA_HYPERLINKS','1');assert hyperlinks_supported(TTY())
    env.setenv('TERM','dumb');assert not hyperlinks_supported(TTY())

def test_startup_links_below_qr(env):
    env.setenv('TERM_PROGRAM','WezTerm')
    output=TTY()
    with patch('sys.stdout',output),patch('para.branding.support_qr',return_value=['QR code']):banner()
    result=output.getvalue();assert result.index('QR code')<result.index('Resources:')
    for label,url in RESOURCES: assert f'\x1b]8;;{url}\x1b\\{label}' in result

def test_help_plain_links(capsys):
    with pytest.raises(SystemExit) as err:main(['--help'])
    assert err.value.code==0
    text=capsys.readouterr().out;assert 'Resources:' in text and '\x1b' not in text
    for phrase in ('Quick start:', 'Adds .docx automatically', '--overwrite', '--dry-run', 'para serve --port 8000', 'does not send telemetry'):
        assert phrase in text
    for _,url in RESOURCES: assert url in text
