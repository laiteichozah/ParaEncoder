"""Device-local Office font selection; no downloads, telemetry or document history."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import unicodedata
from typing import Optional

from para.detect import MYANMAR_RUN, detect_legacy_font_run
from para.bundled_fonts import font_assets

MYANMAR_DEFAULT = "Noto Sans Myanmar"
PREFERRED_MYANMAR = ("Pyidaungsu", "Myanmar Text", MYANMAR_DEFAULT, "Noto Serif Myanmar",
                     "Padauk", "Myanmar Sangam MN", "Tharlon")
SCRIPT_PREFERENCES = {
    "latin": ("Arial", "Aptos", "Calibri", "Liberation Sans", "DejaVu Sans", "Noto Sans"),
    "han": ("Microsoft YaHei", "SimSun", "Noto Sans CJK SC", "Noto Sans SC", "PingFang SC", "Arial Unicode MS"),
    "devanagari": ("Nirmala UI", "Mangal", "Noto Sans Devanagari", "Kohinoor Devanagari"),
    "thai": ("Tahoma", "Leelawadee UI", "Noto Sans Thai", "Thonburi"),
}
# Explicit legacy font names only; never infer from a generic font name.
LEGACY_FONTS = {"zawgyi", "zawgyione", "zawgyione2008", "zawgyione2009", "zawgyi2008", "zawgyi2009"}


def is_legacy_font(name):
    return bool(name and re.sub(r"[^a-z0-9]", "", name.lower()) in LEGACY_FONTS)


def _clean_name(value: str) -> str:
    value = value.strip()
    if not value or len(value) > 120 or any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise ValueError("Enter a valid installed font family name (1–120 characters).")
    if is_legacy_font(value):
        raise ValueError("Choose a Unicode Myanmar font, not a Zawgyi font.")
    return value


def _dedup(names):
    unique = {}
    for name in names:
        try:
            name = _clean_name(str(name))
        except ValueError:
            continue
        unique.setdefault(name.casefold(), name)
        if len(unique) >= 4096:
            break
    return tuple(sorted(unique.values(), key=str.casefold))


@dataclass(frozen=True)
class FontInventory:
    families: tuple[str, ...] = ()
    # None means glyph coverage is not known, not that no fonts support Myanmar.
    myanmar: Optional[tuple[str, ...]] = None
    source: str = "unavailable"


def _fontconfig(language=None):
    command = shutil.which("fc-list")
    if not command:
        return None
    args = [command]
    if language:
        args.append(":lang=" + language)
    args += ["--format", "%{family}\n"]
    try:
        result = subprocess.run(args, capture_output=True, timeout=3, check=True)
        if len(result.stdout) > 4_000_000:
            return None
        return _dedup(name for line in result.stdout.decode("utf-8", errors="replace").splitlines()
                      for name in line.split(","))
    except (OSError, subprocess.SubprocessError):
        return None


def _windows_fonts():
    try:
        import winreg
    except ImportError:
        return None
    names = []
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(hive, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts") as key:
                for i in range(4096):
                    try:
                        label, _, _ = winreg.EnumValue(key, i)
                    except OSError:
                        break
                    label = re.sub(r"\s*\([^)]*\)$", "", label).strip()
                    for name in label.split(" & "):
                        names.append(name)
                        # Many registry values include face/style rather than family.
                        names.append(re.sub(r"\s+(?:Regular|Bold|Italic|Light|Medium|Semibold|Bold Italic)$", "",
                                            name, flags=re.I))
        except OSError:
            continue
    return _dedup(names) if names else None


def _mac_fonts():
    # system_profiler is an optional, local read-only fallback if fontconfig is absent.
    command = shutil.which("system_profiler")
    if not command:
        return None
    try:
        result = subprocess.run([command, "SPFontsDataType", "-json"], capture_output=True,
                                timeout=6, check=True)
        if len(result.stdout) > 8_000_000:
            return None
        root = json.loads(result.stdout)
        names = []
        for font in root.get("SPFontsDataType", [])[:4096]:
            if font.get("enabled") in ("no", "0", False):
                continue
            for face in font.get("typefaces", [])[:64]:
                name = face.get("family")
                if name:
                    names.append(name)
        return _dedup(names) if names else None
    except (OSError, subprocess.SubprocessError, ValueError, TypeError):
        return None


@lru_cache(maxsize=1)
def discover_fonts() -> FontInventory:
    system = platform.system()
    if system == "Windows":
        result = _windows_fonts()
        if result is not None:
            return FontInventory(result, None, "Windows font registry")
    # fc-list also works where installed on macOS/Windows.
    families = _fontconfig()
    if families is not None:
        return FontInventory(families, _fontconfig("my"), "fontconfig")
    if system == "Darwin":
        result = _mac_fonts()
        if result is not None:
            return FontInventory(result, None, "macOS font inventory")
    return FontInventory()


def preference_path() -> Path:
    if os.environ.get("XDG_CONFIG_HOME"):
        root = Path(os.environ["XDG_CONFIG_HOME"])
    elif platform.system() == "Windows" and os.environ.get("APPDATA"):
        root = Path(os.environ["APPDATA"])
    elif platform.system() == "Darwin":
        root = Path.home() / "Library" / "Application Support"
    else:
        root = Path.home() / ".config"
    return root / "paraencoder" / "font.json"


def saved_font():
    path = preference_path()
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 4096:
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        name = data.get("myanmar_font")
        return _clean_name(name) if isinstance(name, str) else None
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def save_font(name: Optional[str]):
    """Write only after an explicit local user setting action."""
    path = preference_path()
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise OSError("Unsafe font preference path.")
    if name is None:
        if path.exists():
            path.unlink()
        return
    name = resolve_font(name, use_saved=False, strict=True).myanmar
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".font-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"myanmar_font": name}, f, ensure_ascii=False)
        if path.is_symlink():
            raise OSError("Unsafe font preference path.")
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


@dataclass(frozen=True)
class FontPlan:
    myanmar: str
    source: str
    warning: str = ""
    latin: str = "Arial"
    han: str = "Noto Sans CJK SC"
    devanagari: str = "Noto Sans Devanagari"
    thai: str = "Noto Sans Thai"

    def for_script(self, script):
        return getattr(self, script, None)


def resolve_font(requested: Optional[str] = None, *, use_saved=True, strict=False,
                 inventory: Optional[FontInventory] = None) -> FontPlan:
    inv = inventory if inventory is not None else discover_fonts()
    installed = {n.casefold(): n for n in inv.families}
    myanmar = {n.casefold(): n for n in inv.myanmar} if inv.myanmar is not None else None
    selected = requested or (saved_font() if use_saved else None)
    warning = ""
    if selected:
        selected = _clean_name(selected)
        bundled = {name.casefold(): name for name in font_assets()}
        if selected.casefold() in bundled and selected.casefold() not in installed:
            # Explicit selection only. App-local assets are NOT OS-installed
            # fonts; name the requested family without silently preferring it
            # in Automatic mode or embedding it in the resulting document.
            selected = bundled[selected.casefold()]
            warning = ("Selected font is bundled with ParaEncoder for app-local use, not verified "
                       "as system-installed. Office files reference the family name; "
                       "install it separately where the document will be opened.")
        elif not installed:
            if inv.source != "unavailable":
                if requested is not None and strict:raise ValueError("No installed fonts were found; cannot save the requested family.")
                selected = None
                warning = "No installed font families were found; using the automatic fallback."
            else:
                warning = "Font discovery unavailable; selected font availability and Myanmar glyph coverage are not verified."
        elif selected.casefold() not in installed:
            if requested is not None and strict:
                raise ValueError(f"Font is not in the installed font inventory: {selected}")
            warning = ("Requested font is not installed; using automatic Myanmar font selection." if requested is not None else "Saved font is no longer installed; using automatic Myanmar font selection.")
            selected = None
        elif myanmar is not None and selected.casefold() not in myanmar:
            if requested is not None and strict:
                raise ValueError(f"Installed font is not reported to support Myanmar: {selected}")
            warning = ("Requested font is not reported to support Myanmar; using automatic selection." if requested is not None else "Saved font is not reported to support Myanmar; using automatic selection.")
            selected = None
        elif myanmar is None:
            warning = "Myanmar glyph coverage cannot be verified by this device's font inventory."
        if selected and selected.casefold() in installed:
            selected = installed[selected.casefold()]
        source = "explicit" if requested is not None else "saved"
    if not selected:
        pool = myanmar if myanmar is not None else installed
        selected = next((pool[n.casefold()] for n in PREFERRED_MYANMAR if n.casefold() in pool), None)
        if selected is None and myanmar:
            selected = next(iter(myanmar.values()))
        if selected is None:
            selected = MYANMAR_DEFAULT
            warning = ((warning+" ") if warning else "") + "No verified installed Myanmar font found; Noto Sans Myanmar is named in the file as a fallback. Install a suitable font yourself if necessary."
            source = "unverified fallback"
        else:
            source = "automatic installed preference"
            if myanmar is None:
                warning = warning or "Font family is installed; Myanmar glyph coverage not verified by this platform."
    options = {}
    for script, prefs in SCRIPT_PREFERENCES.items():
        options[script] = next((installed[n.casefold()] for n in prefs if n.casefold() in installed),
                               prefs[0] if script == "latin" else next(n for n in prefs if n.startswith("Noto ")))
    return FontPlan(selected, source, warning, **options)


def myanmar_safe(value: str) -> bool:
    """Explicit legacy font + ordinary Myanmar digits permits font migration only."""
    if value and all("\u1040" <= ch <= "\u1049" for ch in value):
        return True
    return detect_legacy_font_run(value) in {"zawgyi", "unicode"}


def safe_to_migrate_font(text):
    runs = MYANMAR_RUN.findall(text)
    return bool(runs) and all(myanmar_safe(value) for value in runs)


def _script(ch):
    n = ord(ch)
    if (0x3400 <= n <= 0x9FFF or 0xF900 <= n <= 0xFAFF or
            0x20000 <= n <= 0x323AF):
        return "han"
    if 0x0900 <= n <= 0x097F or 0xA8E0 <= n <= 0xA8FF or 0x11B00 <= n <= 0x11B5F:
        return "devanagari"
    if 0x0E00 <= n <= 0x0E7F:
        return "thai"
    if "LATIN" in unicodedata.name(ch, "") or "0" <= ch <= "9":
        return "latin"
    if unicodedata.category(ch)[0] in "ZPM" or ch.isspace():
        return None
    return "other"


def _foreign_tokens(value):
    return [(_script(ch), ch) for ch in value]


def font_segments(original: str, converted: str):
    """Map converted Myanmar runs to original evidence without touching other text.

    Return script/text pairs, retaining ambiguous Myanmar in 'protected' segments.
    If the converter changes anything outside Myanmar runs, return None so callers
    avoid speculative font splitting. Adjacent combining marks/punctuation retain
    their neighboring script. No text is discarded.
    """
    before = list(MYANMAR_RUN.finditer(original))
    after = list(MYANMAR_RUN.finditer(converted))
    if len(before) != len(after):
        return None
    tokens = []
    a = b = 0
    for m, n in zip(before, after):
        outside = original[a:m.start()]
        if outside != converted[b:n.start()]:
            return None
        tokens.extend(_foreign_tokens(outside))
        tokens.append(("myanmar" if myanmar_safe(m.group()) else "protected", n.group()))
        a, b = m.end(), n.end()
    if original[a:] != converted[b:]:
        return None
    tokens.extend(_foreign_tokens(original[a:]))
    if not tokens:
        return []
    # Punctuation/spaces before a foreign strong script can use its font.
    nxt = [None] * len(tokens)
    current = None
    for i in range(len(tokens)-1, -1, -1):
        nxt[i] = current
        if tokens[i][0]:
            current = tokens[i][0]
    result = []
    previous = None
    for i, (kind, text) in enumerate(tokens):
        if kind is None:
            if text and unicodedata.category(text[0]).startswith("M"):
                kind = previous or nxt[i] or "other"
            else:
                kind = (nxt[i] if nxt[i] in SCRIPT_PREFERENCES else previous) or nxt[i] or "other"
        else:
            previous = kind
        if result and result[-1][0] == kind:
            result[-1] = (kind, result[-1][1] + text)
        else:
            result.append((kind, text))
    assert "".join(text for _, text in result) == converted
    return result
