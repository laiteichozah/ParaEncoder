# ParaEncoder user guide

ParaEncoder is designed for Burmese Zawgyi-to-Unicode conversion only. Other Myanmar-script languages (Shan, Mon, Karen, Pwo Karen, and others) are not fully supported. Support is under development; uncertain text is preserved for review.

## Install

```sh
pip install paraencoder
```

For Office documents and all non-GUI optional tools:

```sh
pip install "paraencoder[all]"
```

For the Windows/Linux desktop GUI (Office and verify dependencies included):

```sh
python -m pip install --upgrade "paraencoder[gui]"
para-gui
```

Use `paraencoder[all,gui]` for the desktop GUI plus every optional tool. `[all]` excludes Qt intentionally; Termux and servers should use base, Office, verify or API extras as needed. On first desktop launch, choose English or မြန်မာ and read both Terms of Use and Privacy Policy, then explicitly acknowledge and accept. The app saves the policy version locally. Help and About allow re-reading. The GUI-specific gate does not apply to the CLI/API.

For confidential Office files, install locally instead of uploading documents to a website or server. Local conversion does not transmit your files. Third-party hosts may collect input.

## Guided mode

Run `para`. Choose **1** for command-line mode or **2** (default) for the guided menu. Choose Convert, Verify, Preview, or Batch. Enter a path, or press F to use the local file browser. Preview the proposed conversion and select a new output path. Existing output files require explicit confirmation (default No).

## Command-line examples

```sh
para --version
para detect --input file.txt
para verify --input locale.xlf --report verify.json
para preview --input document.docx --show-text
para convert --input document.docx --output document_unicode.docx
para batch --input ./docs --recursive --dry-run
para batch --input ./docs --output ./converted --recursive --report report.json
```

Install `paraencoder[verify]` for PO/POT and YAML syntax verification. JavaScript verification uses Node.js syntax parsing, never script execution. Verification is read-only; it checks format/syntax and identifies script runs, not translation accuracy. Structured format conversion through the CLI operates on literal text; review previews before converting to protect keys, IDs and syntax.

Reports distinguish no Myanmar text, already Unicode, detected Zawgyi, and uncertain text. Do not force conversion on valid Unicode or ethnic-language text.

Office output must be a separate path with the same extension (automatically appended when omitted). Word .docx, Excel .xlsx/.xlsm and ODT are supported, with macro-enabled Word .docm rejected to avoid unsafe changes. Excel formulas and sheet names are preserved. Keep backups of complex documents.

## For developers

Read [Python API and REST API](API.md).

## Support

[Website](https://laitei.dev) · [Report issues](https://github.com/laiteichozah/ParaEncoder/issues) · [Buy Me a Coffee (optional)](https://buymeacoffee.com/laitei)


### Office legacy fonts

Explicit Zawgyi font metadata is used as a conversion hint in DOCX/XLSX/XLSM/ODT. Migrated text prefers installed Pyidaungsu, with installed Unicode Myanmar font fallback and configurable selection. Keep the original and inspect the preview. Format preservation is not identical page layout: line wrapping may change, and uncertain or ethnic-language text requires review. For Termux, install `python-lxml` using pkg before installing `paraencoder[office]` if compilation takes too long. REST API extras are optional. See [the test matrix](FORMAT_TESTS.md).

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

## v0.2.5 additions

Long file operations now show actual phases and an activity indicator on terminal stderr. Batch progress reports processed-file count and real completion percentage (including skipped/failed files); it does not estimate intra-file conversion progress. Machine-readable stdout and redirected stderr remain free of progress animation.

LibreOffice Calc `.ods` and Impress `.odp` now support read-only `verify`, `quality`, and `review` via CLI, guided mode, and REST API. Native ODF ZIP/XML verification is bounded and does not rewrite files or execute formulas/scripts. ODS locates stored non-formula cell paragraphs/string values by sheet and stored XML cell index; ODP identifies slide paragraphs and notes. ODS/ODP conversion, preview conversion and batch conversion are **not** supported yet. Existing 72 conversion extensions remain supported.


## Unicode Myanmar font settings (Office documents)

ParaEncoder prefers installed **Pyidaungsu**, otherwise chooses an installed
Unicode Myanmar font (for example Noto Sans Myanmar, Myanmar Text or Padauk).
Run `para fonts list` to inspect local font families and Myanmar coverage
where the operating system reports it. Use `para fonts set "Pyidaungsu"`
to opt in to a device-local saved default and `para fonts reset` to restore
automatic selection. In Guided mode, choose **13: Unicode Myanmar font
settings**. Override for one conversion, preview or batch using
`--myanmar-font "Font Family"`. The local API convert-file and preview forms
also accept optional `myanmar_font`; an API request does not change the saved
preference.

Font settings are stored locally only when the user explicitly saves them;
no fonts or installers are fetched automatically and no data is transmitted.
If an explicitly requested or saved font is no longer installed, conversion
reports the issue and falls back to automatic font selection. A new saved
preference must be installed when a reliable inventory is available. If font
discovery or glyph coverage is unavailable, ParaEncoder reports that its font
selection is unverified. It cannot guarantee that a
recipient's computer has the selected typeface installed.

For converted legacy Office text, Myanmar segments use the selected Unicode
Myanmar font; mixed Latin, Chinese, Devanagari/Hindi and Thai text keeps
known nonlegacy typefaces or gets an appropriate fallback where necessary.
Existing good foreign-language font runs, typed numeric fields, formulas
and uncertain Myanmar-script text are not rewritten just to change fonts.
Font fallback does not translate or convert other languages. Simple DOCX
and PPTX mixed runs can be split while preserving their formatting; complex
Word runs containing fields/breaks are not reconstructed. Excel uses native
rich text in mixed-script cells; ODT uses local inline styles when necessary.
Original document files are never overwritten automatically.

**Excel formulas:** Formula expressions and sheet names are preserved.
The Excel writing library does not evaluate formulas or retain their result
caches. When formulas exist, the converted output requests automatic full
recalculation on open/save (including when the source had manual calculation).
Open the output in Excel or a compatible spreadsheet application and allow
recalculation. Cached results may remain unavailable until that application
calculates them; do not treat ParaEncoder as a formula engine.
