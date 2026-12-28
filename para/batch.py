"""Non-destructive previews and batch conversion."""
from __future__ import annotations
import json
import os
import shutil
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Optional

from para.convert import zg_to_unicode
from para.fonts import resolve_font
from para.detect import MYANMAR_RUN, detect_run, detect_legacy_font_run
from para.handlers import PlainTextHandler, DocxHandler, XlsxHandler, OdtHandler, PptxHandler, get_handler, is_supported
from para.io import convert_file
from para.verify import report_message
from para.quality import quality_check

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
                 show_text: bool = False,
                 progress: Optional[Callable[[str], None]] = None,
                 myanmar_font: Optional[str] = None) -> dict:
    """Run the actual conversion handler on a disposable file, never the source."""
    def phase(label: str) -> None:
        if progress is not None: progress(label)

    phase("Checking input")
    source = Path(path)
    if not source.is_file() or not is_supported(source):
        raise ValueError(f"Unsupported or missing input file: {source}")
    handler = get_handler(source)
    report = Preview(str(source))
    font_plan = None
    def inspect(value: str, legacy_font: bool = False) -> str:
        report.units += 1
        for m in MYANMAR_RUN.finditer(value):
            label = (detect_legacy_font_run if legacy_font else detect_run)(m.group())
            key = label + "_runs"
            setattr(report, key, getattr(report, key) + 1)
        converted = zg_to_unicode(value, normalize=normalize, force=force, legacy_font=legacy_font)
        if converted != value:
            report.changed_units += 1
            if show_text and len(report.samples) < 5:
                report.samples.append({"before":value[:200], "after":converted[:200]})
        return converted
    if isinstance(handler, PlainTextHandler):
        phase("Reading text")
        text=handler.read(source)
        phase("Analyzing text")
        inspect(text)
    else:
        with tempfile.TemporaryDirectory(prefix="para-preview-") as td:
            preview_path=Path(td)/source.name
            phase("Analyzing document")
            if isinstance(handler, (DocxHandler, XlsxHandler, OdtHandler, PptxHandler)):
                font_plan=resolve_font(myanmar_font)
                handler.convert(source,preview_path,inspect,
                    legacy_converter=lambda value: inspect(value,legacy_font=True),font_plan=font_plan)
            else:
                handler.convert(source,preview_path,inspect)
            phase("Validating preview")
            handler.read(preview_path)  # verify the format is readable
            if isinstance(handler, (DocxHandler, XlsxHandler, OdtHandler, PptxHandler)) and report.changed_units == 0:
                from zipfile import ZipFile
                from para.word import PART, parse_xml
                with ZipFile(source) as original, ZipFile(preview_path) as result:
                    if isinstance(handler, DocxHandler):
                        def font_map(z):
                            return {name: [tuple(sorted(el.attrib.items()))
                                for el in parse_xml(z.read(name)).iter(
                                    "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts")]
                                for name in z.namelist() if PART.fullmatch(name)}
                        changed_font=font_map(original)!=font_map(result)
                    elif isinstance(handler, PptxHandler):
                        from para.powerpoint import PART as PPT_PART
                        changed_font=any(original.read(name)!=result.read(name) for name in original.namelist() if PPT_PART.fullmatch(name))
                    elif isinstance(handler, OdtHandler):
                        changed_font=any(original.read(name)!=result.read(name) for name in ("content.xml","styles.xml") if name in original.namelist())
                    else:
                        from openpyxl import load_workbook
                        w1=load_workbook(source,keep_vba=source.suffix.lower()==".xlsm",rich_text=True)
                        w2=load_workbook(preview_path,keep_vba=source.suffix.lower()==".xlsm",rich_text=True)
                        changed_font=any(c1.font.name!=c2.font.name or c1.value!=c2.value
                            for s1,s2 in zip(w1.worksheets,w2.worksheets)
                            for row1,row2 in zip(s1.iter_rows(),s2.iter_rows())
                            for c1,c2 in zip(row1,row2))
                        w1.close();w2.close()
                    if changed_font:report.changed_units=1
    summary=asdict(report)
    summary["message"]=report_message(report.zawgyi_runs,report.unicode_runs,report.unknown_runs)
    if font_plan is not None:
        summary["myanmar_font"]=font_plan.myanmar
        if font_plan.warning:summary["font_warning"]=font_plan.warning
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
                  show_text: bool = False,
                  progress: Optional[Callable[[int, Optional[int], str], None]] = None,
                  myanmar_font: Optional[str] = None) -> dict:
    """Process files independently; progress reports processed/total and current phase.

    The denominator is the number of non-directory entries in the initial
    snapshot, including unsupported files, skips and failures.
    """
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
    if progress is not None: progress(0, None, "Finding files")
    paths=sorted((p for p in (root.rglob("*") if recursive else root.iterdir()) if not p.is_dir()),key=lambda p:str(p))
    total=len(paths)
    if progress is not None: progress(0, total, "Ready")
    report={"input":str(root),"output":str(target) if target else None,
            "dry_run":dry_run,"files":[],"converted":0,"unchanged":0,"skipped":0,"failed":0}
    for index, src in enumerate(paths, 1):
        def phase(label: str) -> None:
            if progress is not None: progress(index - 1, total, label)

        phase("Checking file")
        rel=src.relative_to(root)
        entry={"path":str(rel)}
        if src.is_symlink() or not src.is_file() or not is_supported(src):
            entry.update(status="skipped",reason="Unsupported file or symlink")
            report["skipped"]+=1
            report["files"].append(entry)
            if progress is not None: progress(index, total, "Skipped")
            continue
        try:
            dst=target/rel if target else None
            if not dry_run and dst is not None:
                if dst.exists() or dst.is_symlink():
                    raise FileExistsError("Output already exists; left untouched.")
                if target not in dst.resolve().parents:
                    raise ValueError("Unsafe output path outside the output folder.")
            info=preview_file(str(src),force=force,normalize=normalize,show_text=show_text,progress=phase,myanmar_font=myanmar_font)
            info.pop("path",None)
            entry.update(info)
            changed=bool(info["changed_units"])
            if not dry_run and dst is not None:
                dst.parent.mkdir(parents=True,exist_ok=True)
                if changed:
                    convert_file(input_path=str(src),output_path=str(dst),assume_zawgyi=force,normalize=normalize,progress=phase,myanmar_font=myanmar_font)
                    phase("Checking Unicode quality")
                    entry["quality"]=quality_check(str(dst))
                else:
                    phase("Copying unchanged file")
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
        if progress is not None: progress(index, total, entry["status"].capitalize())
    return report

def save_report(path: str, report: dict) -> None:
    """Create a new UTF-8 report. Do not overwrite existing files."""
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
        f.write("\n")
