# Changelog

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
