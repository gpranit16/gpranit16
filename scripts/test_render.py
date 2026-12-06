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
    def test_fetch_does_not_request_stars_or_followers(self):
        response=io.BytesIO(b'{"data":{"user":{"repositories":{"totalCount":54}}}}')
        with patch('urllib.request.urlopen',return_value=response) as call:
            self.assertEqual(fetch('test','dummy')['repositories']['totalCount'],54)
            query=json.loads(call.call_args.args[0].data)['query']
            self.assertNotIn('followers',query)
            self.assertNotIn('stargazer',query)
    def test_graphql_errors_fail(self):
        response=io.BytesIO(b'{"errors":[{"message":"Access denied"}]}')
        with patch('urllib.request.urlopen',return_value=response),self.assertRaises(RuntimeError):
            fetch('test','dummy')
if __name__=='__main__':unittest.main()
