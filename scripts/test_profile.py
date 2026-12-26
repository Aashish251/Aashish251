"""Offline checks run before generating or committing any images."""
from collections import Counter
from datetime import date, timedelta
import unittest
from unittest.mock import patch

import activity
from calendar_grid import CalendarParser
from cards import streak_lengths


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

    def test_empty_calendar_and_escaped_labels(self):
        today = date(2025, 1, 1)
        days = {today-timedelta(days=n): 0 for n in range(368)}
        svgs = activity.render(Counter({"C<&": 1}), today, days)
        self.assertEqual(set(svgs), {kind + suffix
                                     for kind in ("activity", "streak")
                                     for suffix in (".svg", "-mobile.svg")})
        self.assertIn("C&lt;&amp;", svgs["activity.svg"])

    def test_grid_and_totals_have_the_same_boundaries(self):
        start = date(2025,12,21)
        today = date(2026,12,26)
        grid = CalendarParser()
        grid.feed('<h2 id="js-contribution-activity-description">5 contributions in the last year</h2>')
        for i in range(371):
            dt = start+timedelta(days=i)
            n = {0:2, 369:1, 370:2}.get(i,0)
            level = 0 if n==0 else 3
            grid.feed(f'<td id="t{i}" data-date="{dt}" data-level="{level}"></td>'
                      f'<tool-tip for="t{i}">{n or "No"} contributions on day {i}</tool-tip>')
        days = grid.calendar(today)
        svgs = activity.render(Counter(), today, days)
        self.assertEqual(len(activity.monthly(days, Counter())[0]),13)
        for size in ("", "-mobile"):
            for name in ("streak", "activity"):
                self.assertIn("5 contributions", svgs[f"{name}{size}.svg"])
        grid.title = "6 contributions in the last year"
        with self.assertRaisesRegex(ValueError, "disagree"):
            grid.calendar(today)
        del grid.cells[start+timedelta(days=1)]
        with self.assertRaisesRegex(ValueError, "Missing dates"):
            grid.calendar(today)

    def test_languages_across_pages(self):
        java = {"primaryLanguage": {"name": "Java"}}
        first = {"repositories": {"nodes": [java, {"primaryLanguage": None}],
                                  "pageInfo": {"hasNextPage": True, "endCursor": "next"}}}
        last = {"repositories": {"nodes": [java], "pageInfo": {"hasNextPage": False}}}
        with patch.object(activity, "github", side_effect=[first, last]) as github:
            self.assertEqual(activity.collect_languages("example"), Counter({"Java": 2}))
            github.assert_called_with(activity.PROFILE, login="example", after="next")
        with patch.object(activity, "github", return_value=first):
            with self.assertRaisesRegex(ValueError, "Invalid pagination cursor"):
                activity.collect_languages("example")


if __name__ == "__main__":
    unittest.main()
