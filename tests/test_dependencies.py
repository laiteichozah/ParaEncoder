from unittest.mock import patch,Mock
import sys
import pytest
from para import dependencies as d
from para.cli import main

def test_dependency_inventory_without_install(capsys):
    with patch('para.dependencies.installed',side_effect=lambda req:None if req.distribution=='python-docx' else '1.0'),patch('para.dependencies.subprocess.run') as run:
        d.show_dependencies(detailed=True)
        run.assert_not_called()
    text=' '.join(capsys.readouterr().out.split())
    assert '✓ Core QR support: Installed' in text and '! Office files: Missing: python-docx' in text and 'Not installed' in text

def test_setup_cancel_never_runs_pip():
    with patch('para.dependencies.installed',side_effect=lambda req:'1.0' if req.distribution=='pip' else None),patch('para.dependencies.subprocess.run') as run:
        assert not d.install_group('office',lambda *args:False)
        run.assert_not_called()

def test_setup_already_installed_never_prompts():
    with patch('para.dependencies.installed',return_value='1.0'),patch('para.dependencies.subprocess.run') as run:
        confirm=Mock();assert d.install_group('office',confirm);confirm.assert_not_called();run.assert_not_called()

def test_setup_install_fixed_command_and_recheck():
    installed={'pip':'25'}
    def perform(args,check):
        assert args==[sys.executable,'-m','pip','install','python-docx>=1.0','openpyxl>=3.1','odfpy>=1.4','lxml>=3.1']
        assert check is False
        installed.update({'python-docx':'1.2','openpyxl':'3.1.5','odfpy':'1.4','lxml':'5.1'})
        return Mock(returncode=0)
    with patch('para.dependencies.installed',side_effect=lambda req:installed.get(req.distribution)),patch('para.dependencies.subprocess.run',side_effect=perform):
        assert d.install_group('office',lambda prompt,default: default is False)

def test_setup_failure_and_invalid_group(capsys):
    with patch('para.dependencies.installed',side_effect=lambda req:'25' if req.distribution=='pip' else None),patch('para.dependencies.subprocess.run',return_value=Mock(returncode=1)) as run:
        assert not d.install_group('api',lambda *args:True)
        assert not d.install_group('evil; rm -rf /',lambda *args:True)
        assert run.call_count==1
    assert 'Installation incomplete' in capsys.readouterr().out

def test_cli_dependency_and_about_and_guided_setup(capsys):
    with patch('builtins.input',side_effect=['1','about','deps','back','3','0','2','9','0','0','0']):assert main([])==0
    out=capsys.readouterr().out
    assert 'About ParaEncoder' in out and out.count('Dependency status | local check')>=4 and 'Dependency setup' in out
