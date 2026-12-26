"""Offline checks run before generating or committing any images."""
from collections import Counter
from datetime import date, timedelta
import unittest
from unittest.mock import patch

import activity
from cards import milestone, streak_lengths
from snake import PITCH, layout


class ProfileTests(unittest.TestCase):
    def test_current_and_best(self):
        today = date(2025, 1, 2)
        days = {today-timedelta(days=i): 1 for i in (1, 2, 3, 5)}
        self.assertEqual(streak_lengths(days, today)[0], (3, date(2024, 12, 30), date(2025, 1, 1)))
        self.assertEqual(streak_lengths(days, today+timedelta(days=1))[0][0], 0)
        days[today] = 42
        self.assertEqual(streak_lengths(days, today)[0][0], 4)
        self.assertEqual(streak_lengths(days, today)[1][0], 4)
        self.assertEqual(streak_lengths({}, today)[0][0], 0)
        self.assertIn("Current streak of 1 day.", activity.streaks({today: 1}, today, False))

    def test_leap_day(self):
        end = date(2024, 3, 1)
        days = {end-timedelta(days=i): 2 for i in (0, 1, 2)}
        self.assertEqual(streak_lengths(days, end)[1][0], 3)
        del days[date(2024, 2, 29)]
        self.assertEqual(streak_lengths(days, end)[1][0], 1)

    def test_thresholds(self):
        self.assertEqual([milestone(n) for n in [0, 1, 5, 22, 76, 225]], [0, 1, 5, 20, 75, 200])
        for n in range(1000):
            self.assertLessEqual(milestone(n), n)

    def test_every_active_day_is_reached(self):
        for mobile in [False, True]:
            for stride in [1, 2, 11, 49, 365]:
                for weekday in range(7):
                    today = date(2026, 1, 1)+timedelta(days=weekday)
                    days = {today-timedelta(days=n): 1 for n in range(0, 364, stride)}
                    _, _, tiles, _, route = layout(days, today, mobile)
                    self.assertEqual(len(route), len(set(route)))
                    self.assertTrue({pt for pt, n in tiles.items() if n}.issubset(set(route)))
                    for (x,y), (xx,yy) in zip(route, route[1:]):
                        self.assertEqual(abs(x-xx)+abs(y-yy), PITCH)

    def test_empty_calendar_and_escaped_labels(self):
        svgs = activity.render({}, 0, Counter({"C<&":1}), date(2025, 1, 1))
        self.assertEqual(len(svgs), 8)
        self.assertIn("C&lt;&amp;", svgs["activity.svg"])
        self.assertIn("prefers-reduced-motion", svgs["snake-mobile.svg"])

    def test_missing_dates_fail_before_writing(self):
        user = {"createdAt": "2025-01-01", "contributionsCollection": {"contributionYears": [2025]},
                "repositories": {"nodes": [], "pageInfo": {"hasNextPage": False}}}
        calendar = {"contributionsCollection": {"contributionCalendar": {"weeks": []}}}
        with patch.object(activity, "github", side_effect=[user, calendar]):
            with self.assertRaisesRegex(ValueError, "Incomplete GitHub calendar"):
                activity.collect("example", date(2025, 1, 2))


if __name__ == "__main__":
    unittest.main()
