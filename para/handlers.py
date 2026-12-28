"""File format handlers for different document types."""

from __future__ import annotations

import json
import re
import shutil
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Callable, Optional

# Optional imports - will be None if not installed
try:
    import openpyxl
except ImportError:
    openpyxl = None

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None

try:
    from odf import text as odf_text
    from odf.opendocument import load as odf_load
except ImportError:
    odf_text = None
    odf_load = None


# File extensions grouped by handler type
PLAIN_TEXT_EXTENSIONS = {
    # Plain text
    ".txt", ".text", ".log", ".md", ".rst", ".asc",
    # Web/markup
    ".html", ".htm", ".xhtml", ".xml", ".csv", ".tsv",
    ".json", ".yaml", ".yml",
    # Documentation
    ".tex", ".latex", ".adoc", ".org", ".wiki", ".mediawiki",
    # Config files
    ".ini", ".cfg", ".conf", ".properties", ".env", ".toml", ".lock",
    # Source code
    ".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".cs",
    ".php", ".rb", ".go", ".rs", ".sh", ".bat", ".ps1", ".sql",
    # Notes/misc
    ".note", ".eml", ".mbox",
    # Subtitles
    ".srt", ".vtt", ".sub",
    # Translation
    ".po", ".pot", ".arb", ".xlf", ".xliff", ".sdlxliff", ".resx", ".tmx", ".tbx", ".mjs", ".cjs", ".strings", ".ftl",
    # Other
    ".texi", ".man", ".nfo", ".readme",
}

DOCX_EXTENSIONS = {".docx"}
XLSX_EXTENSIONS = {".xlsx", ".xlsm"}
ODT_EXTENSIONS = {".odt"}
PPTX_EXTENSIONS = {".pptx"}
RTF_EXTENSIONS = {".rtf"}


class FileHandler(ABC):
    """Base class for file format handlers."""

    @abstractmethod
    def read(self, path: Path) -> str:
        """Read file and return text content."""
        pass

    @abstractmethod
    def convert(
        self,
        input_path: Path,
        output_path: Path,
        converter: Callable[[str], str],
    ) -> None:
        """Convert file in-place or to new file, preserving format."""
        pass

    @staticmethod
    def can_handle(path: Path) -> bool:
        """Check if this handler can process the given file."""
        return False


class PlainTextHandler(FileHandler):
    """Handler for plain text files."""

    def read(self, path: Path, encoding: str = "utf-8") -> str:
        with path.open("r",encoding=encoding,newline="") as f:return f.read()

    def convert(
        self,
        input_path: Path,
        output_path: Path,
        converter: Callable[[str], str],
        encoding: str = "utf-8",
    ) -> None:
        text = self.read(input_path, encoding=encoding)
        converted = converter(text)
        with output_path.open("w",encoding=encoding,newline="") as f:f.write(converted)

    @staticmethod
    def can_handle(path: Path) -> bool:
        return path.suffix.lower() in PLAIN_TEXT_EXTENSIONS or path.suffix == ""


class DocxHandler(FileHandler):
    """Handler for Microsoft Word .docx files."""

    def __init__(self):
        if DocxDocument is None:
            raise ImportError(
                "python-docx is required for .docx support. "
                "Install with: pip install paraencoder[office]"
            )

    def read(self, path: Path) -> str:
        from para.word import read_word_text
        return read_word_text(path)

    def convert(self, input_path: Path, output_path: Path,
                converter: Callable[[str], str], *,
                legacy_converter: Optional[Callable[[str], str]] = None, font_plan=None) -> None:
        from para.word import convert_word
        convert_word(input_path, output_path, converter, legacy_converter,font_plan)

    @staticmethod
    def can_handle(path: Path) -> bool:
        return path.suffix.lower() in DOCX_EXTENSIONS


class XlsxHandler(FileHandler):
    """Handler for Microsoft Excel .xlsx files."""

    def __init__(self):
        if openpyxl is None:
            raise ImportError(
                "openpyxl is required for .xlsx support. "
                "Install with: pip install paraencoder[office]"
            )

    def read(self, path: Path) -> str:
        from openpyxl.cell.rich_text import CellRichText
        wb = openpyxl.load_workbook(str(path), data_only=True, keep_vba=path.suffix.lower()==".xlsm",rich_text=True)
        lines = []
        try:
            for sheet in wb.worksheets:
                for row in sheet.iter_rows():
                    for cell in row:
                        if cell.value and isinstance(cell.value, (str,CellRichText)):
                            lines.append(str(cell.value))
        finally:wb.close()
        return "\n".join(lines)

    def convert(
        self,
        input_path: Path,
        output_path: Path,
        converter: Callable[[str], str],
        *, legacy_converter: Optional[Callable[[str], str]] = None,
        font_plan=None,
    ) -> None:
        from openpyxl.cell.rich_text import CellRichText
        from para.fonts import resolve_font
        from para.excel_fonts import convert_cell
        plan=font_plan or resolve_font()
        # Load workbook preserving native rich text, images, charts and formulas.
        wb = openpyxl.load_workbook(str(input_path), keep_vba=input_path.suffix.lower()==".xlsm",rich_text=True)

        has_formula=False;changed=False
        def update_text(owner,attr):
            nonlocal changed
            old=getattr(owner,attr);new=converter(old)
            if new!=old:setattr(owner,attr,new);changed=True
        for sheet in wb.worksheets:
            # Convert regular cell values
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.data_type == "f":
                        has_formula=True
                    elif cell.value and isinstance(cell.value, (str,CellRichText)):
                        changed |= convert_cell(cell,converter,legacy_converter,plan)

            # Convert comments
            for row in sheet.iter_rows():
                for cell in row:
                    if cell.comment and cell.comment.text:
                        update_text(cell.comment,"text")

            # Convert header/footer
            if sheet.oddHeader and sheet.oddHeader.center:
                if sheet.oddHeader.center.text:
                    update_text(sheet.oddHeader.center,"text")
            if sheet.oddHeader and sheet.oddHeader.left:
                if sheet.oddHeader.left.text:
                    update_text(sheet.oddHeader.left,"text")
            if sheet.oddHeader and sheet.oddHeader.right:
                if sheet.oddHeader.right.text:
                    update_text(sheet.oddHeader.right,"text")
            if sheet.oddFooter and sheet.oddFooter.center:
                if sheet.oddFooter.center.text:
                    update_text(sheet.oddFooter.center,"text")

        if not changed:
            # No content/font change: retain the original bytes and valid caches.
            wb.close();shutil.copyfile(input_path,output_path);return
        # openpyxl preserves formula expressions, not their cached results.
        # Request a complete recalculation in a spreadsheet application rather
        # than transplanting potentially stale formula caches into new content.
        if has_formula:
            from openpyxl.workbook.properties import CalcProperties
            if wb.calculation is None:wb.calculation=CalcProperties()
            wb.calculation.calcMode="auto"
            wb.calculation.fullCalcOnLoad=True
            wb.calculation.forceFullCalc=True
            wb.calculation.calcOnSave=True
        # Preserve sheet names and formulas: renaming sheets could break references.
        try:wb.save(str(output_path))
        finally:wb.close()

    @staticmethod
    def can_handle(path: Path) -> bool:
        return path.suffix.lower() in XLSX_EXTENSIONS


class OdtHandler(FileHandler):
    """Handler for OpenDocument .odt files."""

    def __init__(self):
        if odf_load is None:
            raise ImportError(
                "odfpy is required for .odt support. "
                "Install with: pip install paraencoder[office]"
            )

    def _get_text_elements(self, element):
        """Recursively get all text elements."""
        from odf.element import Text

        elements = []
        for child in element.childNodes:
            if isinstance(child, Text):
                elements.append(child)
            elif hasattr(child, "childNodes"):
                elements.extend(self._get_text_elements(child))
        return elements

    def read(self, path: Path) -> str:
        doc = odf_load(str(path))
        return "\n".join(node.data for node in self._get_text_elements(doc.body))

    def convert(self, input_path: Path, output_path: Path,
                converter: Callable[[str], str], *,
                legacy_converter: Optional[Callable[[str], str]] = None,font_plan=None) -> None:
        from para.opendocument import convert_odt
        convert_odt(input_path, output_path, converter, legacy_converter,font_plan)

    @staticmethod
    def can_handle(path: Path) -> bool:
        return path.suffix.lower() in ODT_EXTENSIONS


class PptxHandler(FileHandler):
    """PowerPoint slide text, tables, grouped shapes and notes."""
    def __init__(self):
        try:import lxml
        except ImportError:raise ImportError("PowerPoint support requires paraencoder[office].")

    def read(self, path: Path) -> str:
        from para.powerpoint import read_pptx_text
        return read_pptx_text(path)

    def convert(self,input_path,output_path,converter,*,legacy_converter=None,font_plan=None):
        from para.powerpoint import convert_pptx
        convert_pptx(input_path,output_path,converter,legacy_converter,font_plan)

    @staticmethod
    def can_handle(path:Path)->bool:
        return path.suffix.lower() in PPTX_EXTENSIONS


def get_handler(path: Path) -> FileHandler:
    """Get the appropriate handler for a file path."""
    path = Path(path)
    suffix = path.suffix.lower()

    from para.odf_verify import is_verify_only
    if is_verify_only(path):
        raise ValueError("OpenDocument .ods/.odp support is verification-only; use para verify, not convert.")
    if suffix==".docm":
        raise ValueError("Macro-enabled Word files are not supported safely; use a .docx copy.")
    if suffix in {".pptm",".ppsm",".potm"}:
        raise ValueError("Macro-enabled presentations are not supported safely; use a .pptx copy.")
    if suffix in DOCX_EXTENSIONS:
        return DocxHandler()
    elif suffix in XLSX_EXTENSIONS:
        return XlsxHandler()
    elif suffix in ODT_EXTENSIONS:
        return OdtHandler()
    elif suffix in PPTX_EXTENSIONS:
        return PptxHandler()
    elif suffix in PLAIN_TEXT_EXTENSIONS or suffix == "":
        return PlainTextHandler()
    else:
        # Try plain text as fallback
        return PlainTextHandler()


def get_supported_extensions() -> set[str]:
    """Get all supported file extensions."""
    extensions = set(PLAIN_TEXT_EXTENSIONS)
    extensions.update(DOCX_EXTENSIONS)
    extensions.update(XLSX_EXTENSIONS)
    extensions.update(ODT_EXTENSIONS)
    extensions.update(PPTX_EXTENSIONS)
    return extensions


def is_supported(path: Path) -> bool:
    """Check if a file type is supported."""
    path = Path(path)
    suffix = path.suffix.lower()
    return suffix in get_supported_extensions() or suffix == ""


def is_verifiable(path: Path) -> bool:
    """Formats supported by read-only verification, including native ODF."""
    from para.odf_verify import is_verify_only
    return is_supported(path) or is_verify_only(path)
