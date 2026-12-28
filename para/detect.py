"""Conservative, deterministic Zawgyi detection for Burmese text."""
from __future__ import annotations
import re
from typing import Literal

Encoding = Literal["zawgyi", "unicode", "unknown"]
# Keep distinct runs separate, including Myanmar Extended-A/B.
MYANMAR_RUN = re.compile(r"[\u1000-\u109f\ua9e0-\ua9ff\uaa60-\uaa7f]+")
_EXTENDED = re.compile(r"[\ua9e0-\ua9ff\uaa60-\uaa7f]")
_LEGACY = re.compile(r"[\u105a\u1060-\u1097]")
# These forms also contain code points used by Shan and other languages.
# Never treat an extended character by itself as proof of Zawgyi.
_SHAN_CONTEXT = re.compile(r"[\u1075-\u1081][\u1082-\u1086\u1062-\u1064]")
_ZG_INITIAL = re.compile(r"^[\u1031\u103b\u103c\u103d\u103e]+[\u1000-\u1021]")
_ZG_BARE_ASAT = re.compile(r"\u1039(?![\u1000-\u1021])")
_ZG_LEGACY_CONTEXT = re.compile(r"[\u105a\u1060-\u1097].*\u1031[\u1000-\u1021]")
_UNI_KINZI = re.compile(r"\u1004\u103a\u1039[\u1000-\u1021]")
_UNI_ORDER = re.compile(r"[\u1000-\u1021][\u103b-\u103e]*[\u1031\u102b-\u1030\u1032\u1036-\u1038\u103a]")

def detect_run(text: str) -> Encoding:
    """Classify a single contiguous Myanmar-script run; err on preservation."""
    if not text:
        return "unknown"
    # Extended-A/B and characteristic Shan letter-vowel sequences are not
    # ordinary Zawgyi Burmese. The shared code points can otherwise corrupt
    # legitimate minority-language text.
    if _EXTENDED.search(text) or _SHAN_CONTEXT.search(text):
        return "unknown"
    if _UNI_KINZI.search(text):
        # A valid kinzi is strong Unicode evidence. Conflicting signs are
        # ambiguous; keep the run unchanged rather than converting all of it.
        if _ZG_INITIAL.search(text) or _ZG_BARE_ASAT.search(text) or _LEGACY.search(text):
            return "unknown"
        return "unicode"
    if _ZG_INITIAL.search(text):
        return "zawgyi"
    if _ZG_BARE_ASAT.search(text):
        # Virama at the end or before a vowel is not ordinary Unicode stacking.
        # When shared extended letters appear, require stronger evidence.
        return "unknown" if _LEGACY.search(text) else "zawgyi"
    if _ZG_LEGACY_CONTEXT.search(text):
        return "zawgyi"
    if _LEGACY.search(text):
        return "unknown"
    if _UNI_ORDER.search(text) or re.search(r"\u1039[\u1000-\u1021]",text):
        return "unicode"
    if re.search(r"[\u1000-\u1021][\u103b-\u103e]",text):
        return "unicode"
    return "unknown"

def detect_encoding(text: str) -> Encoding:
    """Return an unambiguous overall label, or unknown for mixed/uncertain text."""
    labels = {detect_run(m.group()) for m in MYANMAR_RUN.finditer(text)}
    if labels == {"zawgyi"}:
        return "zawgyi"
    if labels == {"unicode"}:
        return "unicode"
    return "unknown"

def is_zawgyi(text: str) -> bool:
    return detect_encoding(text) == "zawgyi"

# Explicit legacy fonts provide evidence, not proof, of the encoding.
_FONT_PROTECTED = re.compile(r"[\u1050-\u1059\u105b-\u105f\u1098-\u109f]")
_UNICODE_ASAT = re.compile(r"\u103a(?![\u102b-\u1038])")
_LEGACY_ORDER = re.compile(r"\u1036[\u102f\u1030]")
_FONT_MEDIAL_SEQUENCE = re.compile(r"\u103a[\u1000-\u1021]\u103c[\u102b\u102c]")

def detect_legacy_font_run(text: str) -> Encoding:
    """Font-aware classification; retain distinct minority-script and Unicode forms."""
    if not text or not any("\u1000" <= char <= "\u102a" for char in text):
        return detect_run(text)
    if (_EXTENDED.search(text) or _SHAN_CONTEXT.search(text) or _FONT_PROTECTED.search(text)):
        return "unknown"
    if _UNI_KINZI.search(text):
        return "unknown" if detect_run(text) == "unknown" else "unicode"
    if detect_run(text) == "zawgyi" or _LEGACY_ORDER.search(text):
        return "zawgyi"
    if (_UNICODE_ASAT.search(text) and not _LEGACY.search(text)
            and not _FONT_MEDIAL_SEQUENCE.search(text)):
        stacks = re.findall(r"([\u1000-\u1021])\u1039([\u1000-\u1021])", text)
        if "\u1039" not in text or (stacks and all(a == b for a,b in stacks)
                                    and not _ZG_BARE_ASAT.search(text)):
            return "unicode"
    return "zawgyi"
