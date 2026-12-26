"""GitHub streaks from the public contribution calendar."""
from datetime import timedelta
from html import escape

WHITE = "#f2f8ff"
MINT = "#84f7d6"
GOLD = "#ffc671"
MUTED = "#aec2df"
DAY = timedelta(days=1)


def streak_lengths(days, today):
    """Return (length, first date, last date) for current and longest runs."""
    empty = (0, None, None)
    best = last = empty
    for d in sorted(days):
        if d > today or days[d] == 0:
            continue
        last = (last[0]+1, last[1], d) if last[2] == d-DAY else (1, d, d)
        if last[0] > best[0]:
            best = last
    # Today is still open, so a run through yesterday remains current.
    return (last if last[2] in (today, today-DAY) else empty), best


def interval(start, end):
    if not start:
        return "No active run"
    if start == end:
        return f"{start:%b} {start.day}, {start.year}"
    first = f"{start:%b} {start.day}"
    if start.year != end.year:
        first += f", {start.year}"
    month = "" if (start.year, start.month) == (end.year, end.month) else f"{end:%b} "
    return f"{first} – {month}{end.day}, {end.year}"


def frame(w, h, title, description):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}"
 viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"
 font-family="Segoe UI,Arial,Helvetica,sans-serif" text-anchor="middle">
<title id="title">{escape(title)}</title>
<desc id="desc">{escape(description)}</desc>
<defs>
 <linearGradient id="bg" x2="1" y2=".35"><stop stop-color="#080f25"/><stop offset="1" stop-color="#101c39"/></linearGradient>
 <path id="spark" d="M0-8Q1-1 7 0Q1 1 0 8Q-1 1-7 0Q-1-1 0-8Z"/>
</defs>
<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/>"""


def text(x, y, value, size, color=WHITE, weight=600):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}">{escape(str(value))}</text>')


def day_count(count):
    return f"{count} day" + ("" if count == 1 else "s")


def streaks(days, today, mobile):
    current, best = streak_lengths(days, today)
    total = sum(days.values())
    period = "in the last year"
    summary = (f"{total:,} contributions on GitHub's public calendar in the last year. Current streak of "
               f"{day_count(current[0])}. Longest streak of {day_count(best[0])}, "
               f"{interval(*best[1:])}.")
    w, h = (620, 425) if mobile else (1120, 254)
    mid = w//2
    pieces = [frame(w, h, "GitHub streak stats", summary), f"""
<defs>
 <linearGradient id="flame" x1=".4" y1="0" x2=".6" y2="1">
   <stop stop-color="#fff2b4"/><stop offset=".55" stop-color="#ffb457"/><stop offset="1" stop-color="#fd715e"/>
 </linearGradient>
 <radialGradient id="fire"><stop stop-color="#ff9b5b" stop-opacity=".22"/><stop offset="1" stop-color="#ff7640" stop-opacity="0"/></radialGradient>
</defs>
<g transform="translate({mid} 92)">
 <ellipse rx="198" ry="155" fill="url(#fire)"/>
 <circle r="70" fill="none" stroke="#ffcc89" stroke-opacity=".43" stroke-width="2" stroke-dasharray="1 7"/>
 <path d="M-29-50A58 58 0 1 0 29-50" fill="none" stroke="url(#flame)" stroke-width="5" stroke-linecap="round"/>
 <path fill="url(#flame)" d="M-1-81C3-72-12-68-11-57L-17-64C-26-46-15-35 0-35C16-35 27-52 14-68Q14-62 9-59Q11-75-1-81Z"/>
 <path fill="#fff5bf" d="M0-58Q-2-54-7-49Q-12-39 0-36Q11-38 7-48L4-45Z"/>
 <g fill="#ffce8e"><use href="#spark" x="-96" y="-11"/><use href="#spark" x="96" y="11"/>
 <circle cx="84" cy="-20" r="2.4"/><circle cx="-85" cy="19" r="2.4"/></g>
</g>""", text(mid, 118, current[0], 50 if current[0] < 100 else 37, WHITE, 700),
        text(mid, 198, "Current streak", 27, GOLD, 700),
        text(mid, 230, interval(*current[1:]), 20, MUTED, 500)]
    if mobile:
        pieces.append('<path d="M32 258H588M310 284V396" stroke="#344561"/>')
    else:
        pieces.append('<path d="M364 56V198M756 56V198" stroke="#344561"/>')
    y = 324 if mobile else 112
    for x, count, caption, dates in [
        (155 if mobile else 182, f"{total:,}", "Contributions", period),
        (465 if mobile else 938, day_count(best[0]),
         "Longest streak", interval(*best[1:])),
    ]:
        pieces.extend([text(x, y, count, 43 if mobile else 51, WHITE, 700),
                       text(x, y+39, caption, 24 if mobile else 26, MINT),
                       text(x, y+73, dates, 18 if len(dates)>22 else 20, MUTED, 500)])
    return "\n".join(pieces) + "\n</svg>\n"
