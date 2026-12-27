"""Batch-friendly I/O helpers."""

from __future__ import annotations

from pathlib import Path
import os
import tempfile
from typing import Optional

from para.convert import zg_to_unicode
from para.handlers import get_handler, is_supported, PlainTextHandler


DEFAULT_ENCODING = "utf-8"


def read_text(path: str, *, encoding: str = DEFAULT_ENCODING) -> str:
    """Read text from a file. For plain text files only."""
    return Path(path).read_text(encoding=encoding)


def write_text(path: str, data: str, *, encoding: str = DEFAULT_ENCODING) -> None:
    """Write text to a file. For plain text files only."""
    Path(path).write_text(data, encoding=encoding)


def convert_file(
    *,
    input_path: str,
    output_path: Optional[str] = None,
    assume_zawgyi: bool = False,
    normalize: bool = True,
    encoding: str = DEFAULT_ENCODING,
) -> str:
    """
    Convert a file from Zawgyi to Unicode and write the result.

    Supports multiple file formats:
    - Plain text files (.txt, .md, .csv, .json, .xml, .html, etc.)
    - Microsoft Word (.docx) - requires: pip install paraencoder[office]
    - Microsoft Excel (.xlsx) - requires: pip install paraencoder[office]
    - OpenDocument (.odt) - requires: pip install paraencoder[office]

    Returns the converted text. When ``output_path`` is None for plain text
    files, the caller can capture the returned string. For binary formats
    like .docx and .xlsx, output_path is required.
    """
    input_p = Path(input_path)
    handler = get_handler(input_p)
    if not isinstance(handler, PlainTextHandler) and not output_path:
        raise ValueError("Office documents require --output; the input is never overwritten automatically.")
    if output_path and Path(output_path).resolve()==input_p.resolve():
        raise ValueError("Choose a separate output path to protect the original file.")
    if not isinstance(handler, PlainTextHandler) and Path(output_path).suffix.lower()!=input_p.suffix.lower():
        raise ValueError("Office output must keep the original extension to preserve format.")

    # Create converter function
    def converter(text: str) -> str:
        return zg_to_unicode(text, normalize=normalize, force=assume_zawgyi)

    # For plain text, we can return the string
    if isinstance(handler, PlainTextHandler):
        data = handler.read(input_p, encoding=encoding)
        converted = converter(data)
        if output_path:
            target=Path(output_path)
            fd,tmp=tempfile.mkstemp(dir=target.parent,suffix=target.suffix)
            os.close(fd)
            try:
                Path(tmp).write_text(converted,encoding=encoding)
                os.replace(tmp,target)
            finally:
                Path(tmp).unlink(missing_ok=True)
        return converted
    else:
        # Convert to a temporary sibling, validate it, then atomically replace
        # the destination. On failure neither source nor old destination changes.
        target=Path(output_path)
        fd,tmp=tempfile.mkstemp(dir=target.parent,suffix=target.suffix)
        os.close(fd)
        try:
            handler.convert(input_p,Path(tmp),converter)
            text=handler.read(Path(tmp))
            os.replace(tmp,target)
            return text
        finally:
            Path(tmp).unlink(missing_ok=True)
