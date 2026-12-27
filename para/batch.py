"""Non-destructive previews and batch conversion."""
from __future__ import annotations
import json
import os
import shutil
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional

from para.convert import zg_to_unicode
from para.detect import MYANMAR_RUN, detect_run
from para.handlers import PlainTextHandler, get_handler, is_supported
from para.io import convert_file
from para.verify import report_message

@dataclass
class Preview:
    path: str
    units: int = 0
    changed_units: int = 0
    zawgyi_runs: int = 0
    unicode_runs: int = 0
    unknown_runs: int = 0
    samples: list[dict[str,str]] = field(default_factory=list)

def preview_file(path: str, *, force: bool = False, normalize: bool = True,
                 show_text: bool = False) -> dict:
    """Run the actual conversion handler on a disposable file, never the source."""
    source = Path(path)
    if not source.is_file() or not is_supported(source):
        raise ValueError(f"Unsupported or missing input file: {source}")
    handler = get_handler(source)
    report = Preview(str(source))
    def inspect(value: str) -> str:
        report.units += 1
        for m in MYANMAR_RUN.finditer(value):
            label = detect_run(m.group())
            key = label + "_runs"
            setattr(report, key, getattr(report, key) + 1)
        converted = zg_to_unicode(value, normalize=normalize, force=force)
        if converted != value:
            report.changed_units += 1
            if show_text and len(report.samples) < 5:
                report.samples.append({"before":value[:200], "after":converted[:200]})
        return converted
    if isinstance(handler, PlainTextHandler):
        inspect(handler.read(source))
    else:
        with tempfile.TemporaryDirectory(prefix="para-preview-") as td:
            preview_path=Path(td)/source.name
            handler.convert(source,preview_path,inspect)
            handler.read(preview_path)  # verify the format is readable
    summary=asdict(report)
    summary["message"]=report_message(report.zawgyi_runs,report.unicode_runs,report.unknown_runs)
    return summary

def _copy_original(src: Path, dst: Path) -> None:
    fd,tmp=tempfile.mkstemp(dir=dst.parent,suffix=dst.suffix)
    os.close(fd)
    try:
        shutil.copyfile(src,tmp)
        os.replace(tmp,dst)
    finally:
        Path(tmp).unlink(missing_ok=True)

def batch_convert(input_dir: str, output_dir: Optional[str] = None, *,
                  recursive: bool = False, dry_run: bool = False,
                  force: bool = False, normalize: bool = True,
                  show_text: bool = False) -> dict:
    """Process supported files independently, preserving relative paths."""
    root=Path(input_dir).resolve()
    if not root.is_dir():
        raise ValueError("Input must be an existing folder.")
    target=Path(output_dir).resolve() if output_dir else None
    if not dry_run and target is None:
        raise ValueError("Batch conversion requires a separate --output folder.")
    if target and (target==root or root in target.parents or target in root.parents):
        raise ValueError("Output folder must be separate from the input folder and its parents.")
    if target and target.exists() and not target.is_dir():
        raise ValueError("Output must be a folder.")
    # Snapshot candidate files before making any output.
    paths=sorted(root.rglob("*") if recursive else root.iterdir(),key=lambda p:str(p))
    report={"input":str(root),"output":str(target) if target else None,
            "dry_run":dry_run,"files":[],"converted":0,"unchanged":0,"skipped":0,"failed":0}
    for src in paths:
        if src.is_dir():
            continue
        rel=src.relative_to(root)
        entry={"path":str(rel)}
        if src.is_symlink() or not src.is_file() or not is_supported(src):
            entry.update(status="skipped",reason="Unsupported file or symlink")
            report["skipped"]+=1
            report["files"].append(entry)
            continue
        try:
            dst=target/rel if target else None
            if not dry_run and dst is not None:
                if dst.exists() or dst.is_symlink():
                    raise FileExistsError("Output already exists; left untouched.")
                if target not in dst.resolve().parents:
                    raise ValueError("Unsafe output path outside the output folder.")
            info=preview_file(str(src),force=force,normalize=normalize,show_text=show_text)
            info.pop("path",None)
            entry.update(info)
            changed=bool(info["changed_units"])
            if not dry_run and dst is not None:
                dst.parent.mkdir(parents=True,exist_ok=True)
                if changed:
                    convert_file(input_path=str(src),output_path=str(dst),assume_zawgyi=force,normalize=normalize)
                else:
                    _copy_original(src,dst)
            entry["status"]="converted" if changed else "unchanged"
            report[entry["status"]]+=1
        except FileExistsError as exc:
            entry.update(status="skipped",reason=str(exc))
            report["skipped"]+=1
        except Exception as exc:
            entry.update(status="failed",reason=f"{type(exc).__name__}: {exc}")
            report["failed"]+=1
        report["files"].append(entry)
    return report

def save_report(path: str, report: dict) -> None:
    """Create a new UTF-8 report. Do not overwrite existing files."""
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
        f.write("\n")
