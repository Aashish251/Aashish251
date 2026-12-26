"""Refresh both README charts from GitHub. Python 3.10+ with no dependencies."""

import json
import os
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ASSETS = Path(__file__).resolve().parents[1] / "assets"
QUERY = """
query Profile($login: String!, $after: String) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, after: $after, ownerAffiliations: [OWNER],
                 privacy: PUBLIC, isFork: false) {
      nodes { primaryLanguage { name } }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""


def github(login, cursor):
    payload = {"query": QUERY, "variables": {"login": login, "after": cursor}}
    request = Request("https://api.github.com/graphql", json.dumps(payload).encode(),
                      {"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                       "Content-Type": "application/json",
                       "User-Agent": "profile-chart"})
    with urlopen(request, timeout=30) as response:
        data = json.load(response)
    if data.get("errors") or not data.get("data", {}).get("user"):
        raise RuntimeError(data.get("errors") or "No GitHub profile returned")
    return data["data"]["user"]


def get_stats(login, today):
    cursor = None
    languages = Counter()
    while True:
        user = github(login, cursor)
        if cursor is None:
            weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
            days = {date.fromisoformat(d["date"]): d["contributionCount"]
                    for week in weeks for d in week["contributionDays"]}
        repos = user["repositories"]
        languages.update(r["primaryLanguage"]["name"] for r in repos["nodes"]
                         if r["primaryLanguage"])
        page = repos["pageInfo"]
        if not page["hasNextPage"]:
            break
        if not page["endCursor"] or cursor == page["endCursor"]:
            raise ValueError("Invalid pagination cursor")
        cursor = page["endCursor"]

    # Start on the first day of the earliest of 12 calendar months.
    months = [today.replace(day=1)]
    for _ in range(11):
        months.insert(0, (months[0] - timedelta(days=1)).replace(day=1))
    counts = dict.fromkeys(months, 0)
    active = best = streak = 0
    current = months[0]
    while current <= today:
        value = days.get(current)
        if not isinstance(value, int) or value < 0:
            raise ValueError(f"Missing or invalid data for {current}")
        counts[current.replace(day=1)] += value
        active += value > 0
        streak = streak + 1 if value else 0
        best = max(best, streak)
        current += timedelta(days=1)

    ranked = sorted(languages.items(), key=lambda entry: (-entry[1], entry[0]))
    if len(ranked) > 5:
        ranked = ranked[:4] + [("Other", sum(n for _, n in ranked[4:]))]
    return counts, active, best, ranked


def label(x, y, value, size=20, color="#afc2df", weight=500, anchor="start"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{escape(str(value))}</text>')


def rect(x, y, width, height, fill, radius=5):
    return (f'<rect x="{x}" y="{y}" width="{width}" height="{height}" '
            f'rx="{radius}" fill="{fill}"/>')


def draw(stats, today, mobile):
    counts, active, best, languages = stats
    width, height = (620, 700) if mobile else (1120, 350)
    first = next(iter(counts))
    period = f"{first:%b %Y} – {today.day} {today:%b %Y}"
    total = sum(counts.values())
    summary = f"{period}. {total} contributions on {active} days. Longest streak of {best} days."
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
                          (410, best, "Best streak (days)")]:
        add(label(x, 107, f"{n:,}", 40, white, 700))
        add(label(x, 136, caption))
    add(rect(34, 286, 552, 2, "#304263", 0))
    peak = max(max(counts.values()), 1)
    for i, (month, count) in enumerate(counts.items()):
        x = 57 + i * 46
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


def main():
    today = datetime.now(timezone.utc).date()
    stats = get_stats(os.getenv("GITHUB_REPOSITORY_OWNER", "Aashish251"), today)
    charts = {name: draw(stats, today, small) for name, small in
              [("activity.svg", False), ("activity-mobile.svg", True)]}
    for name, chart in charts.items():
        (ASSETS / name).write_text(chart, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
