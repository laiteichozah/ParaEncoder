"""Command line entrypoint for Para."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from para.convert import zg_to_unicode
from para.detect import detect_encoding, is_zawgyi
from para.io import convert_file, read_text, write_text
from para.handlers import get_handler, PlainTextHandler
from pathlib import Path
from para.batch import preview_file, batch_convert, save_report
from para.verify import verify_file
from para.privacy import NOTICE, display_notice
from para.normalize import normalize_unicode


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
            report=preview_file(args.input)
            labels={key for key in ("zawgyi","unicode","unknown") if report[key+"_runs"]}
            encoding=next(iter(labels)) if len(labels)==1 else "unknown"
    else:
        encoding=detect_encoding(sys.stdin.read())
    sys.stdout.write(f"{encoding}\n")
    return 0


def _cmd_convert(args: argparse.Namespace) -> int:
    display_notice()
    if args.input:
        converted = convert_file(
            input_path=args.input,
            output_path=args.output,
            assume_zawgyi=args.force,
            normalize=not args.no_normalize,
        )
        if not args.output:
            sys.stdout.write(converted)
    else:
        data = sys.stdin.read()
        converted = zg_to_unicode(
            data,
            normalize=not args.no_normalize,
            force=args.force,
        )
        _write_output(converted, args.output)
    return 0


def _cmd_normalize(args: argparse.Namespace) -> int:
    data = _read_input(args.input)
    normalized = normalize_unicode(data)
    _write_output(normalized, args.output)
    return 0


def _cmd_verify(args):
    report=verify_file(args.input)
    if args.report:save_report(args.report,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 1 if not report["supported"] or report["syntax"]=="failed" else 0


def _cmd_preview(args):
    report=preview_file(args.input,force=args.force,normalize=not args.no_normalize,show_text=args.show_text)
    if args.report:
        save_report(args.report,report)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0


def _cmd_batch(args):
    if not args.dry_run:display_notice()
    report=batch_convert(args.input,args.output,recursive=args.recursive,dry_run=args.dry_run,
                         force=args.force,normalize=not args.no_normalize,show_text=args.show_text)
    if args.report:
        save_report(args.report,report)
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
    parser = argparse.ArgumentParser(description="Para: Zawgyi to Unicode tooling")
    from para import __version__
    parser.add_argument("--version",action="version",version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    detect_parser = sub.add_parser("detect", help="Detect encoding of input text")
    detect_parser.add_argument("--input", help="Input file path; defaults to stdin")
    detect_parser.set_defaults(func=_cmd_detect)

    convert_parser = sub.add_parser("convert", help="Convert Zawgyi text to Unicode")
    convert_parser.add_argument("--input", help="Input file path; defaults to stdin")
    convert_parser.add_argument("--output", help="Output file path; defaults to stdout")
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

    preview=sub.add_parser("preview",help="Dry-run a supported file and report proposed changes")
    preview.add_argument("--input",required=True,help="Input file path")
    preview.add_argument("--report",help="Optional new JSON report file")
    preview.add_argument("--show-text",action="store_true",help="Include up to five short before/after text samples")
    preview.add_argument("--force",action="store_true",help="Inspect forced conversion; may damage Unicode")
    preview.add_argument("--no-normalize",action="store_true")
    preview.set_defaults(func=_cmd_preview)

    batch=sub.add_parser("batch",help="Safely convert a folder of supported files")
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
    except (OSError, ValueError, ImportError, UnicodeError) as exc:
        parser.exit(2, f"Error: {exc}\n")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
