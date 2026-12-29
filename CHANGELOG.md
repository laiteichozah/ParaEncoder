# Changelog

## [0.4.0]

- Add the optional local PySide6 desktop GUI for Windows/Linux with English and မြန်မာ, text and file conversion, preview/verify/quality/manual review, batch workflow, progress, Help, About and Settings. Launch with `para-gui`, `para --gui`, `para gui` or G in the interactive startup menu. Base, Office and all non-GUI installations remain Qt-free.
- Add first-launch English/မြန်မာ Terms of Use and Privacy Policy with explicit unchecked consent, local policy-version acknowledgement and read-only review from Help/About. Direct CLI, Guided mode and REST API do not require acceptance. Local conversion remains offline, with no document upload or conversion telemetry.
- Make Force Zawgyi the default for desktop single-text/file and Guided single-file/text/preview selection. Preserve explicit warning and manual preflight confirmation for likely Unicode, mixed or uncertain pasted text. Direct CLI, batch and API retain automatic detection by default; select Force only for confirmed full Zawgyi Burmese.
- Add opt-in local debounced live text conversion; leave likely Unicode, uncertain/mixed and non-Myanmar text unchanged rather than force-converting. Text status uses green for likely Unicode deliberately left unchanged, amber for caution and red for failed conversion.
- Include original verified Myanmar Para Mono Regular/Bold 0.01, Pyidaungsu 2.5.3 and Noto Sans Myanmar 2.107 under OFL 1.1 for app-local rendering. Interface font settings are independent from Office output fonts. Myanmar Text remains system-only; no automatic OS font installation, font embedding or download.
- Add individual official font download links, offline bundled-TTF opening and installed font status refresh. Keep the Para Mono Bold brand heading, dedicated application icon and Windows process identity.
- Preserve original file safety, explicit overwrite confirmation, optional local history, all existing conversion handlers, formula preservation, script-aware fonts and verification-only ODS/ODP support. Author metadata is Laitei; MIT/OFL terms and historical copyright notices remain unchanged.

## [0.3.0] - 2026-12-28

- Add script-aware Office font selection, preferring installed Pyidaungsu, configurable local preferences, compatible non-Myanmar typefaces and per-operation CLI/API overrides.
- Correct Myanmar combining-mark ordering without guessing ambiguous text.
- Preserve Excel rich text and formula expressions; request full recalculation in changed workbooks and retain unchanged files byte-for-byte.
- Extend regression coverage for multilingual documents, preferences, and spreadsheet formula handling.

## [0.2.5] - 2026-12-28

- Show real terminal batch progress using processed-file counts and percentage; display animated activity and actual stages during single-file operations without estimating completion percentage. Redirected output and machine-readable results remain clean.
- Add native LibreOffice Calc (.ods) and Impress (.odp) read-only verification, quality and manual review, including bounded ZIP and safe XML parsing. Conversion and batch conversion remain unsupported for these two formats.

## [0.2.4] - 2026-12-28

- Add read-only manual review with precise file-specific locations: text line/column, Word and ODT paragraph/run, Excel sheet/cell, actual PowerPoint slide order and notes. Include location findings in post-conversion quality reports; excerpts remain off by default.

- Add font-aware PowerPoint (.pptx) slide, table, textbox and speaker-note conversion while preserving unrelated archive parts.
- Check converted output for remaining Zawgyi, uncertain script and supported syntax; add `quality` command and read-only REST quality endpoint.
- Add opt-in local conversion metadata history, with view/disable/clear controls; never store document contents, full paths or telemetry.

- Make Q/quit/exit discoverable at interactive prompts; ask for confirmation with No as the default, keeping the current screen on cancellation.

- Show local dependency status at startup and offer explicitly confirmed, per-feature pip installation; add about and dependency commands to interactive command-line mode.

- Redesign interactive modes with high-contrast headings and menu choices, polished file browser, readable reports and separate help for both modes. Keep JSON export and CLI output unchanged.
- Use a compact QR code with the original support destination and a full quiet zone.

- Automatically inherit the input extension for output filenames without one.
- Guided and terminal single-file conversion request confirmation before replacing an existing output (default No); CLI scripts can explicitly specify `--overwrite`. The input is always protected.
- Render privacy notices inside a red-bordered terminal box, with plain text in redirected logs.
- Add clickable startup and help resource links on supported terminals, with full URLs and plain-text fallback; refresh CLI help with conversion, preview, overwrite and API examples.

## [0.2.3] - 2026-12-28

- Fix incomplete conversion in explicitly marked Zawgyi Office fonts; migrate converted runs/cells to Noto Sans Myanmar while preserving identifiable Unicode and minority-script text.
- Preserve DOCX and ODT package parts and edit text/font references without rebuilding document objects.
- Improve Excel font migration without changing formulas; maintain preview and batch font-only updates.
- Preserve UTF-8 BOM and CRLF line endings.
- Add representative smoke tests for all 71 supported file extensions, localization parser checks, and Office structure regression tests (182 tests passed).
- Document Termux installation of optional Office dependencies and clarify format limitations.

## [0.2.2] - 2026-12-28

- Fix Zawgyi short-word detection and prevent conversion of ambiguous extended Myanmar-script runs.
- Convert confident Zawgyi runs independently; preserve Unicode and mixed-language text where detection is uncertain.
- Fix ODT text traversal and enable document detection via format handlers.
- Require separate Office output paths and stage files atomically; preserve Excel formulas and sheet names.
- Correct runtime version and repository links; clarify normalization is intentionally disabled.
- Add `para preview` with dry-run counts and optional before/after samples and JSON report.
- Add `para batch` with recursive processing, separate output folder, dry-run, and JSON report; skip existing destinations and unsupported files.
- Add read-only localization verification for JSON/ARB, PO/POT, XML/XLIFF, CSV/TSV, YAML and JavaScript; distinguish valid Unicode, Zawgyi, no Myanmar text and ambiguous minority-language script.
- Add optional localhost REST API for detection, conversion, verification, preview and safe file conversion; automatic API docs, upload and archive limits.
- Add non-blocking local-processing privacy notice, recommending local installation for confidential Office files.
- Add a guided terminal menu, file browser, safe output paths and an interactive command-line mode.
- Add startup branding, developer credits, optional donation QR and documentation links.
- Add thirty-seven regression tests (77 tests passed with Office, verify and API extras installed).
