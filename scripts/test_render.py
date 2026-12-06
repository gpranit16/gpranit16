import datetime as dt
import unittest
from unittest.mock import patch
import io,json
from render import streaks,fetch

class CardTests(unittest.TestCase):
    def series(self,counts):
        today=dt.date(2026,12,7)
        return [{'date':(today-dt.timedelta(days=len(counts)-1-i)).isoformat(),'contributionCount':v} for i,v in enumerate(counts)]
    def test_open_today_keeps_yesterdays_streak(self):
        self.assertEqual(streaks(self.series([1,2,0]),dt.date(2026,12,7)),(2,2))
    def test_missing_yesterday_breaks_current_streak(self):
        self.assertEqual(streaks(self.series([1,0,0]),dt.date(2026,12,7)),(0,1))
    def test_empty(self):
        self.assertEqual(streaks([],dt.date(2026,12,7)),(0,0))
    def test_missing_calendar_date_breaks_streak(self):
        self.assertEqual(streaks([{'date':'2026-12-05','contributionCount':1},{'date':'2026-12-07','contributionCount':1}],dt.date(2026,12,7)),(1,1))
    def test_star_pagination_excludes_forks(self):
        def response(nodes,has_next):
            return io.BytesIO(json.dumps({'data':{'user':{'repositories':{'totalCount':3,'nodes':nodes,'pageInfo':{'hasNextPage':has_next,'endCursor':'next'}}}}}).encode())
        pages=[response([{'stargazerCount':3,'isFork':False},{'stargazerCount':100,'isFork':True}],True),response([{'stargazerCount':7,'isFork':False}],False)]
        with patch('urllib.request.urlopen',side_effect=pages):
            self.assertEqual(fetch('test','dummy')['stars'],10)
    def test_graphql_errors_fail(self):
        response=io.BytesIO(b'{"errors":[{"message":"Access denied"}]}')
        with patch('urllib.request.urlopen',return_value=response),self.assertRaises(RuntimeError):
            fetch('test','dummy')
if __name__=='__main__':unittest.main()
