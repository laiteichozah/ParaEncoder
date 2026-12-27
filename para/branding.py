"""Local startup banner and optional support information."""
from __future__ import annotations
import io
import shutil
import sys
from para import __version__

WEBSITE="https://laitei.dev"
REPOSITORY="https://github.com/laiteichozah/ParaEncoder"
ISSUES=REPOSITORY+"/issues"
README=REPOSITORY+"/blob/main/README.md"
DOCUMENTATION=REPOSITORY+"/blob/main/docs/USER_GUIDE.md"
API_DOCS=REPOSITORY+"/blob/main/docs/API.md"
SUPPORT="https://buymeacoffee.com/laitei"

LOGO=[
"  ____   _    ____      _    ",
" |  _ \\ / \\  |  _ \\    / \\   ",
" | |_) / _ \\ | |_) |  / _ \\  ",
" |  __/ ___ \\|  _ <  / ___ \\ ",
" |_| /_/   \\_\\|_| \\_\\/_/   \\_\\",
"",
" ParaEncoder v"+__version__,
" Burmese Zawgyi → Unicode",
" Developed by Laitei",
"",
" Optional support:",
" Buy Me a Coffee",
]
def support_qr():
    """Generate, do not download, a QR code containing only the support URL."""
    try:
        import qrcode
        qr=qrcode.QRCode(border=4,error_correction=qrcode.constants.ERROR_CORRECT_M)
        qr.add_data(SUPPORT);qr.make(fit=True)
        buffer=io.StringIO()
        # On a dark terminal the light background and dark modules remain distinct.
        qr.print_ascii(out=buffer,tty=False,invert=True)
        return buffer.getvalue().splitlines()
    except (ImportError,UnicodeError):
        return []

def banner():
    qr=support_qr()
    width=shutil.get_terminal_size((80,24)).columns
    left=max(map(len,LOGO))+3
    right=max(map(len,qr),default=0)
    print()
    if qr and width>=left+right:
        for i in range(max(len(LOGO),len(qr))):
            print((LOGO[i] if i<len(LOGO) else "").ljust(left)+(qr[i] if i<len(qr) else ""))
    else:
        print("\n".join(LOGO))
        if qr: print("\n".join(qr))
    print(" Support (optional): "+SUPPORT)
    print(" Website: "+WEBSITE)
    print(" Found a bug? "+ISSUES)
    print(" README: "+README)
    print(" Documentation: "+DOCUMENTATION)
    print(" REST / Python API: "+API_DOCS)
