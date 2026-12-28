# ParaEncoder user guide

ParaEncoder is designed for Burmese Zawgyi-to-Unicode conversion only. Other Myanmar-script languages (Shan, Mon, Karen, Pwo Karen, and others) are not fully supported. Support is under development; uncertain text is preserved for review.

## Install

```sh
pip install paraencoder
```

For Office documents and all optional tools:

```sh
pip install "paraencoder[all]"
```

For confidential Office files, install locally instead of uploading documents to a website or server. Local conversion does not transmit your files. Third-party hosts may collect input.

## Guided mode

Run `para`. Choose **1** for command-line mode or **2** (default) for the guided menu. Choose Convert, Verify, Preview, or Batch. Enter a path, or press F to use the local file browser. Preview the proposed conversion and select a new output path. Existing destinations are not overwritten by the guided menu.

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

Office output must be a separate path with the same extension. Word .docx, Excel .xlsx/.xlsm and ODT are supported, with macro-enabled Word .docm rejected to avoid unsafe changes. Excel formulas and sheet names are preserved. Keep backups of complex documents.

## For developers

Read [Python API and REST API](API.md).

## Support

[Website](https://laitei.dev) · [Report issues](https://github.com/laiteichozah/ParaEncoder/issues) · [Buy Me a Coffee (optional)](https://buymeacoffee.com/laitei)


### Office legacy fonts

Explicit Zawgyi font metadata is used as a conversion hint in DOCX/XLSX/XLSM/ODT. Migrated text uses Noto Sans Myanmar; install the font locally for correct rendering. Keep the original and inspect the preview. Format preservation is not identical page layout: line wrapping may change, and uncertain or ethnic-language text requires review. For Termux, install `python-lxml` using pkg before installing `paraencoder[office]` if compilation takes too long. REST API extras are optional. See [the test matrix](FORMAT_TESTS.md).
