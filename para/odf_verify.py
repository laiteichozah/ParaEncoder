"""Read-only, bounded inspection of native OpenDocument spreadsheets/slides."""
from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile
import xml.etree.ElementTree as ET

VERIFY_ONLY_EXTENSIONS = frozenset({".ods", ".odp"})
MIME_TYPES = {
    ".ods": "application/vnd.oasis.opendocument.spreadsheet",
    ".odp": "application/vnd.oasis.opendocument.presentation",
}
MAX_ENTRIES = 2000
MAX_EXPANDED = 50 * 1024 * 1024
MAX_XML = 20 * 1024 * 1024
MAX_ARCHIVE = 50 * 1024 * 1024
O = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
T = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
B = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
D = "{urn:oasis:names:tc:opendocument:xmlns:drawing:1.0}"
P = "{urn:oasis:names:tc:opendocument:xmlns:presentation:1.0}"
M = "{urn:oasis:names:tc:opendocument:xmlns:manifest:1.0}"

SCOPES = {
    ".ods": "OpenDocument spreadsheet: stored non-formula cell paragraphs and string values",
    ".odp": "OpenDocument presentation: slide paragraphs, headings and speaker notes",
}
LIMITATION = (
    "Verification only; conversion and conversion preview are not supported for this format. "
    "ZIP/mimetype and XML structure checked, not full ODF schema, formulas, metadata, "
    "embedded objects, scripts, styles, fonts or visual layout."
)


class _SafeTree(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        # Parser callback also catches properly encoded UTF-16 XML, unlike a
        # regex on raw bytes. No entity expansion or external fetches.
        raise ValueError("DTD/entity declarations are not permitted in ODF verification.")


def _parse_xml(data):
    return ET.fromstring(data, parser=ET.XMLParser(target=_SafeTree()))


def is_verify_only(path: str | Path) -> bool:
    return Path(path).suffix.lower() in VERIFY_ONLY_EXTENSIONS


def _read_limited(archive, name, limit):
    info = archive.getinfo(name)
    if info.file_size > limit:
        raise ValueError(f"ODF member exceeds verification size limit: {name}")
    with archive.open(info) as part:
        data = part.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"ODF member exceeds verification size limit: {name}")
    return data


def _content(path: Path, ext):
    if path.stat().st_size > MAX_ARCHIVE:
        raise ValueError("ODF archive exceeds verification size limit.")
    with ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > MAX_ENTRIES or sum(i.file_size for i in infos) > MAX_EXPANDED:
            raise ValueError("Expanded ODF archive exceeds verification size limit.")
        names = {i.filename for i in infos}
        if len(names) != len(infos):
            raise ValueError("Duplicate ODF archive member.")
        if any(i.flag_bits & 1 for i in infos):
            raise ValueError("Encrypted ODF archives are unsupported.")
        required = {"mimetype", "content.xml", "META-INF/manifest.xml"}
        if not required.issubset(names):
            raise ValueError("Missing required ODF archive member.")
        if _read_limited(archive, "mimetype", 128) != MIME_TYPES[ext].encode("ascii"):
            raise ValueError("ODF media type does not match the file extension.")
        manifest = _parse_xml(_read_limited(archive, "META-INF/manifest.xml", MAX_XML))
        if manifest.tag != M + "manifest":
            raise ValueError("Invalid ODF manifest root.")
        if any(e.tag == M + "encryption-data" for e in manifest.iter()):
            raise ValueError("Encrypted ODF archives are unsupported.")
        root = _parse_xml(_read_limited(archive, "content.xml", MAX_XML))
    if root.tag != O + "document-content":
        raise ValueError("Invalid ODF document-content root.")
    body = root.find(O + "body")
    wanted = O + ("spreadsheet" if ext == ".ods" else "presentation")
    if body is None or len(body) != 1 or body[0].tag != wanted:
        raise ValueError("ODF document body does not match the file extension.")
    return body[0]


# Do not scan metadata, annotations, embedded docs, scripts or formula
# attributes. Stored repeat cells are inspected once, never expanded.
_SKIP = {O + "annotation", O + "annotation-end", D + "object", D + "object-ole",
         O + "scripts", O + "script", T + "tracked-changes"}


def _walk(root):
    stack = [root]
    while stack:
        el = stack.pop()
        if el.tag in _SKIP:
            continue
        yield el
        stack.extend(reversed(list(el)))


def _paragraphs(root):
    stack = [root]
    while stack:
        el = stack.pop()
        if el.tag in _SKIP or (el.tag == B + "table-cell" and B + "formula" in el.attrib):
            continue
        if el.tag in (T + "p", T + "h"):
            # Join inline text to keep Myanmar words split into spans intact.
            # Preserve whitespace from ODF special text elements as separators.
            pieces = []
            pending = [(el, False)]
            while pending:
                elem, tail = pending.pop()
                if tail:
                    if elem.tail:
                        pieces.append(elem.tail)
                    continue
                if elem.tag in _SKIP:
                    continue
                if elem.tag in (T + "s", T + "tab", T + "line-break"):
                    pieces.append(" ")
                elif elem.text:
                    pieces.append(elem.text)
                for child in reversed(list(elem)):
                    pending.append((child, True))
                    pending.append((child, False))
            value = "".join(pieces)
            if value:
                yield value
            continue
        stack.extend(reversed(list(el)))


def odf_units(path: str | Path):
    """Yield inspected units with XML indices, not inferred sheet coordinates."""
    source = Path(path)
    ext = source.suffix.lower()
    if ext not in VERIFY_ONLY_EXTENSIONS:
        raise ValueError("Expected .ods or .odp.")
    body = _content(source, ext)
    if ext == ".ods":
        for sheet_no, sheet in enumerate(body.findall(B + "table"), 1):
            cell_no = 0
            for cell in _walk(sheet):
                if cell.tag != B + "table-cell":
                    continue
                cell_no += 1
                if B + "formula" in cell.attrib:
                    continue
                values = list(_paragraphs(cell))
                if not values and cell.get(O + "value-type") == "string":
                    values = [cell.get(O + "string-value", "")]
                for paragraph, value in enumerate(values, 1):
                    if value:
                        yield value, False, {
                            "part": "content.xml", "sheet_index": sheet_no,
                            "stored_cell_index": cell_no, "paragraph": paragraph,
                            "location": f"Sheet {sheet_no}, stored XML cell {cell_no}, paragraph {paragraph}",
                        }
    else:
        for slide_no, slide in enumerate(body.findall(D + "page"), 1):
            for paragraph, value in enumerate(_paragraphs(slide), 1):
                yield value, False, {
                    "part": "content.xml", "slide": slide_no, "paragraph": paragraph,
                    "location": f"Slide {slide_no}, text paragraph {paragraph} (including notes)",
                }
