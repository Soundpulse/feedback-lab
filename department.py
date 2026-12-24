"""Validate a single proposed path against a trusted, versioned dictionary."""


def shortlist(paths, supplied):
    return {pid: row for pid, row in paths.items() if supplied and row[1] == supplied}


def resolve(review, supplied, issue, paths, offered, *, confirmed_owner=None):
    """Use trusted caller confirmation, never a model supplied approval flag."""
    pid = issue.get('path_id')
    quote = issue.get('evidence')
    result = dict(issue_id=issue['issue_id'], sentiment=issue['sentiment'],
                  supplied_department=supplied, department=supplied,
                  status='needs_review', action='defer', path_id=None)
    if pid is None or pid not in offered or pid not in paths:
        return dict(result, reason_code='missing_or_unoffered_path')
    area, owner, category, subcategory = paths[pid]
    if not isinstance(quote, str) or not quote.strip() or quote not in review:
        return dict(result, reason_code='invalid_evidence')
    if not owner or (owner != supplied and confirmed_owner != owner):
        return dict(result, reason_code='unconfirmed_owner')
    action = 'keep' if owner == supplied else ('override' if supplied else 'assign')
    return dict(result, status='accepted', action=action, path_id=pid,
                area=area, department=owner, category=category,
                subcategory=subcategory, reason_code=action)
