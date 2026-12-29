# ParaEncoder developer API

ParaEncoder provides an importable Python API and an optional local HTTP API. Both use the same conservative converter. The converter targets Burmese Zawgyi, not every Myanmar-script language. Uncertain input is preserved for manual review. Local processing does not send telemetry or files to a remote server. Do not submit confidential files to an untrusted hosted API.

## Python API

```python
from para import detect_encoding, zg_to_unicode
from para.verify import verify_file
from para.batch import preview_file, batch_convert

print(detect_encoding("ေတာင္"))           # zawgyi
print(zg_to_unicode("ေတာင္"))              # တောင်
print(zg_to_unicode("မင်္ဂလာပါ"))           # unchanged
report = verify_file("locale.json")         # read-only
preview = preview_file("document.docx")    # no original file changes
batch = batch_convert("./docs", dry_run=True, recursive=True)
```

An overall detection label can be zawgyi, unicode or unknown. Mixed input may report unknown even if some confidently identified runs are converted. Do not use force=True on multilingual data. normalize_unicode currently returns text unchanged intentionally.

## Local REST API

Install optional dependencies and start the server:

```sh
pip install "paraencoder[all]"  # Includes all non-GUI optional tools.
para serve --port 8000
```

Open http://127.0.0.1:8000/docs for Swagger UI. OpenAPI JSON is at http://127.0.0.1:8000/openapi.json.

| Method | Endpoint | Input / result |
| --- | --- | --- |
| GET | /api/v1/health | Version, status and privacy notice |
| POST | /api/v1/detect | JSON text; encoding, per-run counts and message |
| POST | /api/v1/convert | JSON text; converted text, changed flag and report |
| POST | /api/v1/verify | Multipart file; syntax status and script report |
| POST | /api/v1/preview | Multipart file; dry-run, optional show_text flag |
| POST | /api/v1/convert-file | Multipart plain text or Office file; converted download |

### Detect and convert text

```sh
curl -X POST http://127.0.0.1:8000/api/v1/detect \\
  -H 'Content-Type: application/json' \\
  -d '{"text":"ေတာင္"}'

curl -X POST http://127.0.0.1:8000/api/v1/convert \\
  -H 'Content-Type: application/json' \\
  -d '{"text":"ေတာင္","force":false}'
```

Representative conversion response (the full response also contains a privacy notice):

```json
{
  "encoding": "zawgyi",
  "runs": {"zawgyi": 1, "unicode": 0, "unknown": 0},
  "message": "Zawgyi text detected; conversion recommended.",
  "text": "တောင်",
  "changed": true
}
```

### Verify, preview and convert files

```sh
curl -F 'file=@locale.xlf' http://127.0.0.1:8000/api/v1/verify
curl -F 'file=@document.docx' http://127.0.0.1:8000/api/v1/preview
curl -F 'file=@document.docx' http://127.0.0.1:8000/api/v1/convert-file -o document_unicode.docx
```

Structured localization and source-code files can be verified and previewed; file conversion in the REST API is restricted to supported Office and plain-text document formats to avoid changing keys and code unintentionally.

### Limits and privacy

The CLI server binds to 127.0.0.1. It is not an authenticated public service. HTTP requests require Content-Length; uploads are limited to 5 MiB, text inputs to 100,000 characters, and Office archive expansion to 50 MiB with at most 2,000 entries. Files are processed in temporary directories and deleted after the response is prepared. No telemetry or request-body logs are added by the application. A third-party deployment may store or log requests separately; use HTTPS, authentication and explicit privacy safeguards before making a deployment accessible on the internet. For private Office files, use local CLI conversion instead.

Responses use 413 for size limits, 415 for unsupported file formats, 422 for invalid files or inputs, and 411 for absent request length.

[Report a bug](https://github.com/laiteichozah/ParaEncoder/issues)

### File output (v0.2.4)

`from para.io import convert_file`

`convert_file(input_path="document.docx", output_path="converted")` saves `converted.docx`. An existing output raises `FileExistsError` unless `overwrite=True` is supplied. The original input is never overwritten. REST uploads remain isolated in temporary directories.

### PowerPoint, output quality, and local history

`para convert --input slides.pptx --output slides_unicode` converts slide text boxes, tables, grouped shapes and speaker-note runs with explicit legacy-font hints. Unrelated package parts, pictures and chart data are retained. Macro-enabled presentations are rejected; master/theme fonts, SmartArt, fields and embedded/chart text are not guaranteed to be converted. Font replacement can change line wrapping; review the slide visually.

`para quality --input slides_unicode.pptx` checks for confidently detected remaining Zawgyi, uncertain script, and supported syntax. Local REST clients can also POST a multipart file to `/api/v1/quality`. A successful result is not a guarantee of spelling, semantic accuracy or layout. File conversions through the CLI and guided mode automatically report quality after saving; batch reports include per-converted-file quality.

`para history enable` opts into local history. It records timestamps, input/output basenames and quality status only (maximum 200 records); no full path, document content or network transfer. Use `para history show`, `para history disable`, and `para history clear` (clear needs confirmation). Guided menu actions 10 and 11 provide quality and history. Python/REST conversions do not record history.

### Manual review report

`para review --input converted.docx --report review.json` identifies detected Zawgyi-like and uncertain Myanmar-script runs without rewriting files. Excel reports sheet/cell, PowerPoint uses actual presentation slide order (including notes), Word and ODT report document part/paragraph plus text segment, and raw text reports line/column. Word page pagination varies by renderer and is deliberately not guessed. Use `--show-text` only when you want excerpts; by default reports omit text. Guided mode option 12 offers review, and quality reports include locations automatically when detection flags runs. `/api/v1/review` accepts a multipart file and optional `show_text`. Reports list up to 500 findings and count all checked findings. Uncertain text may be valid ethnic-language Unicode; manually review rather than forcing conversion.

## v0.2.5 additions

Long file operations now show actual phases and an activity indicator on terminal stderr. Batch progress reports processed-file count and real completion percentage (including skipped/failed files); it does not estimate intra-file conversion progress. Machine-readable stdout and redirected stderr remain free of progress animation.

LibreOffice Calc `.ods` and Impress `.odp` now support read-only `verify`, `quality`, and `review` via CLI, guided mode, and REST API. Native ODF ZIP/XML verification is bounded and does not rewrite files or execute formulas/scripts. ODS locates stored non-formula cell paragraphs/string values by sheet and stored XML cell index; ODP identifies slide paragraphs and notes. ODS/ODP conversion, preview conversion and batch conversion are **not** supported yet. Existing 72 conversion extensions remain supported.
