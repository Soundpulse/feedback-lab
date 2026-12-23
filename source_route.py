"""Free text with optional visit metadata. Visits do not establish ownership."""
import re

GENERIC = {'good':'positive','great':'positive','excellent':'positive',
           'very good':'positive','bad':'negative','poor':'negative',
           '好':'positive','很好':'positive','唔錯':'positive','差':'negative'}

def route(text, visits):
    """visits maps activity names to a venue string, list of strings or null."""
    context = {}
    for activity, values in (visits or {}).items():
        if isinstance(values, str):
            values = [values]
        venues = [v.strip() for v in values or [] if v and v.strip()]
        if venues:
            context[activity] = venues
    key = re.sub(r"[.!?,。！？，]+$", "", (text or '').strip().casefold()).strip()
    if not key:
        return {'action': 'no_feedback'}
    if key not in GENERIC:
        return {'action': 'classify_with_context', 'visits': context}
    return dict(action='skip_retrieval', sentiment=GENERIC[key], visits=context,
                department=None, attribution='unassigned', subcategory=None)

if __name__ == '__main__':
    one = {'stay': '', 'dining': 'Cafe A', 'gaming': None}
    many = dict(one, stay='Hotel B', gaming=['Hall C'])
    for row in [None, {}, one, many]:
        result = route('Good!', row)
        assert result['department'] is None and result['sentiment'] == 'positive'
    assert route('Good', one)['visits'] == {'dining': ['Cafe A']}
    assert route('Good breakfast', many)['action'] == 'classify_with_context'
    assert route('', many)['action'] == 'no_feedback'
    print('Visit context checks passed')
