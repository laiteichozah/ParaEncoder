"""Beginner-friendly guided menu for ParaEncoder (no shell execution)."""
from __future__ import annotations
import json
import shlex
import sys
from pathlib import Path
from para import __version__
from para.batch import batch_convert,preview_file,save_report
from para.convert import zg_to_unicode
from para.detect import detect_encoding
from para.handlers import is_supported,get_handler
from para.io import convert_file
from para.privacy import NOTICE, display_notice
from para.verify import verify_file
from para.branding import banner

class QuitMenu(Exception):
    pass

def ask(prompt: str, default: str="") -> str:
    while True:
        answer=input(prompt+(f" [{default}]" if default else "")+": ").strip()
        if answer.casefold() in ("q","quit","exit"):
            if input("Quit ParaEncoder? [y/N]: ").strip().lower() in ("y","yes"):
                raise QuitMenu()
            continue
        return answer or default

def choose(prompt,options,default=""):
    while True:
        print("\n"+prompt)
        for k,label in options.items(): print(f"  {k}) {label}"+(" (default)" if k==default else ""))
        answer=ask("Choose",default).lower()
        if answer in options:return answer
        print("Invalid choice.")

def yes(prompt,default=False):
    return ask(prompt+" [Y/n]" if default else prompt+" [y/N]","y" if default else "n").lower() in ("y","yes")

def clean_path(value):
    value=value.strip()
    if len(value)>=2 and value[0]==value[-1] and value[0] in ("'",'"'):value=value[1:-1]
    return Path(value).expanduser().resolve()

def initial_folder():
    downloads=Path.home()/"storage"/"downloads"
    return downloads.resolve() if downloads.is_dir() else Path.cwd()

def browse(*,directory=False):
    folder=initial_folder()
    page=0
    while True:
        try:
            entries=sorted((p for p in folder.iterdir() if not p.is_symlink() and
                            (p.is_dir() or (not directory and p.is_file() and is_supported(p)))),
                           key=lambda p:(not p.is_dir(),p.name.casefold()))
        except OSError as exc:
            print(f"Unable to open {folder}: {exc}")
            folder=folder.parent;page=0;continue
        pages=max(1,(len(entries)+19)//20);page=min(page,pages-1)
        print(f"\nBrowse: {folder}  (page {page+1}/{pages})")
        visible=entries[page*20:(page+1)*20]
        for i,p in enumerate(visible,1):print(f"  {i}) {p.name}"+("/" if p.is_dir() else ""))
        print("  U=parent  N=next  P=previous  D=Downloads  H=Home  G=go to path  0=back")
        if directory:print("  S=select this folder")
        v=ask("Choose").lower()
        if v=="0":return None
        if v=="s" and directory:return folder
        if v=="u":folder=folder.parent;page=0
        elif v=="n":page=min(page+1,pages-1)
        elif v=="p":page=max(0,page-1)
        elif v=="h":folder=Path.home();page=0
        elif v=="d":
            cand=Path.home()/"storage"/"downloads"
            if not cand.is_dir():cand=Path.home()/"Downloads"
            if cand.is_dir():folder=cand.resolve();page=0
            else:print("Downloads folder unavailable.")
        elif v=="g":
            cand=clean_path(ask("Folder or file path"))
            if cand.is_dir():folder=cand;page=0
            elif not directory and cand.is_file() and is_supported(cand):return cand
            else:print("Invalid or unsupported path.")
        elif v.isdigit() and 1<=int(v)<=len(visible):
            p=visible[int(v)-1]
            if p.is_dir():folder=p;page=0
            else:return p
        else:print("Invalid choice.")

def pick(*,directory=False):
    while True:
        raw=ask(("Folder" if directory else "Input file")+" path (F=browse, 0=back)","f")
        if raw.casefold()=="f":
            return browse(directory=directory)
        if raw=="0":return None
        p=clean_path(raw)
        if (p.is_dir() if directory else p.is_file() and is_supported(p)):
            return p
        print("Path is missing or unsupported.")

def choose_output(src:Path,directory=False):
    default=src.with_name(src.name+"_unicode") if directory else src.with_name(src.stem+"_unicode"+src.suffix)
    while True:
        value=ask("Output folder" if directory else "Output file",str(default))
        if value=="0":return None
        path=clean_path(value)
        if path==src or path.exists():
            print("Choose a new location; existing files/folders are not overwritten here.");continue
        if not directory and path.suffix.lower()!=src.suffix.lower():
            print("Use the same extension as the input file.");continue
        return path

def show_report(rep):
    print(json.dumps(rep,ensure_ascii=False,indent=2))

def maybe_report(rep):
    if yes("Save a JSON report?",False):
        name=ask("New report path")
        if name:save_report(str(clean_path(name)),rep)

def guided():
    while True:
        action=choose("Guided mode",{
            "1":"Convert a file (preview first)",
            "2":"Detect and verify a file",
            "3":"Preview / dry-run a file",
            "4":"Batch conversion (folder)",
            "5":"Convert pasted text",
            "6":"Local REST API information",
            "7":"About / privacy",
            "0":"Back",
        },"1")
        if action=="0":return
        try:
            if action in ("1","2","3"):
                src=pick()
                if not src:continue
                if action=="2":
                    report=verify_file(str(src));show_report(report);maybe_report(report);continue
                report=preview_file(str(src),show_text=yes("Show short before/after samples?",False))
                show_report(report);maybe_report(report)
                if action=="3":continue
                if report["changed_units"]==0:
                    print("Nothing to convert automatically; original file unchanged.");continue
                display_notice()
                if src.suffix.lower() not in {".txt",".text",".log",".md",".rst",".asc",".docx",".xlsx",".xlsm",".odt"}:
                    print("Structured/source files may contain keys or program code. Review preview carefully; conversion treats text literally.")
                    if not yes("Continue with raw text conversion?",False):continue
                if not yes("Convert this file into a separate output?",True):continue
                dest=choose_output(src)
                if not dest:continue
                dest.parent.mkdir(parents=True,exist_ok=True)
                convert_file(input_path=str(src),output_path=str(dest))
                print(f"Saved: {dest}")
            elif action=="4":
                src=pick(directory=True)
                if not src:continue
                recursive=yes("Include subfolders?",True)
                report=batch_convert(str(src),recursive=recursive,dry_run=True)
                print(f'{report["converted"]} would convert, {report["unchanged"]} unchanged, {report["skipped"]} skipped, {report["failed"]} failed.')
                for x in report["files"]:print(x["status"].upper()+": "+x["path"]+" — "+x.get("message",x.get("reason","")))
                maybe_report(report)
                display_notice()
                if not yes("Proceed with batch conversion?",False):continue
                dest=choose_output(src,directory=True)
                if not dest:continue
                report=batch_convert(str(src),str(dest),recursive=recursive)
                show_report(report);maybe_report(report)
            elif action=="5":
                text=ask("Paste a line of Burmese text")
                if not text:continue
                print("Detected:",detect_encoding(text))
                display_notice()
                print("Converted text:",zg_to_unicode(text))
            elif action=="6":
                print('Install: pip install "paraencoder[all]"\nStart: para serve --port 8000\nDocs: http://127.0.0.1:8000/docs')
            elif action=="7":
                banner()
                print(NOTICE+
                      "\nOther Myanmar-script languages are not fully supported.\nIssues: https://github.com/laiteichozah/ParaEncoder/issues")
        except (OSError,ValueError,TypeError,ImportError,UnicodeError) as exc:
            print(f"Error: {exc}\nYour input was not intentionally overwritten.")

def command_mode():
    from para.cli import main
    print("Enter ParaEncoder arguments (for example: verify --input file.po). No shell commands are executed.")
    while True:
        raw=ask("para (0=back)")
        if raw=="0":return
        if not raw:continue
        try:
            argv=shlex.split(raw)
            if argv and argv[0]=="para":argv=argv[1:]
            if not argv or argv==["--interactive"]:
                print("Enter a subcommand such as detect, convert, verify, preview, batch or serve.");continue
            main(argv)
        except SystemExit as exc:
            if exc.code not in (None,0):print("Command finished with error.")
        except ValueError as exc:print(f"Invalid command: {exc}")

def interactive_main():
    banner()
    print("For Burmese only; uncertain ethnic-language Unicode is preserved for manual review.")
    display_notice(file=sys.stdout)
    try:
        while True:
            mode=choose("Choose usage mode",{"1":"Command-line mode","2":"Guided interactive mode","0":"Quit"},"2")
            if mode=="0":return 0
            if mode=="1":command_mode()
            else:guided()
    except (QuitMenu,KeyboardInterrupt,EOFError):
        print("\nGoodbye!")
        return 0
