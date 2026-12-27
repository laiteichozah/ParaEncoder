"""Privacy disclosure shared by CLI and local HTTP API."""
NOTICE = (
    "Privacy: ParaEncoder makes no telemetry or network requests during local conversion. "
    "Third-party online services using ParaEncoder may collect or log your input. "
    "For confidential Office documents, install ParaEncoder locally (pip install paraencoder[office]) instead of uploading files to a website or server."
)


def display_notice(file=None):
    """Red on a real color-capable terminal; plain text for pipes and logs."""
    import os
    import sys
    stream=file if file is not None else sys.stderr
    color=stream.isatty() and not os.environ.get("NO_COLOR") and os.environ.get("TERM")!="dumb"
    print(("\033[1;31m"+NOTICE+"\033[0m") if color else NOTICE,file=stream)
