"""Rule-based Zawgyi to Unicode conversion."""

from __future__ import annotations

import re
from typing import Iterable

from para.detect import MYANMAR_RUN, detect_run, detect_legacy_font_run
from para.normalize import normalize_unicode
from para.rules import ZAWGYI_TO_UNICODE_RULES


def _compile_rules(rules: Iterable[tuple[str, str]]) -> list[tuple[re.Pattern[str], str]]:
    compiled: list[tuple[re.Pattern[str], str]] = []
    for pattern, replacement in rules:
        compiled.append((re.compile(pattern), replacement))
    return compiled


_COMPILED_RULES = _compile_rules(ZAWGYI_TO_UNICODE_RULES)


def zg_to_unicode(text: str, *, normalize: bool = True, force: bool = False, legacy_font: bool = False) -> str:
    """
    Convert Zawgyi text to Unicode using ordered regex rules.

    Args:
        text: Input text that may be Zawgyi.
        normalize: Whether to apply Unicode normalization and basic reordering.
        force: When False, conversion only runs if the detector believes the text is Zawgyi.
    """
    if not text:
        return ""

    def convert_run(value: str) -> str:
        for pattern, repl in _COMPILED_RULES:
            value = pattern.sub(repl, value)
        return normalize_unicode(value) if normalize else value

    if force:
        # Explicit legacy workflow; caller accepts possible mixed-script damage.
        return convert_run(text)

    # Preserve spaces, punctuation and all runs that are Unicode or ambiguous.
    return MYANMAR_RUN.sub(
        lambda match: convert_run(match.group())
        if (detect_legacy_font_run if legacy_font else detect_run)(match.group()) == "zawgyi" else match.group(),
        text,
    )
