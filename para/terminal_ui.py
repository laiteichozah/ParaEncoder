"""Small, dependency-free presentation helpers for interactive mode only."""
from __future__ import annotations
import os
import shutil
import sys
import textwrap

COLORS = {'title':'1;36','number':'1;36','good':'1;32','warning':'1;33','error':'1;31','muted':'2','label':'1'}

def safe_text(value):
    return ''.join(c if c.isprintable() else f'\\u{ord(c):04x}' for c in str(value))

def color_enabled(stream=None):
    stream = sys.stdout if stream is None else stream
    return stream.isatty() and not os.environ.get('NO_COLOR') and os.environ.get('TERM') != 'dumb'

def style(value, kind='label'):
    text=safe_text(value)
    return f'\033[{COLORS[kind]}m{text}\033[0m' if color_enabled() else text

def width():
    return min(78,max(20,shutil.get_terminal_size((78,24)).columns))

def heading(title):
    title=safe_text(title)
    line='[ '+title+' ]'
    if len(line)<width():line+=' '+('─' * max(0,width()-len(line)-1))
    print('\n'+style(line,'title'))

def note(label, value, kind='label'):
    label=safe_text(label); value=safe_text(value)
    prefix='  '+label+': '
    if len(prefix)>=width()-10:
        print('  '+style(label+':',kind))
        prefix='    '
        label=''
    lines=textwrap.wrap(value,width=max(10,width()-len(prefix)),break_long_words=True,break_on_hyphens=False) or ['']
    print(('  '+style(label+':',kind)+' ' if label else prefix)+lines[0])
    for line in lines[1:]:print(' '*len(prefix)+line)

def menu(title, options, default='', *, default_label='[recommended]'):
    heading(title)
    for number,label in options.items():
        mark='  '+style(f'{number:>2}', 'number' if number!='0' else 'muted')+'  '
        suffix='  '+style(default_label,'good' if default_label=='[recommended]' else 'warning') if number==default else ''
        print(mark+safe_text(label)+suffix)
    print("  "+style(" Q","warning")+"  Quit ParaEncoder (confirmation required)")
    print()

def language_scope():
    heading('Guide notes')
    note('Language','Burmese Zawgyi → Unicode only.')
    note('Manual review','Auto preserves uncertain Shan, Mon, Karen and other Myanmar-script text; Force is only for confirmed full Zawgyi Burmese.','warning')
    note('Safe output','The original input is protected; existing output requires confirmation.')

def guided_help():
    heading('Guided mode | Help')
    note('1','Choose an input file, preview the proposed changes, then choose a separate output.')
    note('2','Detect and verify encoding and supported file syntax without changing the file.')
    note('3','Preview conversion only. Optional before/after samples and JSON reports.')
    note('4','Preview or convert a folder. Existing output files are skipped.')
    note('5','Paste a Burmese text line to detect and convert it.')
    note('Conversion mode','Files, previews and pasted text offer Force Zawgyi (default; confirmed full Zawgyi Burmese only) or Auto (for uncertain, mixed, Unicode or ethnic-language text). Force can corrupt valid text. Batch uses Auto.','warning')
    note('6','Find instructions and the local REST API guide.')
    note('7','View project credits, links, language scope and privacy.')
    note('8','Show this help.')
    note('9','Check optional dependencies and install only if you choose.')
    note('10','Check converted output for remaining Zawgyi and ambiguity.')
    note('11','View, enable, disable or clear local conversion history.')
    note('12','Locate remaining Zawgyi or ambiguous script for manual review.')
    note('13','Choose the local Unicode Myanmar font preference for Office files.')
    note('F / 0','Browse files or return to the previous menu.')
    note('Q','Quit from any interactive prompt; confirm Yes or press Enter to stay.')
    note('Output name','The input extension is inherited when omitted. Overwrite defaults to No.')

def command_help():
    heading('Command-line mode')
    note('Guide','Enter ParaEncoder arguments only; no shell commands are executed.')
    heading('Quick commands')
    for cmd,summary in (
        ('help / --help','Full command list'),('detect --input file.docx','Detect encoding'),
        ('preview --input file.docx','Preview changes'),('convert --input file.docx --output result','Convert; .docx is added automatically'),
        ('verify --input locale.po','Check localization file'),('quality --input result.docx','Check output Unicode quality'),('review --input result.docx','Locate text needing review'),('history','Local opt-in history'),('batch --input ./docs --dry-run','Preview a folder'),
        ('serve --port 8000','Local REST API'),('about','Version, credits, links and privacy'),('deps','Local dependency status'),('install office','Install a chosen group, with confirmation'),('back','Back to usage modes'),('Q','Quit with Yes/No confirmation')):
        print('  '+style(cmd,'number'));print('    '+summary)

def format_report(rep):
    """Human-readable guided report; JSON export stays unchanged."""
    heading('Batch result' if 'files' in rep else 'File inspection')
    fields=(('path','File'),('input','Input'),('output','Output'),('format','Format'),('extension','Extension'),('scope','Scope'),('supported','Supported'),('dry_run','Dry run'),('syntax','Syntax'),('units','Text units'),('changed_units','Proposed changes'),('zawgyi_runs','Zawgyi runs'),('unicode_runs','Unicode runs'),('unknown_runs','Manual-review runs'),('converted','Converted'),('unchanged','Unchanged'),('skipped','Skipped'),('failed','Failed'))
    for key,label in fields:
        if key in rep and rep[key] is not None:
            value=rep[key]
            kind=('warning' if value else 'good') if key in ('unknown_runs','failed','skipped') else ('good' if key in ('converted','unicode_runs') else 'label')
            if key=='syntax':kind='good' if value=='passed' else ('error' if value=='failed' else 'warning')
            note(label,str(value).capitalize() if isinstance(value,bool) else value,kind)
    if rep.get('message'):note('Result',rep['message'],'warning' if rep.get('unknown_runs') or rep.get('syntax')=='failed' else 'good')
    for warning in rep.get('warnings',[]):note('Notice',warning,'warning')
    for index,sample in enumerate(rep.get('samples',[]),1):
        heading('Sample '+str(index));note('Before',sample.get('before',''));note('After',sample.get('after',''),'good')
    if 'files' in rep:
        heading('Files')
        for item in rep['files']:
            status=str(item.get('status','unknown')).upper()
            kind='good' if status in ('CONVERTED','UNCHANGED') else ('error' if status=='FAILED' else 'warning')
            note(status,item.get('path',''),kind)
            if item.get('reason') or item.get('message'):note('Details',item.get('reason') or item['message'])
            if item.get('quality'):
                quality=item['quality'];note('Quality',quality['message'],'good' if quality['status'] in ('no_myanmar','no_detected_zawgyi') else 'warning')
                review=quality.get('review',{})
                if review.get('finding_count'):
                    note('Manual review',str(review['finding_count'])+' findings; first five shown (save JSON for full list).','warning')
                    for finding in review['findings'][:5]:note(finding['label'],finding['location'],'warning')
