"""Read exactly the public contribution grid displayed by GitHub, without credentials."""
from datetime import date, timedelta
from html.parser import HTMLParser
import re
from urllib.parse import quote
from urllib.request import Request, urlopen


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.tips = {}
        self.title = ""
        self.target = None

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "h2" and attr.get("id") == "js-contribution-activity-description":
            self.target = "title"
        elif tag == "td" and "data-date" in attr:
            day = date.fromisoformat(attr["data-date"])
            self.cells[day] = (attr["id"], int(attr["data-level"]))
        elif tag == "tool-tip" and "for" in attr:
            self.target = attr["for"]
            self.tips[self.target] = ""

    def handle_data(self, data):
        if self.target == "title":
            self.title += data
        elif self.target is not None:
            self.tips[self.target] += data

    def handle_endtag(self, tag):
        if tag in ("tool-tip", "h2"):
            self.target = None

    def calendar(self, today):
        # Boundary weeks are included in GitHub's total. Never trim the
        # first week to force 365 days, or assume an even number of weeks.
        if not self.cells or max(self.cells) != today:
            raise ValueError("Missing or stale public contribution grid")
        first = min(self.cells)
        if not 365 <= len(self.cells) <= 378 or first.weekday() != 6:
            raise ValueError("Unexpected public calendar span")
        if first + timedelta(days=len(self.cells)-1) != today:
            raise ValueError("Missing dates in the public grid")
        days, levels = {}, {}
        for day, (cell, level) in sorted(self.cells.items()):
            tip = self.tips.get(cell, "").strip()
            match = re.match(r"(No|[0-9,]+)\s+contributions?\b", tip, re.I)
            if not match or level not in range(5):
                raise ValueError(f"Incomplete public grid cell for {day}")
            value = match[1].replace(",", "")
            n = 0 if value.lower() == "no" else int(value)
            if bool(n) != bool(level):
                raise ValueError(f"Inconsistent contribution level for {day}")
            days[day], levels[day] = n, level
        total = re.search(r"([0-9,]+)\s+contributions?\b", self.title)
        if not total or sum(days.values()) != int(total[1].replace(",", "")):
            raise ValueError("Grid and GitHub's displayed total disagree")
        return days, levels


def public_calendar(login, today):
    url = f"https://github.com/users/{quote(login, safe='')}/contributions"
    request = Request(url, headers={"Accept-Language": "en-US", "User-Agent": "profile-chart"})
    with urlopen(request, timeout=30) as response:
        parser = CalendarParser()
        parser.feed(response.read().decode("utf-8"))
        parser.close()
    return parser.calendar(today)
