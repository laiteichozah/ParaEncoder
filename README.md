# ParaEncoder

[English](README.md) | [မြန်မာ](README.my.md)

Para is a small, boring, and transparent toolkit for working with Burmese text. It detects whether text is encoded in Zawgyi or Unicode and converts Zawgyi to Unicode using a rule-based approach. Para never invents a new encoding and keeps its APIs explicit.

## Important language scope

**ParaEncoder is designed specifically for Burmese (Myanmar language) Zawgyi-to-Unicode conversion.** It is not a general converter for Shan, Mon, Karen, Pwo Karen, or other Myanmar-script languages. The project is under active development and aims to improve support for these languages over time. Shared code points can be ambiguous, so uncertain text is preserved and flagged for manual review. Do not force conversion on other languages or on mixed-language text without reviewing the result.

Developed by [Laitei](https://laitei.dev). If ParaEncoder is useful to you, optional support: [Buy Me a Coffee](https://buymeacoffee.com/laitei). All features remain free.

## Goals
- Be Unicode-first and never invent a new encoding.
- Offer stable, explicit APIs without side effects or magic imports.
- Provide deterministic Zawgyi vs Unicode detection.
- Convert Zawgyi to Unicode with maintainable, rule-based logic (Parabaik-style), not machine learning.
- Stay batch-friendly for spreadsheets, CSVs, and plain text.
- Avoid heavy native dependencies.
- Be honest about limitations and edge cases.

## Installation
```bash
pip install paraencoder
```

For Office document support (.docx, .xlsx, .odt, .pptx):
```bash
pip install paraencoder[office]
```

## Interactive mode

Run `para` with no arguments to choose between command-line mode and the guided interactive menu. The guided mode lets users select a file by entering its path or pressing F to browse folders (including Termux Downloads), inspect the encoding and proposed changes, and choose a separate output path. Existing output files require an explicit confirmation (default No). It also provides folder batch conversion, pasted text conversion and local API information.

The existing subcommands remain available, for example `para convert --input input.txt --output output.txt`. Use `para --version` to see the installed release.

## Supported File Formats

### Plain Text (built-in, no extra dependencies)
- **Text files:** `.txt`, `.text`, `.log`, `.md`, `.rst`, `.asc`
- **Web/markup:** `.html`, `.htm`, `.xhtml`, `.xml`, `.json`, `.yaml`, `.yml`, `.csv`, `.tsv`
- **Documentation:** `.tex`, `.latex`, `.adoc`, `.org`, `.wiki`, `.mediawiki`
- **Config:** `.ini`, `.cfg`, `.conf`, `.properties`, `.env`, `.toml`, `.lock`
- **Source code:** `.py`, `.js`, `.ts`, `.java`, `.c`, `.cpp`, `.h`, `.cs`, `.php`, `.rb`, `.go`, `.rs`, `.sh`, `.bat`, `.ps1`, `.sql`
- **Subtitles:** `.srt`, `.vtt`, `.sub`
- **Other:** `.po`, `.pot`, `.texi`, `.man`, `.nfo`, `.readme`, `.eml`, `.mbox`

### Office Documents (requires `paraencoder[office]`)
- **Microsoft Word:** `.docx` (macro-enabled .docm is deliberately rejected for safety)
- **Microsoft Excel:** `.xlsx`, `.xlsm`
- **OpenDocument:** `.odt`
- **Microsoft PowerPoint:** `.pptx`

## Usage
```python
from para.detect import is_zawgyi, detect_encoding
from para.convert import zg_to_unicode
from para.normalize import normalize_unicode

text = "\u1031\u1010\u1004\u103a"  # Zawgyi-encoded string
if is_zawgyi(text):
    cleaned = zg_to_unicode(text)
    cleaned = normalize_unicode(cleaned)
```

### CLI
Detect encoding:
```bash
echo "\u1031\u1010\u1004\u103a" | para detect
```

Convert Zawgyi to Unicode:
```bash
echo "\u1031\u1010\u1004\u103a" | para convert > output.txt
```

Process a file without changing the original (plain text writes to stdout by default):
```bash
para convert --input input.txt --output output.txt
```

Convert Office documents (requires `paraencoder[office]`):
```bash
para convert --input "Document.docx" --output "Document_Unicode.docx"
para convert --input "Spreadsheet.xlsx" --output "Spreadsheet_Unicode.xlsx"
```

#### Windows / PowerShell note
PowerShell's default encoding corrupts Myanmar text in pipes. Before piping Burmese text, set UTF-8 encoding:
```powershell
$OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
echo "ျမန္မာ" | para convert
```
Or use file-based input/output to avoid pipe issues:
```powershell
para convert --input input.txt --output output.txt
```

## Preview and batch conversion

Inspect one file before writing anything:

```sh
para preview --input input.docx
para preview --input input.txt --show-text --report preview.json
```

Reports count Zawgyi, Unicode, and unknown script runs, plus changed text units. Text samples are included only when explicitly requested. Mixed or ambiguous runs remain unchanged. Office previews use disposable output files, not the original document.

Preview an entire folder, including nested folders:

```sh
para batch --input ./documents --recursive --dry-run --report preview.json
```

Convert files into a separate destination, preserving relative paths:

```sh
para batch --input ./documents --output ./converted --recursive --report conversion.json
```

Unsupported files, symlinks, and existing destination files are skipped. Each file is independent; failed files are reported without stopping the batch. Dry-run never creates the output folder. An optional new JSON report is the only user-selected file written by a dry-run. Unchanged files are copied byte-for-byte. Do not use `--force` on multilingual or mixed Unicode input.

## Privacy and local processing

> [!CAUTION]
> ParaEncoder does not collect telemetry or upload your input during local conversion. Third-party websites and hosted APIs using ParaEncoder may receive, retain, or log your input. **For confidential Office documents, install ParaEncoder locally instead of uploading files to a website or server.**

```sh
pip install "paraencoder[office]"
para convert --input confidential.docx --output confidential_unicode.docx
```

The privacy notice is printed to stderr (not converted text/stdout), without a confirmation prompt.

## Verify translation files

```sh
pip install "paraencoder[verify]"
para verify --input locale.po
para verify --input messages.xlf --report verification.json
```

Verify is read-only and reports the format, syntax status, and detected Myanmar-script runs. No Myanmar text yields “No Myanmar text found; nothing to convert.” Recognized Unicode yields “Already Unicode; no conversion needed.” Unknown runs may be legitimate Shan, Mon, Karen, Pwo Karen, other Myanmar-script Unicode, or ambiguous Zawgyi; review manually.

- JSON/ARB: parses string values; flags duplicate keys.
- PO/POT: optional polib parser, translation values only.
- XML, XLIFF/XLF/SDLXLIFF, RESX, TMX, TBX and Qt TS: XML parsing; XLIFF scans translation targets. DTD/entity declarations rejected for safety.
- CSV/TSV: checks table parsing and warns on inconsistent columns.
- YAML/YML: optional safe YAML parser.
- JS/MJS/CJS: Node.js syntax check if installed, without executing scripts. Raw source Myanmar text is scanned.
- Properties, Strings, Fluent FTL, INI and TypeScript: raw text verification only; format-specific syntax validation is explicitly unavailable.
- Verify does not guarantee the translation meaning is correct; it never modifies files.

## Local HTTP API

```sh
pip install "paraencoder[all]"
para serve --port 8000
```

Open http://127.0.0.1:8000/docs for interactive API documentation. Default local-only binding, no authentication, no telemetry, and no request-body logging. Do not expose directly to the public internet without access control, HTTPS and hosting privacy safeguards.

- GET /api/v1/health
- POST /api/v1/detect (JSON text)
- POST /api/v1/convert (JSON text, optional explicit force)
- POST /api/v1/verify (multipart file)
- POST /api/v1/preview (multipart file)
- POST /api/v1/convert-file (multipart file; plain text and supported Office formats only)

Uploads are handled in temporary directories then removed, bounded to 5 MiB with expanded Office archive limits. Structured localization files can be verified or previewed; the API deliberately refuses raw conversion of those formats to avoid damaging program structure.

Example request:

```sh
curl -X POST http://127.0.0.1:8000/api/v1/convert \
  -H 'Content-Type: application/json' \
  -d '{"text":"ေတာင္"}'
```

## API surface
- `para.detect.is_zawgyi(text: str) -> bool`
    - Input: `text` string.
    - Output: `True` only when the detector score prefers Zawgyi; otherwise `False`.
    - Guarantee: Never raises on empty/ASCII-only input; returns `False` for those.

- `para.detect.detect_encoding(text: str) -> Literal["zawgyi", "unicode", "unknown"]`
    - Input: `text` string.
    - Output: One of the three labels. Ties or insufficient evidence → `"unknown"` (no auto-conversion).
    - Guarantee: Deterministic, no network/ML, explicit tie handling.

- `para.convert.zg_to_unicode(text: str, *, normalize: bool = True, force: bool = False) -> str`
    - Input: `text` string.
    - Output: Converted Unicode string for individually detected Zawgyi runs. Unicode and ambiguous runs pass through unchanged; `force=True` explicitly converts the whole input.
    - Guarantee: Ordered, test-backed regex rules; no Unicode→Zawgyi path; `force=False` avoids silent conversion on ambiguous text.

- `para.normalize.normalize_unicode(text: str) -> str`
    - Input: `text` string.
    - Output: Original string; normalization is deliberately a no-op until it can be implemented safely.
    - Guarantee: Idempotent on already-normalized Unicode Burmese.

- `para.io.read_text(path: str, *, encoding: str = "utf-8") -> str`
- `para.io.write_text(path: str, data: str, *, encoding: str = "utf-8") -> None`
- `para.io.convert_file(...) -> str`
    - Batch helpers for files; never guess encodings beyond the provided `encoding` argument.

## Detection approach
Detection is deterministic and rule-based. Para checks Zawgyi-specific ordering (e.g., a preposed E vowel or an asat-like terminal virama), valid Unicode ordering, and extended-script contexts. The detector uses conservative script-run heuristics. Shared extended Myanmar code points alone are not proof of Zawgyi. Mixed or uncertain input reports `"unknown"`; automatic conversion changes only confidently identified Zawgyi runs. No machine learning, no network calls.

## Conversion approach
Conversion uses an ordered list of regex replacements derived from Parabaik-style mappings. The rules are explicit, unit-tested, and live in `para.rules`. The converter does not attempt Unicode-to-Zawgyi; it only supports Zawgyi-to-Unicode because Unicode is the target canonical encoding.

## Legacy Office font handling (v0.2.3)

Word (.docx), Excel (.xlsx/.xlsm) and OpenDocument (.odt) use an explicitly named Zawgyi font as additional evidence when selecting text for conversion. Converted legacy font runs or cells use Noto Sans Myanmar, an open Unicode font; install that font if your viewer does not have it. Font metadata is not infallible, so inspect previews and manually review mixed/ambiguous or ethnic-language material; never use forced conversion on such files.

Word and ODT now edit text nodes and font/style references directly while copying unrelated archive parts unchanged. This avoids rebuilding Word runs that contain pictures, fields, line breaks and formatting. Excel changes legacy cell font names while retaining existing formatting and skipping formulas. Text-file conversion preserves UTF-8 BOM and CRLF line endings. Complex embedded objects and real VBA macros still require separate validation, and line wrapping can change after replacing a legacy font.

**Termux:** install the prebuilt lxml package before Office extras if pip is trying to compile lxml:

```sh
pkg install python-lxml
pip install --upgrade "paraencoder[office]"
```

The base install is `pip install --upgrade paraencoder`. Office extras do not require REST API libraries. `[all]` includes FastAPI and its pydantic-core dependency, which can require a Rust build on Android/Termux; install optional extras only when needed.

[Supported format test matrix and limitations](docs/FORMAT_TESTS.md)

## File safety

Office conversion requires a distinct output path with the same extension (automatically appended when omitted); the input is never silently overwritten. Outputs are written and checked in a temporary sibling file before replacing the destination. Excel formulas and sheet names are preserved. Macro-enabled .xlsm uses openpyxl's keep_vba option; .docm is rejected rather than risking macro loss. Always keep backups of complex Office documents.

## Limitations
- Ambiguous short strings (e.g., ASCII-only) return `"unknown"` and pass through unchanged.
- Extremely malformed Zawgyi or Unicode/Zawgyi mixed within a single contiguous word may require manual review.
- Shan, Karen and other minority-language code points overlap legacy Zawgyi forms; uncertain runs are preserved, not guessed. This is a conservative heuristic, not a guarantee of perfect identification.
- Do not use `--force` on mixed Unicode/legacy text.
- Office runs or cells may split syllables; complex formatting, embedded media, and macros require separate validation.
- The converter focuses on common Zawgyi usage; rare legacy ligatures may need additional rules.

## Non-goals
- Creating or endorsing any new Burmese encoding.
- Unicode-to-Zawgyi conversion.
- ML-based detection or probabilistic auto-conversion.
- Silent mutation of text when detection confidence is low; ties stay `"unknown"`.

## Documentation and support

- [User guide](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/USER_GUIDE.md) · [မြန်မာလမ်းညွှန်](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/USER_GUIDE.my.md)
- [Python API and local REST API](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.md) · [မြန်မာ API လမ်းညွှန်](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.my.md)
- [Report a bug or request a feature](https://github.com/laiteichozah/ParaEncoder/issues)
- [Buy Me a Coffee (optional)](https://buymeacoffee.com/laitei)

<a href="https://buymeacoffee.com/laitei"><img src="https://raw.githubusercontent.com/laiteichozah/ParaEncoder/main/docs/assets/support-qr.png" width="184" alt="QR code to Buy Me a Coffee"></a>

## Contributing
Issues and pull requests are welcome. Keep changes readable and testable.

## Packaging
- Build a wheel/sdist locally: `python -m pip install build` then `python -m build`.
- Publish to PyPI (once ready): `python -m pip install twine` then `twine upload dist/*`.
- The package metadata in `pyproject.toml` is PyPI-ready (MIT license, explicit packages, CLI entrypoint).

## License
MIT

### Output filename and overwrite safety (v0.2.4)

Enter `report_unicode` for a Word input to save `report_unicode.docx`; a bare filename in guided mode is placed beside the source. Explicitly mismatched Office extensions are rejected. Existing single-file outputs require Yes/No confirmation (default No); choose a new name if you decline. For non-interactive CLI scripts use `--overwrite` explicitly, or `overwrite=True` in Python `convert_file`. The source cannot be overwritten even with this option. Batch conversion still skips existing outputs. Privacy notices are boxed on terminals, with red borders and normal message text; redirected output stays plain.

Startup links under the support QR code and in `para --help` use clickable labels on compatible terminals and always display full URLs. Unknown terminals and redirected output receive plain URLs. Set `PARA_HYPERLINKS=0` to disable terminal hyperlinks or `PARA_HYPERLINKS=1` to opt in on a compatible terminal. No links are opened automatically.

### Interactive interface

The startup and guided menus use high-contrast headings and distinct colors for actions, results and warnings. Mode 2 displays a readable report (JSON export remains available); choose **8** for guided help. Mode 1 shows example commands; type `help` or `help convert`, or `--help`. `NO_COLOR=1` disables colors. For plain redirected CLI output and API responses, the existing machine-readable formats are unchanged.

At startup, ParaEncoder shows installed and missing core, Office, verification and API packages. Choose **3** from the usage menu or **9** in guided mode for details/setup. Mode 1 accepts `about`, `deps` and `install office` (or `core`, `verify`, `api`). Installation requires a Yes confirmation and never runs on startup. The check only reads local package metadata/import availability; it does not certify compatibility. Node.js is optional and must be installed separately.

At any interactive prompt type `Q`, `quit` or `exit` and press Enter to request exit. `Quit ParaEncoder? [y/N]` defaults to No; saying No returns to the same prompt. In command mode, `back` returns to the mode selector without quitting.

### PowerPoint, output quality, and local history

`para convert --input slides.pptx --output slides_unicode` converts slide text boxes, tables, grouped shapes and speaker-note runs with explicit legacy-font hints. Unrelated package parts, pictures and chart data are retained. Macro-enabled presentations are rejected; master/theme fonts, SmartArt, fields and embedded/chart text are not guaranteed to be converted. Font replacement can change line wrapping; review the slide visually.

`para quality --input slides_unicode.pptx` checks for confidently detected remaining Zawgyi, uncertain script, and supported syntax. Local REST clients can also POST a multipart file to `/api/v1/quality`. A successful result is not a guarantee of spelling, semantic accuracy or layout. File conversions through the CLI and guided mode automatically report quality after saving; batch reports include per-converted-file quality.

`para history enable` opts into local history. It records timestamps, input/output basenames and quality status only (maximum 200 records); no full path, document content or network transfer. Use `para history show`, `para history disable`, and `para history clear` (clear needs confirmation). Guided menu actions 10 and 11 provide quality and history. Python/REST conversions do not record history.

### Manual review report

`para review --input converted.docx --report review.json` identifies detected Zawgyi-like and uncertain Myanmar-script runs without rewriting files. Excel reports sheet/cell, PowerPoint uses actual presentation slide order (including notes), Word and ODT report document part/paragraph plus text segment, and raw text reports line/column. Word page pagination varies by renderer and is deliberately not guessed. Use `--show-text` only when you want excerpts; by default reports omit text. Guided mode option 12 offers review, and quality reports include locations automatically when detection flags runs. `/api/v1/review` accepts a multipart file and optional `show_text`. Reports list up to 500 findings and count all checked findings. Uncertain text may be valid ethnic-language Unicode; manually review rather than forcing conversion.
