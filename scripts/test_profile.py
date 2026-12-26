"""Offline checks run before generating or committing any images."""
from collections import Counter
from datetime import date, timedelta
import unittest
from unittest.mock import patch

import activity
from calendar_grid import CalendarParser
from cards import milestone, streak_lengths
from snake import PITCH, layout, COLORS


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
                    size = 365 + (today.weekday()+1)%7
                    days = {today-timedelta(days=n): int(n%stride==0) for n in range(size)}
                    _, _, tiles, _, route = layout(days, mobile)
                    self.assertEqual(set(tiles.values()), set(days))
                    self.assertEqual(len(tiles), len(days))
                    self.assertEqual(len(route), len(set(route)))
                    self.assertTrue({pt for pt,d in tiles.items() if days[d]}.issubset(set(route)))
                    for (x,y), (xx,yy) in zip(route, route[1:]):
                        self.assertEqual(abs(x-xx)+abs(y-yy), PITCH)

    def test_empty_calendar_and_escaped_labels(self):
        today = date(2025, 1, 1)
        days = {today-timedelta(days=n): 0 for n in range(368)}
        svgs = activity.render({}, 0, Counter({"C<&":1}), today, days, days)
        self.assertEqual(len(svgs), 8)
        self.assertIn("C&lt;&amp;", svgs["activity.svg"])
        self.assertIn("prefers-reduced-motion", svgs["snake-mobile.svg"])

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
        days, levels = grid.calendar(today)
        svgs = activity.render({start:25}, 0, Counter(), today, days, levels)
        self.assertEqual(len(activity.monthly(days, Counter())[0]),13)
        for size in ("", "-mobile"):
            for name in ("streak", "activity", "snake"):
                self.assertIn("5 contributions", svgs[f"{name}{size}.svg"])
            snake = svgs[f"snake{size}.svg"]
            self.assertEqual(snake.count('id="day-'), 371)
            self.assertIn('id="day-2025-12-21"', snake)
            self.assertIn('id="day-2026-12-26"', snake)
            self.assertIn(COLORS[3], snake.split('id="day-2025-12-21"')[1].split('/>')[0])
            self.assertNotIn('{opacity:0}', snake)
        grid.title = "6 contributions in the last year"
        with self.assertRaisesRegex(ValueError, "disagree"):
            grid.calendar(today)
        del grid.cells[start+timedelta(days=1)]
        with self.assertRaisesRegex(ValueError, "Missing dates"):
            grid.calendar(today)

    def test_missing_dates_fail_before_writing(self):
        user = {"createdAt": "2025-01-01", "contributionsCollection": {"contributionYears": [2025]},
                "repositories": {"nodes": [], "pageInfo": {"hasNextPage": False}}}
        calendar = {"contributionsCollection": {"contributionCalendar": {"weeks": []}}}
        with patch.object(activity, "github", side_effect=[user, calendar]):
            with self.assertRaisesRegex(ValueError, "Incomplete GitHub calendar"):
                activity.collect("example", date(2025, 1, 2))


if __name__ == "__main__":
    unittest.main()
