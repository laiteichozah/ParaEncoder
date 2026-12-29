# ParaEncoder

**Privacy-first Burmese Zawgyi → Unicode converter.** Convert text and documents on your own device, without uploading the contents to a server.

[![PyPI](https://img.shields.io/pypi/v/paraencoder)](https://pypi.org/project/paraencoder/) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) · [မြန်မာလို ဖတ်ရန်](https://github.com/laiteichozah/ParaEncoder/blob/main/README.my.md) · [Latest release](https://github.com/laiteichozah/ParaEncoder/releases/latest)

Developed by [Laitei](https://laitei.dev). Free and open source.

## Why ParaEncoder?

AI tools and online converters can also convert Zawgyi text. If you handle confidential documents or simply prefer to keep your files on your computer, **ParaEncoder's local conversion is recommended**. Unlike uploading a document to a hosted service, ParaEncoder performs the conversion locally, with no conversion telemetry or network requests. No account or AI service is needed for normal local conversion.

| Advantage | What you can do |
| --- | --- |
| 🔒 Data safety | Process locally, keep the original input, confirm before replacing existing output. |
| 📁 Batch conversion | Process a whole folder of files, including subfolders, with preview and JSON reporting. |
| 📄 Broad file support | 72 supported extensions, including Word, Excel, PowerPoint and ODT, plus text and localization files. |
| 🧭 Easy to use | Use the bilingual desktop GUI or guided terminal menu; direct CLI is available for scripts. |
| 🔎 Confidence and review | Preview changes; check output quality and locate possible Zawgyi or ambiguous text. |
| ⚙️ Flexible | Python API, optional local REST API, optional packages and local opt-in history. |

> [!CAUTION]
> Local conversion does not collect telemetry or upload your documents. Third-party websites or hosted APIs using ParaEncoder may collect or log input. For confidential Office files, install ParaEncoder locally and convert on your own computer. Keep a backup of important documents; no converter can guarantee every document retains identical layout.

> [!IMPORTANT]
> The converter targets **Burmese Zawgyi → Unicode**, not all Myanmar-script languages. Shan, Mon, Karen, Pwo Karen and other ethnic-language scripts are not fully supported. Ambiguous text is preserved and marked for manual review. Never force conversion on mixed-language input without checking it.

## Quick start

Python 3.9+ is required. Install or upgrade the base CLI:

```sh
pip install --upgrade paraencoder
para
```

Install only what you need:

| Feature | Command |
| --- | --- |
| Office documents | `pip install --upgrade "paraencoder[office]"` |
| Additional localization verification | `pip install "paraencoder[verify]"` |
| Local REST API | `pip install "paraencoder[api]"` |
| All non-GUI optional features | `pip install "paraencoder[all]"` |
| Windows/Linux desktop GUI (Office and verify included) | `pip install --upgrade "paraencoder[gui]"` |
| Desktop GUI plus all optional tools | `pip install --upgrade "paraencoder[all,gui]"` |

**Android / Termux:** if pip is compiling lxml, first try `pkg install python-lxml`, then install the Office extra. The API extra can require a Rust build on Android; you do not need it for ordinary document conversion. The `all` extra intentionally excludes the Qt desktop GUI; use the base or Office extra in Termux.

## Guided interactive mode — no commands to memorize

Open `para`, choose **2** (recommended), and press Enter. The startup screen displays resource links, a privacy notice, language scope and the installed/missing optional dependencies. Choose **3** on the startup menu to manage dependencies; only install a chosen group after confirmation.

<img src="https://raw.githubusercontent.com/laiteichozah/ParaEncoder/main/docs/assets/guided-v0.2.4.png" width="720" alt="ParaEncoder v0.2.4 guided interactive menu, rendered from actual terminal output">

### Convert a document in five steps

1. Select **1 — Convert a file**.
2. Enter the input path or press **F** to browse files (including Termux Downloads).
3. Preview the conversion. Optionally show short samples or save a JSON report.
4. Confirm conversion and choose a new output filename; the input extension is automatically added if omitted. Existing outputs require Yes/No confirmation, default No.
5. Review the quality result and any flagged locations. The original input remains untouched.

### Menu reference

| Number | Action |
| --- | --- |
| 1 | Convert a file (preview first) |
| 2 | Detect and verify a file without rewriting it |
| 3 | Preview / dry-run a file |
| 4 | Batch convert a folder, with optional recursive preview |
| 5 | Convert pasted text |
| 6 | Local REST API information |
| 7 | About, privacy, credits and support |
| 8 | Guided help |
| 9 | Dependency status / setup |
| 10 | Unicode quality check |
| 11 | Local conversion history (opt-in) |
| 12 | Manual review report with exact locations |
| 13 | Unicode Myanmar font settings |
| 0 | Back to the previous menu |
| Q | Quit after Yes/No confirmation (default No) |

The startup screen has a compact optional donation QR, clickable resource links where supported, and color-coded dependency status. [View the actual startup preview](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/assets/startup-v0.2.4.png). Use `NO_COLOR=1` for plain output or `PARA_HYPERLINKS=0` to disable terminal hyperlinks.

## Command-line mode and automation

Choose **1** from `para` for command-line mode, or run commands directly from your shell. Type `help` or `help convert` in interactive command mode; use `para --help` from your shell. `about`, `deps`, `install office`, and `back` are available in interactive command mode.

```sh
para --version
para detect --input document.docx
para preview --input document.docx
para convert --input document.docx --output document_unicode
para convert --input spreadsheet.xlsx --output spreadsheet_unicode
para convert --input slides.pptx --output slides_unicode
para verify --input locale.po
para quality --input document_unicode.docx
para review --input document_unicode.docx --report review.json
```

For scripts that deliberately replace an output, add `--overwrite`. It never permits overwriting the original input. Text conversion can read stdin and write stdout. On Windows PowerShell, use UTF-8 input/output or file paths to avoid pipeline encoding problems.

### Batch conversion

Preview all supported files in a folder, without writing converted documents:

```sh
para batch --input ./documents --recursive --dry-run --report preview.json
```

Convert into a separate folder, preserving relative paths:

```sh
para batch --input ./documents --output ./converted --recursive --report conversion.json
```

Unsupported files, symlinks and existing destinations are skipped; unchanged files are copied byte-for-byte. Each file gets its own result and converted files receive a quality check. A failed file does not stop the entire batch.

## Supported formats — 72 extensions

| Category | Supported extensions |
| --- | --- |
| Office | `.docx`, `.xlsx`, `.xlsm`, `.odt`, `.pptx` |
| Text | `.txt`, `.text`, `.log`, `.md`, `.rst`, `.asc`, `.note`, `.nfo`, `.readme` |
| Web and data | `.html`, `.htm`, `.xhtml`, `.xml`, `.json`, `.yaml`, `.yml`, `.csv`, `.tsv` |
| Localization | `.po`, `.pot`, `.arb`, `.xlf`, `.xliff`, `.sdlxliff`, `.resx`, `.tmx`, `.tbx`, `.strings`, `.ftl` |
| Documentation | `.tex`, `.latex`, `.adoc`, `.org`, `.wiki`, `.mediawiki`, `.texi`, `.man` |
| Configuration | `.ini`, `.cfg`, `.conf`, `.properties`, `.env`, `.toml`, `.lock` |
| Source code | `.py`, `.js`, `.mjs`, `.cjs`, `.ts`, `.java`, `.c`, `.cpp`, `.h`, `.cs`, `.php`, `.rb`, `.go`, `.rs`, `.sh`, `.bat`, `.ps1`, `.sql` |
| Subtitles (text) | `.srt`, `.vtt`, `.sub` |
| Other | `.eml`, `.mbox` |

Word, Excel, PowerPoint and ODT use font-aware conversion (prefers installed Pyidaungsu, with installed Unicode Myanmar font fallback). Document structure and unrelated archive parts are preserved where supported; PowerPoint slide runs, text boxes, tables and notes are supported, not every master/theme font or embedded object. Macro-enabled Word and PowerPoint are rejected; real XLSM VBA has not been comprehensively validated. Google Docs/Sheets/Slides: export a copy as DOCX/XLSX/PPTX or supported ODT, then convert locally. Google-native shortcut files are not offline document files.

Text and source-code conversion is raw encoding conversion, not semantic or grammar-aware editing. Preview before converting code, localization keys or structured data. `verify` checks supported formats using parsers when available; it never certifies translation meaning. Binary subtitle files and PDFs are not supported. [Full test matrix and limitations](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/FORMAT_TESTS.md).

## Quality, manual review and optional history

File conversion reports whether detectable Zawgyi/uncertain Myanmar-script runs remain. `para review` reports locations: Excel sheet/cell, actual PowerPoint slide and notes, Word/ODT paragraph and text run, or text line/column. Word page numbers depend on rendering and are not guessed. Text excerpts are off by default (`--show-text` is an explicit opt-in). These are heuristic findings, not guarantees of spelling, completeness or layout.

History is **off by default**. To opt in, run `para history enable`; use `para history show`, `para history disable` and `para history clear`. Only up to 200 local metadata entries (basenames, timestamps and quality status) are kept, not full paths or document text. Python/REST conversion does not record this history.

## Python and local REST API

```python
from para import detect_encoding, zg_to_unicode
from para.io import convert_file
from para.quality import quality_check

print(detect_encoding("ေတာင္"))
print(zg_to_unicode("ေတာင္"))
convert_file(input_path="document.docx", output_path="document_unicode")
print(quality_check("document_unicode.docx"))
```

```sh
pip install "paraencoder[api]"
para serve --port 8000
```

Open `http://127.0.0.1:8000/docs` in a browser for the interactive Swagger UI. The local API supports health, detect, convert, verify, preview, convert-file, quality and review. It is bound to localhost by default, with 5 MiB uploads and Office archive limits. It has no authentication; do not expose it directly to the public internet. Add HTTPS, authentication, abuse protection and privacy controls before hosting. [Python and REST API guide](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.md).

## Documentation, development and support

- [English user guide](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/USER_GUIDE.md) · [မြန်မာအသုံးပြုနည်း](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/USER_GUIDE.my.md)
- [English API guide](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.md) · [မြန်မာ API လမ်းညွှန်](https://github.com/laiteichozah/ParaEncoder/blob/main/docs/API.my.md)
- [Changelog](https://github.com/laiteichozah/ParaEncoder/blob/main/CHANGELOG.md) · [Issues and feature requests](https://github.com/laiteichozah/ParaEncoder/issues)
- v0.2.4: **233 automated tests passed**; representative coverage of 72 extensions and mixed batch tests. Build with `python -m build`; the GitHub Actions workflow publishes via PyPI Trusted Publishing.

All features are free. If ParaEncoder helps you, [Buy Me a Coffee](https://buymeacoffee.com/laitei) is optional support.

<a href="https://buymeacoffee.com/laitei"><img src="https://raw.githubusercontent.com/laiteichozah/ParaEncoder/main/docs/assets/support-qr.png" width="150" alt="QR code to Buy Me a Coffee"></a>

**License:** [MIT](https://github.com/laiteichozah/ParaEncoder/blob/main/LICENSE) · Developed by [Laitei](https://laitei.dev).

## v0.3.0 additions

- Script-aware font handling for converted Word, Excel, PowerPoint and ODT text. Prefer installed Pyidaungsu or another suitable installed Myanmar Unicode font; preserve existing compatible Latin, Chinese, Thai and Devanagari fonts.
- Inspect or save a local preference with `para fonts list`, `para fonts show`, `para fonts set "Pyidaungsu"` and `para fonts reset`; use guided menu option 13 or `--myanmar-font` on convert, preview and batch.
- Correct a Myanmar combining-mark ordering issue without guessing ambiguous original text.
- Preserve Excel formulas and rich text, request recalculation when writing changed workbooks; unchanged workbooks are copied as-is. Cached values in changed workbooks may be unavailable until recalculation.
- Font availability varies across devices; fonts are not downloaded or embedded. Review converted documents visually. See the [font settings guide](docs/USER_GUIDE.md#unicode-myanmar-font-settings-office-documents).

## v0.2.5 additions

Long file operations now show actual phases and an activity indicator on terminal stderr. Batch progress reports processed-file count and real completion percentage (including skipped/failed files); it does not estimate intra-file conversion progress. Machine-readable stdout and redirected stderr remain free of progress animation.

LibreOffice Calc `.ods` and Impress `.odp` now support read-only `verify`, `quality`, and `review` via CLI, guided mode, and REST API. Native ODF ZIP/XML verification is bounded and does not rewrite files or execute formulas/scripts. ODS locates stored non-formula cell paragraphs/string values by sheet and stored XML cell index; ODP identifies slide paragraphs and notes. ODS/ODP conversion, preview conversion and batch conversion are **not** supported yet. Existing 72 conversion extensions remain supported.

## Desktop GUI (v0.4.0)

ParaEncoder now offers three interfaces: direct commands (`para convert`), the existing guided CLI (`para`), and a local desktop UI (`para --gui`, `para gui`, `para-gui`, or G in the startup menu).

On Windows/Linux, install the desktop extra from PyPI with `python -m pip install --upgrade "paraencoder[gui]"` and run `para-gui`. To include the optional REST API as well, install `"paraencoder[all,gui]"`. The GUI extra already includes Office and localization verification dependencies; `[all]` is deliberately non-GUI. The base install stays Qt-free. Termux users should continue using the existing command and guided modes.

The GUI supports text conversion, file preview/verify/review/quality, file and folder conversion, and truthful progress. Local files are not uploaded, and conversion uses the existing safe handlers. The GUI cannot replace the input; it asks before replacing an existing separate output.


### Force Zawgyi and language selection

In the desktop GUI, **Force Zawgyi** is checked by default for text and file conversion; in Guided mode it is the default selection for a file, dry-run preview or pasted text. Use it only if you know the entire input is Zawgyi Burmese. It bypasses automatic detection and may corrupt valid Unicode, mixed or ethnic-language text. Uncheck Force in the GUI or choose **Auto** in Guided mode when uncertain. Preview the file using the same choice before converting. Batch, direct CLI and REST API continue to use automatic detection unless force is explicitly requested.

The desktop interface can switch between English and မြန်မာ without changing input or output content. See Help, About and Settings for official links, privacy details and local preferences.


### Bundled desktop fonts

The desktop GUI uses Myanmar Para Mono 0.01 Regular locally for both English and မြန်မာ. Qt registers the packaged TTF only inside this application with a graceful fallback; no system font is installed. Myanmar Para Mono 0.01 Regular/Bold, Pyidaungsu 2.5.3 Regular and Noto Sans Myanmar 2.107 Regular TTFs are bundled unmodified with their OFL 1.1 notices under `para/assets/fonts`.

Office output font settings are separate. Automatic uses the existing device font inventory, preferring an installed Pyidaungsu where verified. A user may explicitly select a packaged font with an availability warning: DOCX, XLSX, PPTX and ODT reference font family names and do not embed these fonts. Install the selected font separately on computers where the result will be opened. Microsoft Myanmar Text is available only when system-installed and is not redistributed. See the Font Settings panel and local licenses.

Help includes a **Full Help** button opening the official website in the selected language only when clicked. On Windows, the desktop process sets an application identity and uses its own packaged icon. An existing pinned launcher may need to be unpinned and re-pinned after installation; the pip-generated executable itself may retain the Python file icon.


### Manual font installation

Desktop **Settings → Font downloads and manual installation** lists official source links individually for Myanmar Para Mono, Noto Sans Myanmar and Pyidaungsu. **Open bundled TTF** opens the locally packaged original font in the OS's default font viewer (offline); only you decide whether to install it. On Windows, choose Install in the font viewer if desired, then refresh the installed font status and restart Office apps if necessary. ParaEncoder's app-local font registration is distinct from OS installation, and no fonts are automatically installed. Microsoft Myanmar Text is system-only.


### First desktop launch

Read the Terms of Use and Privacy Policy in English or မြန်မာ, then explicitly acknowledge and accept both notices to open the desktop workspace. Decline or close to exit. The accepted policy version is saved in local desktop preferences only; a changed policy prompts again. Review both documents anytime in Help/About. No account, upload, or network request is required for this notice. The MIT license rights remain unchanged; direct CLI, Guided mode and REST API are not gated.

### Live pasted-text conversion

The Text tab offers **Auto convert** (off by default). Enable it to update the result after a short pause while typing or pasting. It uses the current selected mode only for likely Zawgyi detected by the heuristic. Detection is not a guarantee. Likely Unicode, mixed, uncertain and non-Myanmar text is not forced automatically; an inline notice explains. Green marks likely Unicode deliberately left unchanged, amber indicates caution and red indicates an actual conversion error. In live Auto convert mode, Convert is disabled for likely Unicode or non-Myanmar text until the input changes or Auto convert is disabled. Manual Force asks for confirmation for likely Unicode or uncertain/mixed input. Input is never modified and the app never reads the clipboard unless you paste. For large text or any file/folder, use existing manual workflows. Close the running ParaEncoder GUI before installing an updated wheel on Windows.


The desktop Settings panel also offers an independent **Interface font** choice. Myanmar Para Mono is the default; select bundled Pyidaungsu, bundled Noto Sans Myanmar, or Myanmar Text if already installed system-wide. The interface updates locally and remembers your choice on restart and through language switching. Changing interface fonts does not change the selected Office output font or input/result content. The brand title keeps its original Myanmar Para Mono Bold face.
