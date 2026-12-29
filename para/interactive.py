"""Beginner-friendly guided menu for ParaEncoder (no shell execution)."""
from __future__ import annotations
import shlex
import sys
from zipfile import BadZipFile
from pathlib import Path
from para import __version__
from para.batch import batch_convert,preview_file,save_report
from para.convert import zg_to_unicode
from para.detect import detect_encoding
from para.handlers import is_supported,get_handler,is_verifiable
from para.io import convert_file, output_file_path
from para.privacy import display_notice
from para.verify import verify_file
from para.quality import quality_check
from para.review import review_file
from para import history
from para.branding import banner, terminal_link, API_DOCS, resource_text
from para.terminal_ui import style, safe_text, heading, note, menu, language_scope, guided_help, command_help, format_report
from para.dependencies import show_dependencies, install_group, GROUPS
from para.progress import ProgressDisplay

class QuitMenu(Exception):
    pass

def ask(prompt: str, default: str="", *, show_default=True) -> str:
    while True:
        answer=input(style(prompt,"label")+(f" [{safe_text(default)}]" if default and show_default else "")+": ").strip()
        if answer.casefold() in ("q","quit","exit"):
            note("Quit","Exit ParaEncoder? Your current input and completed outputs will be kept.","warning")
            if input(style("Quit ParaEncoder? [y/N]","label")+": ").strip().casefold() in ("y","yes"):
                raise QuitMenu()
            note("Continue","Quit cancelled.")
            continue
        return answer or default

def choose(prompt,options,default="",*,default_label="[recommended]"):
    while True:
        menu(prompt,options,default,default_label=default_label)
        answer=ask("Choose",default).lower()
        if answer in options:return answer
        print(style("Invalid choice.","warning"))

def yes(prompt,default=False):
    return ask(prompt+" [Y/n]" if default else prompt+" [y/N]","y" if default else "n",show_default=False).lower() in ("y","yes")

def choose_conversion_mode():
    """Select force for confirmed legacy files only; no headless defaults change."""
    note("Important","Force Zawgyi bypasses automatic detection. Only use it for confirmed full Zawgyi Burmese. Choose Auto for uncertain, mixed, Unicode, or ethnic-language text; Force can corrupt valid text.","warning")
    action=choose("Conversion mode",{
        "1":"Force Zawgyi (confirmed full Zawgyi Burmese only)",
        "2":"Auto (preserve uncertain and Unicode text)",
        "0":"Back",
    },"1",default_label="[default; confirmed Zawgyi only]")
    if action=="0":return None
    force=action=="1"
    note("Selected mode","Force Zawgyi" if force else "Auto")
    return force


def clean_path(value, *, resolve=True, sibling_of=None):
    value=value.strip()
    if len(value)>=2 and value[0]==value[-1] and value[0] in ("'",'"'):value=value[1:-1]
    path=Path(value).expanduser()
    if sibling_of is not None and not path.is_absolute() and path.parent == Path("."):
        path=sibling_of.parent/path
    return path.resolve() if resolve else path.absolute()

def initial_folder():
    downloads=Path.home()/"storage"/"downloads"
    return downloads.resolve() if downloads.is_dir() else Path.cwd()

def browse(*,directory=False,verify_only_ok=False):
    supports=is_verifiable if verify_only_ok else is_supported
    folder=initial_folder()
    page=0
    while True:
        try:
            entries=sorted((p for p in folder.iterdir() if not p.is_symlink() and
                            (p.is_dir() or (not directory and p.is_file() and supports(p)))),
                           key=lambda p:(not p.is_dir(),p.name.casefold()))
        except OSError as exc:
            print(f"Unable to open {folder}: {exc}")
            folder=folder.parent;page=0;continue
        pages=max(1,(len(entries)+19)//20);page=min(page,pages-1)
        heading("File browser")
        note("Folder",folder)
        note("Page",f"{page+1}/{pages}")
        visible=entries[page*20:(page+1)*20]
        for i,p in enumerate(visible,1):
            print("  "+style(f"{i:>2}","number")+"  "+style(p.name+("/" if p.is_dir() else ""),"title" if p.is_dir() else "label"))
        note("Navigation","U=parent  N=next  P=previous  D=Downloads  H=Home  G=go to path  0=back  Q=quit")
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
            elif not directory and cand.is_file() and supports(cand):return cand
            else:print("Invalid or unsupported path.")
        elif v.isdigit() and 1<=int(v)<=len(visible):
            p=visible[int(v)-1]
            if p.is_dir():folder=p;page=0
            else:return p
        else:print("Invalid choice.")

def pick(*,directory=False,verify_only_ok=False):
    supports=is_verifiable if verify_only_ok else is_supported
    while True:
        raw=ask(("Folder" if directory else "Input file")+" path (F=browse, 0=back, Q=quit)","f")
        if raw.casefold()=="f":
            return browse(directory=directory,verify_only_ok=verify_only_ok)
        if raw=="0":return None
        p=clean_path(raw)
        if (p.is_dir() if directory else p.is_file() and supports(p)):
            return p
        print("Path is missing or unsupported.")

def choose_output(src:Path,directory=False):
    default=src.with_name(src.name+"_unicode") if directory else src.with_name(src.stem+"_unicode"+src.suffix)
    while True:
        value=ask("Output folder" if directory else "Output file",str(default))
        if value=="0":return None
        path=clean_path(value,resolve=directory,sibling_of=None if directory else src)
        if not directory:
            try:
                path=output_file_path(src,path)
            except ValueError as exc:
                print(exc);continue
        if path.resolve()==src.resolve() or path.is_symlink():
            print("Choose a separate output path to protect the original file.");continue
        if directory:
            if path.exists():
                print("Choose a new output folder; existing folders are not overwritten.");continue
            return path, False
        if path.suffix.lower()!=src.suffix.lower():
            print("Use the same extension as the input file.");continue
        if path.is_dir():
            print("Choose an output filename, not a directory.");continue
        if path.exists():
            if not yes(f"Output already exists: {path}. Overwrite?",False):
                continue
            return path, True
        return path, False

def show_report(rep):
    format_report(rep)
    if rep.get("myanmar_font"):note("Myanmar font",rep["myanmar_font"])
    if rep.get("font_warning"):note("Font notice",rep["font_warning"],"warning")

def maybe_report(rep):
    if yes("Save a JSON report?",False):
        name=ask("New report path")
        if name:save_report(str(clean_path(name)),rep)

def about():
    heading("About ParaEncoder")
    note("Version",__version__)
    note("Developed by","Laitei")
    print(resource_text())
    language_scope()
    display_notice(file=sys.stdout)


def dependency_menu():
    while True:
        show_dependencies(detailed=True)
        options={str(i):"Install " + GROUPS[group][0] for i,group in enumerate(GROUPS,1)}
        options["0"]="Back"
        action=choose("Dependency setup",options)
        if action=="0":return
        install_group(list(GROUPS)[int(action)-1],yes)


def history_menu():
    while True:
        enabled=history.enabled()
        note('History','Enabled (local filenames and status only)' if enabled else 'Disabled (default)')
        action=choose('Local conversion history',{'1':'View recent entries','2':'Enable','3':'Disable','4':'Clear history','0':'Back'})
        if action=='0':return
        if action=='1':
            for item in history.records():note(item['time'],item['source']+' → '+item['output']+' | '+item['quality'])
            if not history.records():note('History','No entries.')
        elif action=='2':
            if yes('Store local filenames, timestamps and quality status?',False):history.set_enabled(True)
        elif action=='3':history.set_enabled(False)
        elif action=='4' and yes('Clear local conversion history?',False):history.clear()


def save_history(source,dest,status):
    try:history.record(source,dest,status)
    except (OSError,history.sqlite3.Error) as exc:note('History unavailable',exc,'warning')


def show_review(report):
    heading('Manual review report')
    note('Status',report['status'],'good' if report['status']=='ok' else 'warning')
    note('Findings',report['finding_count'])
    for item in report['findings']:
        note(item['label'],item['location']+' — '+item['reason'],'warning')
        if item.get('text'):note('Excerpt',item['text'])
    if report.get('truncated'):note('Notice','Only the first 500 findings are listed; totals cover all checked runs.','warning')
    if report.get('error'):note('Error',report['error'],'warning')
    note('Scope',report['scope'])
    note('Limit',report['limitation'])


def show_quality(report):
    heading('Unicode quality check')
    note('Status',report['status'],'good' if report['status'] in ('no_myanmar','no_detected_zawgyi') else 'warning')
    for label,key in [('Zawgyi-like runs','zawgyi_runs'),('Unicode runs','unicode_runs'),('Uncertain runs','unknown_runs'),('Syntax','syntax')]:note(label,report[key])
    note('Result',report['message'])
    note('Limit',report['limitation'])
    if report.get('review'):show_review(report['review'])


def font_menu():
    from para.fonts import discover_fonts, resolve_font, save_font, PREFERRED_MYANMAR
    inv=discover_fonts();plan=resolve_font()
    heading("Unicode Myanmar font")
    note("Selected",plan.myanmar+" ("+plan.source+")")
    if plan.warning:note("Font notice",plan.warning,"warning")
    note("Privacy","Local font inventory only; no automatic downloads or font installation.")
    choices={"1":"Automatic (prefer installed Pyidaungsu)","2":"Choose and save an installed font","0":"Back"}
    action=choose("Font settings",choices,"0")
    if action=="1":
        if yes("Restore the automatic font preference?",False):
            save_font(None);note("Selected",resolve_font().myanmar,"good")
    elif action=="2":
        names=inv.myanmar if inv.myanmar is not None else tuple(n for n in inv.families if n.casefold() in {x.casefold() for x in PREFERRED_MYANMAR})
        if names:
            for name in names[:40]:note("Installed",name)
        else:note("Inventory","Myanmar glyph coverage unavailable; type the verified local family name.","warning")
        name=ask("Enter installed Unicode Myanmar font family")
        if name:
            chosen=resolve_font(name,strict=True)
            if chosen.warning:note("Font notice",chosen.warning,"warning")
            if yes("Save this device-local preference?",False):
                save_font(chosen.myanmar);note("Selected",chosen.myanmar,"good")


def guided():
    heading("Guided interactive mode")
    note("Guide","Choose a numbered action. Press F to browse files when prompted, or 0 to return.")
    note("Help","Choose 8 for the step-by-step guide.")
    while True:
        action=choose("Guided mode",{
            "1":"Convert a file (preview first)",
            "2":"Detect and verify a file",
            "3":"Preview / dry-run a file",
            "4":"Batch conversion (folder)",
            "5":"Convert pasted text",
            "6":"Local REST API information",
            "7":"About / privacy",
            "8":"Help / guided instructions",
            "9":"Dependency status / setup",
            "10":"Unicode quality check",
            "11":"Local conversion history",
            "12":"Manual review report",
            "13":"Unicode Myanmar font settings",
            "0":"Back",
        },"1")
        if action=="0":return
        try:
            if action in ("1","2","3"):
                src=pick(verify_only_ok=action=="2")
                if not src:continue
                if action=="2":
                    with ProgressDisplay("Verification") as progress:
                        progress.phase("Analyzing file")
                        report=verify_file(str(src))
                    show_report(report);maybe_report(report);continue
                force=choose_conversion_mode()
                if force is None:continue
                show_text=yes("Show short before/after samples?",False)
                with ProgressDisplay("Preview") as progress:
                    report=preview_file(str(src),force=force,show_text=show_text,progress=progress.phase)
                show_report(report);maybe_report(report)
                if action=="3":continue
                if report["changed_units"]==0:
                    note("Result","Nothing to convert in the selected mode; original file unchanged.","good");continue
                display_notice()
                if src.suffix.lower() not in {".txt",".text",".log",".md",".rst",".asc",".docx",".xlsx",".xlsm",".odt",".pptx"}:
                    print("Structured/source files may contain keys or program code. Review preview carefully; conversion treats text literally.")
                    if not yes("Continue with raw text conversion?",False):continue
                if not yes("Convert this file into a separate output?",True):continue
                selected=choose_output(src)
                if not selected:continue
                dest, overwrite=selected
                dest.parent.mkdir(parents=True,exist_ok=True)
                with ProgressDisplay("Conversion") as progress:
                    convert_file(input_path=str(src),output_path=str(dest),assume_zawgyi=force,overwrite=overwrite,progress=progress.phase)
                    progress.phase("Checking Unicode quality")
                    quality=quality_check(str(dest))
                heading("Conversion complete")
                note("Saved",dest,"good")
                show_quality(quality);save_history(src,dest,quality["status"])
            elif action=="4":
                src=pick(directory=True)
                if not src:continue
                recursive=yes("Include subfolders?",True)
                with ProgressDisplay("Batch preview") as progress:
                    report=batch_convert(str(src),recursive=recursive,dry_run=True,progress=progress.batch)
                show_report(report)
                maybe_report(report)
                display_notice()
                if not yes("Proceed with batch conversion?",False):continue
                selected=choose_output(src,directory=True)
                if not selected:continue
                dest, _=selected
                with ProgressDisplay("Batch") as progress:
                    report=batch_convert(str(src),str(dest),recursive=recursive,progress=progress.batch)
                try:history.record_batch(report)
                except (OSError,history.sqlite3.Error) as exc:note("History unavailable",exc,"warning")
                show_report(report);maybe_report(report)
            elif action=="5":
                text=ask("Paste a line of Burmese text")
                if not text:continue
                note("Detected",detect_encoding(text))
                force=choose_conversion_mode()
                if force is None:continue
                display_notice()
                with ProgressDisplay("Conversion") as progress:
                    progress.phase("Converting pasted text")
                    converted=zg_to_unicode(text,force=force)
                note("Converted text",converted,"good")
            elif action=="6":
                heading("Local REST API")
                note("Install",'pip install "paraencoder[api]"')
                note("Start","para serve --port 8000")
                print(terminal_link("Local API docs (after starting)","http://127.0.0.1:8000/docs"))
                print(terminal_link("REST / Python API guide",API_DOCS))
            elif action=="7":
                about()
            elif action=="8":
                guided_help()
            elif action=="9":
                dependency_menu()
            elif action=="10":
                src=pick(verify_only_ok=True)
                if src:
                    with ProgressDisplay("Quality check") as progress:
                        progress.phase("Analyzing file")
                        report=quality_check(str(src))
                    show_quality(report);maybe_report(report)
            elif action=="11":
                history_menu()
            elif action=="13":
                font_menu()
            elif action=="12":
                src=pick(verify_only_ok=True)
                if src:
                    show_text=yes("Include text excerpts in review report?",False)
                    with ProgressDisplay("Manual review") as progress:
                        progress.phase("Analyzing file")
                        report=review_file(str(src),show_text=show_text)
                    show_review(report);maybe_report(report)
        except (OSError,ValueError,TypeError,ImportError,UnicodeError,BadZipFile,history.sqlite3.Error) as exc:
            note("Error",exc,"error")
            note("Safety","Your input was not intentionally overwritten.")

def command_mode():
    from para.cli import main
    command_help()
    while True:
        raw=ask("para (back=menu, Q=quit)")
        if raw.casefold() in ("0","back"):return
        if not raw:continue
        try:
            argv=shlex.split(raw)
            if argv and argv[0]=="para":argv=argv[1:]
            if argv==["about"]:
                about();continue
            if argv in (["deps"],["dependencies"]):
                show_dependencies(detailed=True);continue
            if argv and argv[0]=="install":
                install_group(argv[1] if len(argv)==2 else "",yes);continue
            if argv and argv[0].casefold()=="help":
                argv=argv[1:]+["--help"]
            if not argv or argv==["--interactive"]:
                print("Enter a subcommand such as detect, convert, verify, preview, batch or serve.");continue
            main(argv)
        except SystemExit as exc:
            if exc.code not in (None,0):print("Command finished with error.")
        except ValueError as exc:print(f"Invalid command: {exc}")

def interactive_main():
    banner()
    language_scope()
    display_notice(file=sys.stdout)
    show_dependencies()
    try:
        while True:
            mode=choose("Choose usage mode",{"1":"Command-line mode","2":"Guided interactive mode","g":"Desktop GUI (Windows/Linux)","3":"Dependency status / setup","0":"Quit"},"2")
            if mode=="0":return 0
            if mode=="1":command_mode()
            elif mode=="g":
                from para.gui import launch
                launch()
            elif mode=="3":dependency_menu()
            else:guided()
    except (QuitMenu,KeyboardInterrupt,EOFError):
        print("\nGoodbye!")
        return 0
