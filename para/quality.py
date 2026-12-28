"""Read-only output quality check. No assumption of perfect conversion."""
from __future__ import annotations
from para.verify import verify_file
from para.review import review_file


def quality_check(path: str) -> dict:
    report=verify_file(path)
    # No sample text is retained or returned. Counts are run counts, not words.
    z,u,unknown=(report.get(key,0) for key in ('zawgyi_runs','unicode_runs','unknown_runs'))
    syntax=report.get('syntax','not_checked')
    if not report.get('supported') or syntax=='failed':
        status='failed';message='Verification failed; output could not be safely checked.'
    elif z:
        status='review_required';message='Zawgyi-like text remains; review before using this file.'
    elif unknown:
        status='review_required';message='Uncertain Myanmar-script text remains; review manually (it may be valid ethnic-language text).'
    elif syntax in ('unavailable','not_checked'):
        status='review_required';message='No confidently detected Zawgyi remains, but format syntax was not fully checked.'
    elif not u:
        status='no_myanmar';message='No Myanmar text found in checked content.'
    else:
        status='no_detected_zawgyi';message='No confidently detected Zawgyi remains in checked content.'
    result={'path':report.get('path',path),'status':status,'syntax':syntax,'format':report.get('format'),'scope':report.get('scope'),
            'zawgyi_runs':z,'unicode_runs':u,'unknown_runs':unknown,'message':message,
            'warnings':report.get('warnings',[]),'limitation':'Rule-based detection cannot certify text accuracy, completeness, visual layout, or unexamined content.'}

    if z or unknown:
        locations=review_file(path)
        result["review"]=locations
    return result
