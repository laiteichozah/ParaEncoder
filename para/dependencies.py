"""Local dependency inventory and explicit opt-in setup for interactive users."""
from __future__ import annotations
from importlib import invalidate_caches
from importlib.metadata import version, PackageNotFoundError
from importlib.util import find_spec
import shutil
import subprocess
import sys
from dataclasses import dataclass
from para.terminal_ui import heading, note

@dataclass(frozen=True)
class Requirement:
    distribution: str
    module: str
    requirement: str

GROUPS = {
    'core': ('Core QR support', (Requirement('qrcode','qrcode','qrcode>=7.4'),)),
    'office': ('Office files', (Requirement('python-docx','docx','python-docx>=1.0'),Requirement('openpyxl','openpyxl','openpyxl>=3.1'),Requirement('odfpy','odf','odfpy>=1.4'),Requirement('lxml','lxml','lxml>=3.1'))),
    'verify': ('Translation verification', (Requirement('polib','polib','polib>=1.2'),Requirement('PyYAML','yaml','PyYAML>=6'))),
    'api': ('Local REST API', (Requirement('fastapi','fastapi','fastapi>=0.110'),Requirement('uvicorn','uvicorn','uvicorn>=0.27'),Requirement('python-multipart','python_multipart|multipart','python-multipart>=0.0.9'))),
}

def installed(req):
    """Check local metadata and import availability without importing packages."""
    try:
        value=version(req.distribution)
        if not any(find_spec(module) is not None for module in req.module.split("|")):return None
        return value
    except (PackageNotFoundError, ImportError, ValueError, OSError):
        return None

def inventory():
    return {group:{req.distribution:installed(req) for req in reqs} for group,(_,reqs) in GROUPS.items()}

def show_dependencies(*, detailed=False):
    heading('Dependency status | local check')
    for group,packages in inventory().items():
        missing=[name for name,v in packages.items() if v is None]
        label=GROUPS[group][0]
        if missing:note('! '+label,'Missing: '+', '.join(missing),'warning')
        else:note('✓ '+label,'Installed','good')
        if detailed:
            for name,v in packages.items():note(('✓ ' if v else '! ')+name,v or 'Not installed','good' if v else 'warning')
    node=shutil.which('node')
    note(('✓ ' if node else '! ')+'Node.js','Available for JavaScript syntax verification' if node else 'Optional; install Node.js separately for JavaScript syntax checks.','good' if node else 'warning')
    pip=installed(Requirement('pip','pip','pip'))
    note(('✓ ' if pip else '! ')+'pip',pip or 'Unavailable; install pip using your Python environment first.','good' if pip else 'warning')
    note('Note','Optional packages are needed only for their feature. Installed status is a local inventory, not a full compatibility test.')


def install_group(group, confirm):
    """Install only an approved fixed group in the currently running Python environment."""
    if group not in GROUPS:
        note('Setup','Use install core, install office, install verify or install api.','warning');return False
    label,reqs=GROUPS[group]
    if all(installed(req) for req in reqs):
        note('✓ '+label,'Already installed; nothing to install.','good');return True
    if not installed(Requirement('pip','pip','pip')):
        note('Setup','pip is not available in this Python environment.','warning');return False
    note('Packages',', '.join(req.requirement for req in reqs))
    note('Install','Uses pip in this Python environment and may download packages. No documents are uploaded.')
    if group=='office':note('Termux','If lxml is slow to build, install the Termux python-lxml package first.','warning')
    if group=='api':note('Termux','REST API dependencies may need Rust/pydantic-core. Install only if you need the API.','warning')
    if not confirm(f'Install {label} dependencies?',False):
        note('Setup','Cancelled; no packages installed.');return False
    try:
        result=subprocess.run([sys.executable,'-m','pip','install',*[req.requirement for req in reqs]],check=False)
    except (OSError,KeyboardInterrupt) as exc:
        note('Install interrupted',exc or 'Cancelled','warning');return False
    invalidate_caches()
    complete=result.returncode==0 and all(installed(req) for req in reqs)
    note('✓ Installed' if complete else 'Installation incomplete',label,'good' if complete else 'warning')
    show_dependencies(detailed=True)
    return complete
