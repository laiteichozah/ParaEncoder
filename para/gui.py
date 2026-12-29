"""Optional local desktop UI; imports Qt only when launched."""
from __future__ import annotations

import os
import sys
from pathlib import Path

def launch() -> int:
    if os.environ.get("TERMUX_VERSION") or "/com.termux/" in os.environ.get("PREFIX", ""):
        print("The desktop GUI is intended for Windows/Linux desktops. Use para for the guided Termux CLI.", file=sys.stderr)
        return 2
    if sys.platform.startswith("linux") and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY") or os.environ.get("QT_QPA_PLATFORM") in ("offscreen","minimal")):
        print("No graphical display found. Use para for the guided CLI, or launch from a desktop session.", file=sys.stderr)
        return 2
    try:
        from para.gui_window import run
    except ImportError as exc:
        print("Desktop GUI needs PySide6. Install with: pip install 'paraencoder[gui]'", file=sys.stderr)
        print(str(exc), file=sys.stderr)
        return 2
    return run()

def main() -> int:
    return launch()

def execute(operation, values, progress=lambda *x: None):
    """Shared operations, local only; safe to invoke from a worker thread."""
    from para.convert import zg_to_unicode
    from para.detect import detect_encoding
    from para.io import convert_file, output_file_path
    from para.batch import preview_file, batch_convert
    from para.verify import verify_file
    from para.quality import quality_check
    from para.review import review_file
    from para import history
    def phase(label):
        progress(0, None, label)
    if operation == "text":
        phase("Converting text")
        source = values["text"]
        return {"text": zg_to_unicode(source, force=values.get("force", False)),
                "encoding": detect_encoding(source)}
    source = values.get("source", "")
    if not source:
        raise ValueError("Select an input file or folder.")
    if operation == "verify":
        phase("Verifying input")
        return verify_file(source)
    if operation == "quality":
        phase("Checking Unicode quality")
        return quality_check(source)
    if operation == "review":
        phase("Reviewing input")
        return review_file(source, show_text=False)
    options = {"force": values.get("force", False),
               "myanmar_font": values.get("font") or None}
    if operation == "preview":
        return preview_file(source, progress=phase, **options)
    if operation == "batch":
        return batch_convert(source, values.get("target") or None,
                             recursive=values.get("recursive", False),
                             dry_run=values.get("dry_run", False),
                             progress=progress, **options)
    if operation == "convert":
        if not values.get("target"):
            raise ValueError("Choose a separate output file.")
        out=output_file_path(source, values["target"])
        convert_file(input_path=source, output_path=str(out),
                     assume_zawgyi=options["force"], myanmar_font=options["myanmar_font"],
                     overwrite=values.get("overwrite", False), progress=phase)
        phase("Checking Unicode quality")
        result=quality_check(str(out))
        try:
            history.record(Path(source),out,result["status"])
        except (OSError,history.sqlite3.Error):
            pass
        office = Path(source).suffix.lower() in {".docx", ".xlsx", ".xlsm", ".odt", ".pptx"}
        font_fields = {}
        if office:
            from para.fonts import resolve_font
            plan = resolve_font(options["myanmar_font"])
            font_fields = {"myanmar_font": plan.myanmar, "font_warning": plan.warning or None}
        return {"output": str(out), "quality": result,
                "excel_note": "Excel recalculates formula caches when changed files are opened."
                if Path(source).suffix.lower() in {".xlsx",".xlsm"} else None, **font_fields}
    raise ValueError("Unknown operation.")

def format_result(value, language="en"):
    """Plain-language report rather than raw JSON for non-technical users."""
    from para.gui_i18n import report_label, report_value, tr
    lines=[]
    def label(key):
        return report_label(str(key), language)
    def emit(obj, level=0, parent_key=""):
        pad="  "*level
        if isinstance(obj,dict):
            for key,item in obj.items():
                if item is None:
                    continue
                if isinstance(item,(dict,list)):
                    if not item:continue
                    lines.append(f"{pad}{label(key)}:")
                    emit(item,level+1,str(key))
                else:
                    item=report_value(str(key),item,language)
                    lines.append(f"{pad}{label(key)}: {item}")
        elif isinstance(obj,list):
            for index,item in enumerate(obj,1):
                if isinstance(item,(dict,list)):
                    lines.append(f"{pad}• {index}.")
                    emit(item,level+1)
                else:lines.append(f"{pad}• {report_value(parent_key,item,language)}")
        else:lines.append(pad+str(obj))
    emit(value)
    return "\n".join(lines) or tr("No findings.",language)

