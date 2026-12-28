"""Privacy disclosure shared by CLI and local HTTP API."""
NOTICE = (
    "Privacy: ParaEncoder makes no telemetry or network requests during local conversion. "
    "Third-party online services using ParaEncoder may collect or log your input. "
    "For confidential Office documents, install ParaEncoder locally (pip install paraencoder[office]) instead of uploading files to a website or server."
)


def display_notice(file=None):
    """Frame the notice on a terminal; use plain text for pipes and logs."""
    import os
    import shutil
    import sys
    import textwrap
    stream=file if file is not None else sys.stderr
    if not stream.isatty():
        print(NOTICE,file=stream)
        return
    color=not os.environ.get("NO_COLOR") and os.environ.get("TERM")!="dumb"
    try:
        width=os.get_terminal_size(stream.fileno()).columns
    except (OSError, ValueError, AttributeError):
        width=shutil.get_terminal_size((80,24)).columns
    if width < 24:
        print(NOTICE,file=stream)
        return
    width=min(width, 80)
    def border(value):
        return "\033[1;31m"+value+"\033[0m" if color else value
    label=" PRIVACY NOTICE "
    print(border("+"+label+"-"*(width-2-len(label))+"+"),file=stream)
    for index,message in enumerate(("ParaEncoder makes no telemetry or network requests during local conversion.","Third-party online services using ParaEncoder may collect or log your input.","For confidential Office documents, install ParaEncoder locally (pip install paraencoder[office]) instead of uploading files to a website or server.")):
        if index:
            print(border("|")+" "*(width-2)+border("|"),file=stream)
        for line in textwrap.wrap(message,width=width-4,break_long_words=True,break_on_hyphens=False):
            print(border("|")+" "+line.ljust(width-4)+" "+border("|"),file=stream)
    print(border("+"+"-"*(width-2)+"+"),file=stream)
