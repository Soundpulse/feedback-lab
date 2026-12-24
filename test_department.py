import unittest
from department import resolve, shortlist


class Policy(unittest.TestCase):
    paths = {'C1': ('Dining', 'Cafe', 'Service', 'Staff'),
             'R2': ('Lodging', 'Rooms', 'Condition', 'Cleanliness')}
    review = 'The waiter was lovely but the bed was dirty.'

    def decide(self, pid: str | None='R2', owner: str | None='Cafe', confirmed=None, offered=None, quote='bed was dirty'):
        issue = dict(issue_id='b', sentiment='negative', path_id=pid, evidence=quote)
        return resolve(self.review, owner, issue, self.paths,
                       self.paths if offered is None else offered, confirmed_owner=confirmed)

    def test_mixed(self):
        initial = shortlist(self.paths, 'Cafe')
        self.assertEqual(set(initial), {'C1'})
        first = dict(issue_id='a', sentiment='positive', path_id='C1', evidence='waiter was lovely')
        self.assertEqual(resolve(self.review, 'Cafe', first, self.paths, initial)['action'], 'keep')
        self.assertIsNone(self.decide(offered=initial, confirmed='Rooms')['path_id'])
        self.assertIsNone(self.decide()['path_id'])
        second = self.decide(confirmed='Rooms')
        self.assertEqual(second['action'], 'override')
        self.assertEqual(second['area'], 'Lodging')
        self.assertEqual(second['supplied_department'], 'Cafe')

    def test_missing_and_invalid(self):
        self.assertEqual(self.decide(owner=None, confirmed='Rooms')['action'], 'assign')
        for row in (self.decide(owner=None), self.decide('fake'), self.decide(None),
                    self.decide(confirmed='Rooms', quote='invented')):
            self.assertEqual(row['status'], 'needs_review')
            self.assertIsNone(row['path_id'])
