"""Optional preprocessing. Use only verified source to owner mappings."""
import re

GENERIC = {'good':'positive','great':'positive','excellent':'positive',
           'very good':'positive','bad':'negative','poor':'negative',
           '好':'positive','很好':'positive','唔錯':'positive','差':'negative'}

def route(text, source_id, question_id, verified):
    key = re.sub(r"[.!?,。！？,，]+$", "", text.strip().casefold()).strip()
    if key not in GENERIC:
        return {'action':'classify_with_context','source':source_id,'question':question_id}
    owners = set(verified.get((source_id, question_id), ()))
    return dict(action='skip_retrieval', sentiment=GENERIC[key],
                department=next(iter(owners)) if len(owners)==1 else None,
                attribution='verified_context' if len(owners)==1 else 'unassigned',
                subcategory=None)

if __name__ == '__main__':
    rules = {('desk','checkin'):['front_office'], ('cafe','service'):['dining'],
             ('lobby','overall'):['front_office','concierge']}
    assert route('Good!', 'desk','checkin',rules)['department']=='front_office'
    assert route('Good!', 'cafe','service',rules)['department']=='dining'
    assert route('Good!', 'lobby','overall',rules)['department'] is None
    assert route('Good!', None,None,rules)['department'] is None
    assert route('Good breakfast', 'desk','checkin',rules)['action']=='classify_with_context'
    print('Source routing checks passed')
