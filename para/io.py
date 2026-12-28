"""Batch-friendly I/O helpers."""

from __future__ import annotations

from pathlib import Path
import os
import tempfile
from typing import Callable, Optional

from para.convert import zg_to_unicode
from para.fonts import resolve_font
from para.handlers import get_handler, is_supported, PlainTextHandler, DocxHandler, XlsxHandler, OdtHandler, PptxHandler


DEFAULT_ENCODING = "utf-8"


def read_text(path: str, *, encoding: str = DEFAULT_ENCODING) -> str:
    """Read text from a file. For plain text files only."""
    with Path(path).open("r",encoding=encoding,newline="") as f:return f.read()


def write_text(path: str, data: str, *, encoding: str = DEFAULT_ENCODING) -> None:
    """Write text to a file. For plain text files only."""
    Path(path).write_text(data, encoding=encoding)


def output_file_path(input_path: str | Path, output_path: str | Path) -> Path:
    """Inherit the input extension when an output filename has none."""
    source, target = Path(input_path), Path(output_path)
    if not target.suffix and source.suffix:
        if target.is_symlink():
            raise ValueError("Output must not be a symlink.")
        if target.is_dir():
            raise ValueError("Choose an output filename, not a directory.")
        target = target.with_name(target.name.rstrip(".") + source.suffix)
    return target


def check_output_path(source: Path, target: Path, *, overwrite: bool = False) -> None:
    if target.resolve() == source.resolve():
        raise ValueError("Choose a separate output path to protect the original file.")
    if target.is_symlink() or target.is_dir():
        raise ValueError("Output must be a regular file, not a directory or symlink.")
    if target.exists() and not target.is_file():
        raise ValueError("Output must be a regular file.")
    if target.exists() and target.samefile(source):
        raise ValueError("Choose a separate output path to protect the original file.")
    if target.exists() and not overwrite:
        raise FileExistsError(f"Output already exists: {target}. Choose another name or explicitly allow overwrite.")


def convert_file(
    *,
    input_path: str,
    output_path: Optional[str] = None,
    assume_zawgyi: bool = False,
    normalize: bool = True,
    encoding: str = DEFAULT_ENCODING,
    overwrite: bool = False,
    progress: Optional[Callable[[str], None]] = None,
    myanmar_font: Optional[str] = None,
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
    like .docx and .xlsx, output_path is required. Missing extensions are
    inherited from the input. Existing outputs require overwrite=True.
    Optional progress receives truthful stage labels, not estimated percentages.
    """
    def phase(label: str) -> None:
        if progress is not None: progress(label)

    phase("Checking input and output")
    input_p = Path(input_path)
    handler = get_handler(input_p)
    if not isinstance(handler, PlainTextHandler) and not output_path:
        raise ValueError("Office documents require --output; the input is never overwritten automatically.")
    target = output_file_path(input_p, output_path) if output_path else None
    if target is not None:
        check_output_path(input_p, target, overwrite=overwrite)
        if not isinstance(handler, PlainTextHandler) and target.suffix.lower()!=input_p.suffix.lower():
            raise ValueError("Office output must keep the original extension to preserve format.")

    # Create converter function
    def converter(text: str) -> str:
        return zg_to_unicode(text, normalize=normalize, force=assume_zawgyi)

    # For plain text, we can return the string
    if isinstance(handler, PlainTextHandler):
        phase("Reading text")
        data = handler.read(input_p, encoding=encoding)
        phase("Converting text")
        converted = converter(data)
        if target is not None:
            phase("Writing converted output")
            fd,tmp=tempfile.mkstemp(dir=target.parent,suffix=target.suffix)
            os.close(fd)
            try:
                with Path(tmp).open("w",encoding=encoding,newline="") as f:f.write(converted)
                check_output_path(input_p, target, overwrite=overwrite)
                os.replace(tmp,target)
            finally:
                Path(tmp).unlink(missing_ok=True)
        return converted
    else:
        # Convert to a temporary sibling, validate it, then atomically replace
        # the destination. On failure neither source nor old destination changes.
        phase("Reading and converting document")
        fd,tmp=tempfile.mkstemp(dir=target.parent,suffix=target.suffix)
        os.close(fd)
        try:
            if isinstance(handler, (DocxHandler, XlsxHandler, OdtHandler, PptxHandler)):
                handler.convert(input_p, Path(tmp), converter,
                    legacy_converter=lambda value: zg_to_unicode(value, normalize=normalize,
                        force=assume_zawgyi, legacy_font=True),
                    font_plan=resolve_font(myanmar_font))
            else:
                handler.convert(input_p,Path(tmp),converter)
            phase("Validating converted document")
            text=handler.read(Path(tmp))
            phase("Saving converted output")
            check_output_path(input_p, target, overwrite=overwrite)
            os.replace(tmp,target)
            return text
        finally:
            Path(tmp).unlink(missing_ok=True)
