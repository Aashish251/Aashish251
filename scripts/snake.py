"""Generate a looping SVG snake on the latest 52 GitHub calendar columns."""
from datetime import timedelta
from math import atan2, degrees, sin

from cards import frame, text

PITCH = 20
COLORS = ("#233452", "#207681", "#2ab7ab", "#54ddbf", "#a0ffda")


def column_walk(columns):
    """Find a short non-crossing route that visits every active square.

    Enter each column at the previous exit row. Try every exit row which
    covers that column's active days in one sweep. Keep the cheapest route
    per exit, with a small preference for bends in long empty stretches.
    """
    paths = {row: (0, []) for row in range(7)}
    for x, active in enumerate(columns):
        wave = 3 + 2.4 * sin(.73*x)
        choices = {}
        for end in range(7):
            candidates = []
            for start, (cost, path) in paths.items():
                if any(not min(start,end) <= row <= max(start,end) for row in active):
                    continue
                dy = 1 if start <= end else -1
                steps = [(x, y) for y in range(start, end+dy, dy)]
                bend = .35 * abs(end-wave) if not active else 0
                candidates.append((cost + len(steps) + bend, path + steps))
            if candidates:
                choices[end] = min(candidates)
        paths = choices
    return min(paths.values())[1]


def layout(days, today, mobile):
    count = 26 if mobile else 52
    width, height = (600, 462) if mobile else (1120, 222)
    first = today - timedelta(days=51*7 + (today.weekday()+1)%7)
    tiles, months, route = {}, [], []
    for section in range(52//count):
        offset = section*240
        columns = []
        last_label = -4
        for x in range(count):
            sunday = first + timedelta(weeks=section*count+x)
            px = 50+x*PITCH
            if sunday.day <= 7 and x-last_label >= 3 and sunday <= today:
                months.append((px, 32+offset, sunday.strftime("%b")))
                last_label = x
            active = []
            for row in range(7):
                d = sunday+timedelta(days=row)
                n = days.get(d, 0)
                if d <= today:
                    tiles[px, 60+PITCH*row+offset] = n
                if d <= today and n:
                    active.append(row)
            columns.append(active)
        segment = [(50+x*PITCH, 60+y*PITCH+offset) for x,y in column_walk(columns)]
        if section:
            # Return between the two calendar strips on narrow screens.
            route.extend([(width-30,y) for y in range(route[-1][1], 221, PITCH)])
            route.extend([(x,220) for x in range(width-50, 29, -PITCH)])
            route.extend([(30,y) for y in range(240, segment[0][1]+1, PITCH)])
        else:
            route.extend([(x,segment[0][1]) for x in range(-110,50,PITCH)])
        route.extend(segment)
    route.extend([(x,route[-1][1]) for x in range(width-30,width+310,PITCH)])
    return width, height, tiles, months, route


def angles(points):
    # Unwrap angles so the face never spins on a turn.
    angle = 0
    for i, (x,y) in enumerate(points):
        if i+1 < len(points):
            nx, ny = points[i+1]
            target = round(degrees(atan2(ny-y,nx-x)))
            angle += (target-angle+180)%360-180
        yield angle


def segment(index):
    colors = ["#fff0a7", "#ffd167", "#ffae71", "#ff8c94", "#d990f7",
              "#b899ff", "#9785f6", "#746ee0", "#5853b1"]
    if index > 0:
        radius = [0,10,10,9.8,9.3,8.7,7.6,6.5,5][index]
        return f'<circle r="{radius}" fill="{colors[index]}"/>'
    return """<path d="M9 0H16L20-3M16 0L20 3" stroke="#ff8a93" stroke-width="2.4" fill="none" stroke-linecap="round"/>
<rect x="-11" y="-11" width="24" height="22" rx="9" fill="#ffe486"/>
<path d="M-7-7Q-1-10 4-8" fill="none" stroke="#fff8d3" stroke-width="2" stroke-linecap="round"/>
<g fill="#0b1633"><circle cx="5" cy="-5" r="3"/><circle cx="5" cy="5" r="3"/></g>
<g fill="white"><circle cx="6" cy="-6" r="1"/><circle cx="6" cy="4" r="1"/></g>"""


def snake(days, today, mobile):
    w,h,tiles,months,route = layout(days,today,mobile)
    description = ("A golden snake follows 52 weeks of GitHub activity through "
                   f"{today:%b %d, %Y}. {sum(n>0 for n in tiles.values())} active days. "
                   "Brighter squares represent more contributions.")
    svg = [frame(w,h,"Contribution snake",description)]
    add = svg.append
    hits = {point:i for i,point in enumerate(route)}
    positions = list(zip(route, angles(route)))
    steps = len(route)-1
    rate = min(.15, 29/steps)
    duration = f"{steps*rate:.5f}s"
    # Start partway into the loop so the snake is visible immediately.
    initial = 16
    add("""<style>
.moving{display:none}
@media (prefers-reduced-motion:no-preference){
.static{display:none}
.moving{display:inline}
@keyframes crawl{""")
    for i, ((x,y),a) in enumerate(positions):
        add(f"{100*i/steps:.4f}%{{transform:translate({x}px,{y}px) rotate({a}deg)}}")
    add("}")
    for pos,n in tiles.items():
        if n:
            i = hits[pos]
            t = 100*i/steps
            add(f"@keyframes bite{i}{{0%,{t:.4f}%{{opacity:1}}"
                f"{t+45/steps:.4f}%,{100-650/steps:.4f}%{{opacity:0}}100%{{opacity:1}}}}")
            add(f".d{i}{{animation:bite{i} {duration} linear {-initial*rate:.5f}s infinite}}")
    for i in range(9):
        add(f".s{i}{{animation:crawl {duration} linear {(i-initial)*rate:.5f}s infinite}}")
    add("}</style>")
    for x,y,m in months:
        add(text(x,y,m,18,"#b2c6e8",500))
    for (x,y),n in tiles.items():
        shape = f'<rect x="{x-8}" y="{y-8}" width="16" height="16" rx="4"'
        add(shape + f' fill="{COLORS[0]}"/>')
        if n:
            level = 1+(n>=2)+(n>=4)+(n>=8)
            add(shape + f' class="d{hits[x,y]}" fill="{COLORS[level]}"/>')
    # A complete still frame when motion is disabled or CSS is unsupported.
    add('<g class="static">')
    for i in reversed(range(9)):
        (x,y),a = positions[initial+6-i]
        add(f'<g transform="translate({x} {y}) rotate({a})">{segment(i)}</g>')
    add('</g><g class="moving">')
    for i in reversed(range(9)):
        add(f'<g class="s{i}">{segment(i)}</g>')
    add('</g></svg>')
    return "\n".join(svg)+"\n"
