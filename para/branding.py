"""Local startup banner and optional support information."""
from __future__ import annotations
import io
import os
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
RESOURCES = (
    ("Support (optional)", SUPPORT),
    ("Website", WEBSITE),
    ("Report a bug", ISSUES),
    ("README", README),
    ("Documentation", DOCUMENTATION),
    ("REST / Python API", API_DOCS),
)


def hyperlinks_supported(stream=None):
    """Best-effort OSC 8 detection; never add escape codes to redirected output."""
    stream = sys.stdout if stream is None else stream
    if not stream.isatty() or os.environ.get("TERM") == "dumb":
        return False
    override = os.environ.get("PARA_HYPERLINKS", "").casefold()
    if override in {"0", "false", "no", "off"}:
        return False
    if override in {"1", "true", "yes", "on"}:
        return True
    # Multiplexers may strip OSC 8. Let users opt in explicitly if supported.
    if os.environ.get("TMUX") or os.environ.get("STY"):
        return False
    if os.environ.get("WT_SESSION") or os.environ.get("KITTY_WINDOW_ID") or os.environ.get("WEZTERM_PANE"):
        return True
    term_program = os.environ.get("TERM_PROGRAM", "").casefold()
    if term_program in {"iterm.app", "wezterm", "vscode", "ghostty", "warpterminal", "contour", "hyper"}:
        return True
    try:
        return int(os.environ.get("VTE_VERSION", "0")) >= 5000 or int(os.environ.get("KONSOLE_VERSION", "0")) >= 220400
    except ValueError:
        return False


def terminal_link(label, url, stream=None):
    """Link a label, retaining the raw URL for terminals without OSC 8."""
    if hyperlinks_supported(stream):
        label = f"\033]8;;{url}\033\\{label}\033]8;;\033\\"
    return f"{label}: {url}"


def resource_text(stream=None):
    return "Resources:\n" + "\n".join("  " + terminal_link(label, url, stream) for label, url in RESOURCES)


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
        qr=qrcode.QRCode(border=4,error_correction=qrcode.constants.ERROR_CORRECT_L)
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
    from para.terminal_ui import heading
    heading("Resources:")
    print(resource_text().removeprefix("Resources:\n"))
