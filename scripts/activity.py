"""Render repository-owned profile assets with Python 3.10+ and the GitHub API."""
import json
import os
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from calendar_grid import public_calendar
from cards import streaks, trophies, streak_lengths
from snake import snake

ASSETS = Path(__file__).resolve().parents[1] / "assets"
PROFILE = """
query Profile($login: String!, $after: String) {
  user(login: $login) {
    createdAt
    contributionsCollection { contributionYears }
    repositories(first:100, after:$after, ownerAffiliations:[OWNER],
                 privacy:PUBLIC, isFork:false) {
      nodes { primaryLanguage { name } }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""
CALENDAR = """
query Calendar($login:String!, $start:DateTime!, $end:DateTime!) {
  user(login:$login) {
    contributionsCollection(from:$start, to:$end) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def github(query, **variables):
    payload = {"query": query, "variables": variables}
    request = Request("https://api.github.com/graphql", json.dumps(payload).encode(),
                      {"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                       "Content-Type": "application/json", "User-Agent": "profile-chart"})
    with urlopen(request, timeout=30) as response:
        data = json.load(response)
    if data.get("errors") or not (data.get("data") or {}).get("user"):
        raise RuntimeError(data.get("errors") or "No GitHub profile returned")
    return data["data"]["user"]


def collect(login, today):
    cursor, languages, projects = None, Counter(), 0
    while True:
        user = github(PROFILE, login=login, after=cursor)
        repos = user["repositories"]
        projects += len(repos["nodes"])
        languages.update(r["primaryLanguage"]["name"] for r in repos["nodes"]
                         if r["primaryLanguage"])
        page = repos["pageInfo"]
        if not page["hasNextPage"]:
            break
        if not page["endCursor"] or cursor == page["endCursor"]:
            raise ValueError("Invalid pagination cursor")
        cursor = page["endCursor"]

    # GitHub limits each collection to a year. Keep a single uninterrupted
    # calendar so a streak can cross December 31 and leap days.
    joined = date.fromisoformat(user["createdAt"][:10])
    first_year = min([joined.year] + user["contributionsCollection"]["contributionYears"])
    days = {}
    for year in range(first_year, today.year + 1):
        first = date(year, 1, 1)
        last = min(today, date(year, 12, 31))
        result = github(CALENDAR, login=login, start=f"{first}T00:00:00Z",
                        end=f"{last}T23:59:59Z")
        calendar = result["contributionsCollection"]["contributionCalendar"]
        for week in calendar["weeks"]:
            for day in week["contributionDays"]:
                d = date.fromisoformat(day["date"])
                if first <= d <= last:
                    days[d] = day["contributionCount"]
        for offset in range((last - first).days + 1):
            d = first + timedelta(days=offset)
            count = days.get(d)
            if type(count) is not int or count < 0:
                raise ValueError(f"Incomplete GitHub calendar at {d}")
    return days, projects, languages


def monthly(days, languages):
    # Include both boundary months, even when they have the same name.
    counts = Counter()
    for d in sorted(days):
        counts[d.replace(day=1)] += days[d]
    ranked = sorted(languages.items(), key=lambda entry: (-entry[1], entry[0]))
    if len(ranked) > 5:
        ranked = ranked[:4] + [("Other", sum(n for _, n in ranked[4:]))]
    return counts, sum(n > 0 for n in days.values()), max(days.values()), ranked



def label(x, y, value, size=20, color="#afc2df", weight=500, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{escape(str(value))}</text>')


def rect(x, y, width, height, fill, radius=5):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="{radius}" fill="{fill}"/>')


def draw(stats, first, today, mobile):
    counts, active, busiest, languages = stats
    width, height = (620, 700) if mobile else (1120, 350)
    period = f"{first.day} {first:%b %Y} – {today.day} {today:%b %Y}"
    total = sum(counts.values())
    summary = f"{period}. {total} contributions on {active} days. Busiest day had {busiest}."
    details = ", ".join(f"{name} {n}" for name, n in languages)
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"
 viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc"
 font-family="Segoe UI,Arial,Helvetica,sans-serif">
<title id="title">GitHub activity and public projects</title>
<desc id="desc">{summary} Projects by primary language: {escape(details)}.</desc>
<defs>
 <linearGradient id="bg" x2="1" y2=".35"><stop stop-color="#080f25"/><stop offset="1" stop-color="#101c39"/></linearGradient>
 <linearGradient id="bar" x2="0" y2="1"><stop stop-color="#81ffe1"/><stop offset="1" stop-color="#429ed9"/></linearGradient>
</defs>""", rect(0, 0, width, height, "url(#bg)", 18)]
    add = svg.append
    white = "#f1f7ff"
    mint = "#81f5d6"
    add(label(34, 46, "Monthly activity", 26, white, 700))
    add(label(586, 46, period, 20, mint, 600, "end"))
    for x, n, caption in [(34, total, "Contributions"), (235, active, "Active days"),
                          (410, busiest, "Most in a day")]:
        add(label(x, 107, f"{n:,}", 40, white, 700))
        add(label(x, 136, caption))
    add(rect(34, 286, 552, 2, "#304263", 0))
    peak = max(max(counts.values()), 1)
    for i, (month, count) in enumerate(counts.items()):
        x = round(34 + (i + 0.5) * 552 / len(counts))
        bar_height = max(4, round(count * 100 / peak)) if count else 0
        if bar_height:
            add(rect(x - 14, 286 - bar_height, 28, bar_height, "url(#bar)", 3))
        add(label(x, 277 - bar_height, count, 18, white if count else "#839ab9", 600, "middle"))
        add(label(x, 317, month.strftime("%b"), 18, anchor="middle"))

    if mobile:
        add(rect(34, 350, 552, 1, "#304263"))
        add('<g transform="translate(0 350)">')
    else:
        add(rect(620, 32, 1, 286, "#304263"))
        add('<g transform="translate(620 0)">')
    end = 586 if mobile else 466
    add(label(34, 46, "Projects by primary language", 26, white, 700))
    add(label(34, 80, "Public repos with a language, excluding forks", 19))
    colors = [mint, "#7ac3ff", "#ae9bff", "#ffb681", "#f398c6"]
    for i, (name, n) in enumerate(languages):
        y = 127 + 46 * i
        length = end - 244
        add(label(34, y, name if len(name) <= 14 else name[:13] + "…", 20, white))
        add(rect(199, y - 14, length, 13, "#233453"))
        add(rect(199, y - 14, max(2, round(length * n / languages[0][1])), 13, colors[i]))
        add(label(end, y, n, 20, colors[i], 700, "end"))
    if not languages:
        add(label(34, 150, "No matching repositories"))
    add("</g></svg>")
    result = "\n".join(svg) + "\n"
    ElementTree.fromstring(result)
    return result


def render(history, projects, languages, today, days, levels):
    # Only lifetime trophies need older activity. Use the public grid's
    # counts for dates covered by both sources, never a sum of both.
    lifetime = {**history, **days}
    stats = monthly(days, languages)
    cards = {}
    for small in (False, True):
        suffix = "-mobile.svg" if small else ".svg"
        cards["activity" + suffix] = draw(stats, min(days), today, small)
        cards["streak" + suffix] = streaks(days, today, small)
        cards["trophies" + suffix] = trophies(lifetime, projects, languages, small)
        cards["snake" + suffix] = snake(days, levels, small)
    for svg in cards.values():
        ElementTree.fromstring(svg)
    return cards


def main():
    today = datetime.now(timezone.utc).date()
    login = os.getenv("GITHUB_REPOSITORY_OWNER", "Aashish251")
    history, projects, languages = collect(login, today)
    days, levels = public_calendar(login, today)
    cards = render(history, projects, languages, today, days, levels)
    for name, svg in cards.items():
        (ASSETS / name).write_text(svg, encoding="utf-8", newline="\n")
    current, best = streak_lengths(days, today)
    print(f"{min(days)} to {today} · {sum(days.values())} public calendar contributions · {len(days)} days")
    print(f"Current streak {current[0]} · Best {best[0]} days · Rendered {len(cards)} SVGs")


if __name__ == "__main__":
    main()
