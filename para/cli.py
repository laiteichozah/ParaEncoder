"""Command line entrypoint for Para."""

from __future__ import annotations

import argparse
import json
import sys
import shlex
from zipfile import BadZipFile
from typing import Optional

from para.convert import zg_to_unicode
from para.detect import detect_encoding, is_zawgyi
from para.io import convert_file, read_text, write_text, output_file_path, check_output_path
from para.handlers import get_handler, PlainTextHandler
from pathlib import Path
from para.batch import preview_file, batch_convert, save_report
from para.verify import verify_file
from para.quality import quality_check
from para.review import review_file
from para import history
from para.privacy import NOTICE, display_notice
from para.normalize import normalize_unicode
from para.progress import ProgressDisplay


def _read_input(input_path: Optional[str]) -> str:
    if input_path:
        return read_text(input_path)
    return sys.stdin.read()


def _write_output(data: str, output_path: Optional[str]) -> None:
    if output_path:
        write_text(output_path, data)
    else:
        sys.stdout.write(data)


def _cmd_detect(args: argparse.Namespace) -> int:
    if args.input:
        handler=get_handler(Path(args.input))
        if isinstance(handler,PlainTextHandler):
            encoding=detect_encoding(handler.read(Path(args.input)))
        else:
            with ProgressDisplay("Detecting") as progress:
                report=preview_file(args.input,progress=progress.phase)
            labels={key for key in ("zawgyi","unicode","unknown") if report[key+"_runs"]}
            encoding=next(iter(labels)) if len(labels)==1 else "unknown"
    else:
        encoding=detect_encoding(sys.stdin.read())
    sys.stdout.write(f"{encoding}\n")
    return 0


def _cmd_convert(args: argparse.Namespace) -> int:
    display_notice()
    if args.input:
        source=Path(args.input)
        dest=output_file_path(source,args.output) if args.output else None
        allow_overwrite=args.overwrite
        if dest is not None:
            check_output_path(source,dest,overwrite=True)
            if dest.exists() and not allow_overwrite:
                if not sys.stdin.isatty():
                    raise FileExistsError(f"Output already exists: {dest}. Use --overwrite to replace it.")
                print(f"Output already exists: {dest}. Overwrite? [y/N]: ",end="",file=sys.stderr,flush=True)
                try: allow_overwrite=input().strip().casefold() in ("y","yes")
                except EOFError: allow_overwrite=False
                if not allow_overwrite:
                    print("Cancelled; existing file unchanged.",file=sys.stderr)
                    return 1
        with ProgressDisplay("Conversion") as progress:
            converted = convert_file(
                input_path=args.input,
                output_path=args.output,
                assume_zawgyi=args.force,
                normalize=not args.no_normalize,
                overwrite=allow_overwrite,
                progress=progress.phase,
            )
            if dest is not None:
                progress.phase("Checking Unicode quality")
                check=quality_check(str(dest))
        if dest is not None:
            print(f"Saved: {dest}",file=sys.stderr)
            print(f"Quality: {check['status']} — {check['message']}",file=sys.stderr)
            if check.get("review",{}).get("finding_count"):
                print(f"Manual review: {check['review']['finding_count']} findings. Run para review --input {shlex.quote(str(dest))} for locations.",file=sys.stderr)
            try:history.record(source,dest,check["status"])
            except (OSError,history.sqlite3.Error) as exc:print(f"History unavailable: {exc}",file=sys.stderr)
        if not args.output:
            sys.stdout.write(converted)
    else:
        data = sys.stdin.read()
        with ProgressDisplay("Conversion") as progress:
            progress.phase("Converting text")
            converted = zg_to_unicode(
                data,
                normalize=not args.no_normalize,
                force=args.force,
            )
            if args.output and Path(args.output).exists() and not args.overwrite:
                raise FileExistsError("Output already exists; use --overwrite to replace it (stdin conversion).")
            if args.output:
                progress.phase("Writing converted output")
                _write_output(converted, args.output)
        if not args.output:
            _write_output(converted, None)
    return 0


def _cmd_normalize(args: argparse.Namespace) -> int:
    data = _read_input(args.input)
    normalized = normalize_unicode(data)
    _write_output(normalized, args.output)
    return 0


def _cmd_verify(args):
    with ProgressDisplay("Verification") as progress:
        progress.phase("Analyzing file")
        report=verify_file(args.input)
    if args.report:save_report(args.report,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 1 if not report["supported"] or report["syntax"]=="failed" else 0


def _cmd_quality(args):
    with ProgressDisplay("Quality check") as progress:
        progress.phase("Analyzing file")
        report=quality_check(args.input)
    if args.report:save_report(args.report,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report['status'] in ('no_myanmar','no_detected_zawgyi') else 1


def _cmd_review(args):
    with ProgressDisplay("Manual review") as progress:
        progress.phase("Analyzing file")
        report=review_file(args.input,show_text=args.show_text)
    if args.report:save_report(args.report,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report['status']=='ok' else 1


def _cmd_history(args):
    if args.action=='enable':history.set_enabled(True)
    elif args.action=='disable':history.set_enabled(False)
    elif args.action=='clear':
        if not args.yes:
            if not sys.stdin.isatty():raise ValueError('Use --yes to confirm clearing local history.')
            if input('Clear local conversion history? [y/N]: ').strip().casefold() not in ('yes','y'):return 1
        history.clear()
    print(json.dumps({'enabled':history.enabled(),'entries':history.records()},ensure_ascii=False,indent=2))
    return 0


def _cmd_preview(args):
    with ProgressDisplay("Preview") as progress:
        report=preview_file(args.input,force=args.force,normalize=not args.no_normalize,show_text=args.show_text,progress=progress.phase)
    if args.report:
        save_report(args.report,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0


def _cmd_batch(args):
    if not args.dry_run:display_notice()
    with ProgressDisplay("Batch preview" if args.dry_run else "Batch") as progress:
        report=batch_convert(args.input,args.output,recursive=args.recursive,dry_run=args.dry_run,
                             force=args.force,normalize=not args.no_normalize,show_text=args.show_text,progress=progress.batch)
    if args.report:
        save_report(args.report,report)
    try:history.record_batch(report)
    except (OSError,history.sqlite3.Error) as exc:print(f"History unavailable: {exc}",file=sys.stderr)
    for item in report["files"]:
        print(f'{item["status"].upper()}: {item["path"]}' + (" — "+item["reason"] if "reason" in item else " — "+item.get("message","") if item.get("message") else ""))
    prefix="Dry run" if args.dry_run else "Batch complete"
    print(f'{prefix}: {report["converted"]} {"would convert" if args.dry_run else "converted"}, '
          f'{report["unchanged"]} unchanged, {report["skipped"]} skipped, {report["failed"]} failed.')
    return 1 if report["failed"] else 0


def _cmd_serve(args):
    try:import uvicorn
    except ImportError:raise ValueError("Install paraencoder[api] to start the local REST API.")
    if not 1<=args.port<=65535:raise ValueError("Port must be 1–65535.")
    display_notice()
    uvicorn.run("para.api:app",host="127.0.0.1",port=args.port,access_log=False)
    return 0


def build_parser() -> argparse.ArgumentParser:
    from para.branding import resource_text
    examples = (
        "Quick start:\n"
        "  para                                       Guided or command-line mode\n"
        "  para detect --input report.docx             Detect encoding\n"
        "  para preview --input report.docx            Preview proposed changes\n"
        "  para convert --input report.docx --output report_unicode\n"
        "      Adds .docx automatically; original is protected.\n"
        "      Existing output: confirm [y/N], or use --overwrite in scripts.\n"
        "  para verify --input locale.po               Read-only localization check\n"
        "  para quality --input converted.docx        Check converted output\n"
        "  para review --input converted.docx         Locate text needing review\n"
        "  para history enable                        Opt in to local metadata history\n"
        "  para batch --input ./docs --recursive --dry-run\n"
        "  para batch --input ./docs --output ./converted --recursive\n"
        "      Skips existing outputs; copies original files safely.\n"
        "  para serve --port 8000                      Local REST API (optional)\n"
        "  para --version                             Installed version\n"
        "  In interactive mode: choose 3 for dependency status/setup;\n"
        "      command mode also accepts about, deps, install office and help.\n"
        "\nPrivacy: Local conversion does not send telemetry. Review ambiguous\n"
        "Myanmar-script text manually. For confidential documents use ParaEncoder locally.\n"
        "Office support: pip install 'paraencoder[office]'\n"
        "API support: pip install 'paraencoder[api]'\n"
    )
    parser = argparse.ArgumentParser(description="ParaEncoder: Burmese Zawgyi to Unicode conversion, detection and verification",
        epilog=examples+"\n"+resource_text(),formatter_class=argparse.RawDescriptionHelpFormatter)
    from para import __version__
    parser.add_argument("--version",action="version",version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    detect_parser = sub.add_parser("detect", help="Detect encoding of input text")
    detect_parser.add_argument("--input", help="Input file path; defaults to stdin")
    detect_parser.set_defaults(func=_cmd_detect)

    convert_parser = sub.add_parser("convert", help="Convert Zawgyi text to Unicode")
    convert_parser.add_argument("--input", help="Input file path; defaults to stdin")
    convert_parser.add_argument("--output", help="Output filename (missing extension inherited from input); defaults to stdout")
    convert_parser.add_argument("--overwrite",action="store_true",help="Explicitly allow replacing an existing output file; never the input")
    convert_parser.add_argument(
        "--force",
        action="store_true",
        help="Force conversion even if detection is uncertain",
    )
    convert_parser.add_argument(
        "--no-normalize",
        action="store_true",
        help="Skip Unicode normalization step",
    )
    convert_parser.set_defaults(func=_cmd_convert)

    normalize_parser = sub.add_parser("normalize", help="Normalize Unicode Burmese text")
    normalize_parser.add_argument("--input", help="Input file path; defaults to stdin")
    normalize_parser.add_argument("--output", help="Output file path; defaults to stdout")
    normalize_parser.set_defaults(func=_cmd_normalize)

    verify=sub.add_parser("verify",help="Check encoding and supported localization-file structure without conversion")
    verify.add_argument("--input",required=True,help="Input file")
    verify.add_argument("--report",help="Optional new JSON report")
    verify.set_defaults(func=_cmd_verify)

    quality=sub.add_parser("quality",help="Check a converted file for remaining Zawgyi and ambiguity")
    quality.add_argument("--input",required=True,help="Converted output filename")
    quality.add_argument("--report",help="Optional new JSON quality report")
    quality.set_defaults(func=_cmd_quality)

    review=sub.add_parser("review",help="Read-only manual review with file-specific locations")
    review.add_argument("--input",required=True,help="Source or converted file")
    review.add_argument("--show-text",action="store_true",help="Include short sensitive text excerpts (off by default)")
    review.add_argument("--report",help="Optional new JSON report")
    review.set_defaults(func=_cmd_review)

    hist=sub.add_parser("history",help="Opt-in device-local metadata history")
    hist.add_argument("action",choices=["show","enable","disable","clear"],nargs="?",default="show")
    hist.add_argument("--yes",action="store_true",help="Confirm clear history in scripts")
    hist.set_defaults(func=_cmd_history)

    preview=sub.add_parser("preview",help="Dry-run a supported file and report proposed changes")
    preview.add_argument("--input",required=True,help="Input file path")
    preview.add_argument("--report",help="Optional new JSON report file")
    preview.add_argument("--show-text",action="store_true",help="Include up to five short before/after text samples")
    preview.add_argument("--force",action="store_true",help="Inspect forced conversion; may damage Unicode")
    preview.add_argument("--no-normalize",action="store_true")
    preview.set_defaults(func=_cmd_preview)

    batch=sub.add_parser("batch",help="Safely convert a folder of supported files",description="Preview or convert a folder. Existing output files are skipped; the original folder remains unchanged.")
    batch.add_argument("--input",required=True,help="Input folder")
    batch.add_argument("--output",help="Separate destination folder; required unless --dry-run")
    batch.add_argument("--recursive",action="store_true",help="Include subfolders")
    batch.add_argument("--dry-run",action="store_true",help="Report without creating output files")
    batch.add_argument("--report",help="Optional new JSON report file")
    batch.add_argument("--show-text",action="store_true",help="Include up to five short text samples per file in reports")
    batch.add_argument("--force",action="store_true",help="Force legacy conversion; may damage Unicode")
    batch.add_argument("--no-normalize",action="store_true")
    batch.set_defaults(func=_cmd_batch)

    serve=sub.add_parser("serve",help="Run the local REST API on 127.0.0.1")
    serve.add_argument("--port",type=int,default=8000)
    serve.set_defaults(func=_cmd_serve)

    return parser


def main(argv: Optional[list[str]] = None) -> int:
    argv=list(sys.argv[1:] if argv is None else argv)
    if not argv or argv==["--interactive"]:
        from para.interactive import interactive_main
        return interactive_main()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, ImportError, UnicodeError, BadZipFile, history.sqlite3.Error) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
