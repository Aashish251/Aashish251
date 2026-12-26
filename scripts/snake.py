"""Animate GitHub's public calendar without clearing the contribution grid."""
from datetime import timedelta
from math import atan2, degrees, sin

from cards import frame, text

PITCH = 20
COLORS = ("#202d41", "#0e4429", "#006d32", "#26a641", "#39d353")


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


def layout(days, mobile):
    first, today = min(days), max(days)
    weeks = (today-first).days//7 + 1
    strips = 2 if mobile else 1
    count = (weeks + strips - 1)//strips
    width, height = 120 + count*PITCH, 260 + (strips-1)*240
    tiles, months, route = {}, [], []
    for section in range(strips):
        offset = section*240
        columns = []
        last_label = -4
        for x in range(count):
            sunday = first + timedelta(weeks=section*count+x)
            px = 90+x*PITCH
            if (sunday.day <= 7 or x == 0) and x-last_label >= 2 and sunday <= today:
                months.append((px, 32+offset, sunday.strftime("%b")))
                last_label = x
            active = []
            for row in range(7):
                d = sunday+timedelta(days=row)
                if d <= today:
                    tiles[px, 60+PITCH*row+offset] = d
                    if days[d]:
                        active.append(row)
            columns.append(active)
        segment = [(90+x*PITCH, 60+y*PITCH+offset) for x,y in column_walk(columns)]
        if section:
            # Return between the two calendar strips on narrow screens.
            route.extend([(width-30,y) for y in range(route[-1][1], 221, PITCH)])
            route.extend([(x,220) for x in range(width-50, 69, -PITCH)])
            route.extend([(70,y) for y in range(240, segment[0][1]+1, PITCH)])
        else:
            route.extend([(x,segment[0][1]) for x in range(-110,90,PITCH)])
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


def snake(days, levels, mobile):
    w,h,tiles,months,route = layout(days,mobile)
    total = f"{sum(days.values()):,} contributions in the last year"
    description = (f"{total}. {min(days)} through {max(days)}. "
                   f"{sum(n>0 for n in days.values())} active days. "
                   "The snake highlights active dates without erasing them.")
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
    for pos,day in tiles.items():
        if days[day]:
            i = hits[pos]
            t = 100*i/steps
            # Pulse the outline just ahead of the head. The original fill
            # stays visible instead of disappearing for the rest of a loop.
            add(f"@keyframes bite{i}{{0%,{t-250/steps:.4f}%{{stroke-opacity:0}}"
                f"{t-100/steps:.4f}%{{stroke-opacity:1}}{t:.4f}%,100%{{stroke-opacity:0}}}}")
            add(f".d{i}{{animation:bite{i} {duration} linear {-initial*rate:.5f}s infinite}}")
    for i in range(9):
        add(f".s{i}{{animation:crawl {duration} linear {(i-initial)*rate:.5f}s infinite}}")
    add("}</style>")
    for x,y,m in months:
        add(text(x,y,m,18,"#b2c6e8",500))
    for offset in ([0,240] if mobile else [0]):
        for row, label in [(1,"Mon"),(3,"Wed"),(5,"Fri")]:
            add(text(40,66+PITCH*row+offset,label,18,"#b2c6e8",500))
    for (x,y),day in tiles.items():
        level = levels[day]
        pulse = (f' class="d{hits[x,y]}" stroke="#ffe486" stroke-width="2" stroke-opacity="0"'
                 if level else "")
        add(f'<rect id="day-{day}" x="{x-8}" y="{y-8}" width="16" height="16" '
            f'rx="4" fill="{COLORS[level]}"{pulse}/>')
    add(f'<text x="26" y="{h-25}" font-size="20" font-weight="600" fill="#ebf3ff" text-anchor="start">{total}</text>')
    add(text(w-221,h-25,"Less",18,"#b2c6e8",500))
    for index, color in enumerate(COLORS):
        add(f'<rect x="{w-184+index*22}" y="{h-39}" width="16" height="16" rx="4" fill="{color}"/>')
    add(text(w-43,h-25,"More",18,"#b2c6e8",500))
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
