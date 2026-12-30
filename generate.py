"""Draws a year of GitHub contributions as a small animated picture.

A little pink fairy floats across the year. Every day with a contribution
blooms as it passes, and sends a ripple of light over the other days.

  python generate.py USERNAME        reads the real calendar (needs GITHUB_TOKEN)
  python generate.py --file days.json   reads [["2026-01-04", 0, 0], ...] = date, count, level 0-4
Writes the pictures for the profile page into ./dist, each in a light and a dark version
"""
import datetime, json, math, os, random, sys, urllib.request

import cards

STEP, CELL, LEFT, TOP = 16, 12, 26, 36
SECONDS, CROSS = 18, 80          # length of one loop; the crossing ends at this % of it
MAX_RIPPLES = 12
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
LIGHT = dict(dark=False, bg=("#f3ecf8", "#fdeef0", "#fff5dc"), text="#704b86", line=("#a988bd", "#d892a2", "#dcb164"), empty=.42,
             ripple=("#b98fdc", "#f09ab8", "#ffd27a"), wheat="#d9ab58", wheat_o=.5, petal="#eba6c0", spark="#b79ad6",
             trail=("#c9a4e6", "#f5a3bf", "#ffd587"), glow="#ffd98f", flower=("#f7b3cd", "#f093b8", "#d987b4", "#b77fcb"))
DARK = dict(dark=True, bg=("#1b1533", "#2a1a3a", "#36233a"), text="#d9c3ea", line=("#9c80c4", "#c987a4", "#cfa866"), empty=.34,
            ripple=("#a884e0", "#f28db4", "#ffd27a"), wheat="#d9ab58", wheat_o=.4, petal="#e79abb", spark="#efe2ff",
            trail=("#b594ec", "#f79cc0", "#ffd587"), glow="#ffcf80", flower=("#fbd3e2", "#f3a5c4", "#e48cbb", "#c48fdc"))


def fetch(user):
    q = "query($u:String!){user(login:$u){createdAt repositories(privacy:PUBLIC,ownerAffiliations:OWNER){totalCount} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"u": user}}).encode(),
                                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors") or not data["data"]["user"]:
        sys.exit("GitHub did not return the calendar: %s" % data.get("errors"))
    person = data["data"]["user"]
    calendar = person["contributionsCollection"]["contributionCalendar"]
    joined = datetime.date.fromisoformat(person["createdAt"][:10]).strftime("Joined GitHub in %B %Y")
    days = [(d["date"], d["contributionCount"], LEVEL[d["contributionLevel"]]) for w in calendar["weeks"] for d in w["contributionDays"]]
    return days, calendar["totalContributions"], person["repositories"]["totalCount"], joined


def layout(days):
    """Each day gets a column (week, starting Sunday) and a row (weekday)."""
    out, col = [], 0
    for i, (date, count, level) in enumerate(days):
        d = datetime.date.fromisoformat(date)
        row = d.isoweekday() % 7
        if i and row == 0:
            col += 1
        out.append((d, col, row, count, level))
    return out


def route(cells, width):
    """A gentle wave across the year that passes through the busiest day of each active week."""
    best = {}
    for _, c, r, n, lv in cells:
        if n and (c not in best or n > best[c][1]):
            best[c] = (r, n)
    pts, last = [(-50, TOP + 60)], cells[-1][1]
    for c in range(last + 1):
        if c in best:
            pts.append((LEFT + c * STEP + 6, TOP + best[c][0] * STEP + 6))
        elif c % 6 == 3 and not any(abs(c - b) < 4 for b in best):
            pts.append((LEFT + c * STEP + 6, TOP + 54 + 30 * math.sin(c * .33)))
    pts.append((width + 60, TOP + 40))
    path, length, seen = "M%.1f %.1f" % pts[0], 0, [(pts[0][0], 0)]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        k = (b[0] - a[0]) * .45
        p = [a, (a[0] + k, a[1]), (b[0] - k, b[1]), b]
        path += "C%.1f %.1f %.1f %.1f %.1f %.1f" % (*p[1], *p[2], *p[3])
        prev = a
        for s in range(1, 41):
            t = s / 40; u = 1 - t
            q = tuple(u**3 * p[0][j] + 3 * u * u * t * p[1][j] + 3 * u * t * t * p[2][j] + t**3 * p[3][j] for j in (0, 1))
            length += math.dist(prev, q); prev = q
            seen.append((q[0], length))
    return path, length, lambda x: next(l for X, l in seen if X >= x) / length * CROSS


def blossom(size, tint):
    petals = "".join('<path transform="rotate(%d)" d="M0 0C-5 -3 -5.4 -8.6 -1.6 -10L0 -8.7L1.6 -10C5.4 -8.6 5 -3 0 0Z"/>' % (72 * i) for i in range(5))
    return ('<g transform="scale(%.2f)"><g fill="%s" stroke="#fff" stroke-width=".7">%s</g><circle r="2.3" fill="#ffe29a"/>'
            '<circle r="1" fill="#e0a64c"/></g>' % (size, tint, petals))


def star(x, y, s):
    return "M%.1f %.1fq%.1f %.1f %.1f %.1fq%.1f %.1f %.1f %.1fq%.1f %.1f %.1f %.1fq%.1f %.1f %.1f %.1fz" % (
        x, y - s, s * .15, s * .85, s, s, -s * .85, s * .15, -s, s, -s * .15, -s * .85, -s, -s, s * .85, -s * .15, s, -s)


DOWN = 'x2="0" y2="1"'
EYE = '''<ellipse cx="%d" cy="%d" rx="43" ry="51" fill="url(#eye)" stroke="#8d6bb0" stroke-width="4"/><path d="%s" fill="#fff" stroke="#ffe9a8" stroke-width="4"/><path d="%s" fill="none" stroke="#6d2f49" stroke-width="11"/>'''


def five(x, y, r):
    return "M" + "L".join("%.0f %.0f" % (x + (r if k % 2 == 0 else r * .52) * math.sin(k * math.pi / 5), y - (r if k % 2 == 0 else r * .52) * math.cos(k * math.pi / 5)) for k in range(10)) + "Z"


SPRITE = '''<g class="bob"><circle r="44" fill="url(#halo)"/><g transform="scale(.06) translate(-965 -470)" stroke="#a04d78" stroke-width="8" stroke-linejoin="round" stroke-linecap="round">
<g class="tail"><path d="M1100 300C1170 325 1200 325 1205 303C1214 325 1204 343 1197 350C1275 370 1350 430 1390 503C1378 494 1370 490 1364 492C1380 540 1372 590 1353 617C1345 570 1310 530 1260 525C1220 525 1190 545 1170 560C1190 563 1210 563 1228 560C1200 585 1160 596 1100 600Z" fill="url(#tip)"/>
<path d="M870 330C760 350 690 385 655 428C610 432 575 490 583 560C560 540 530 520 503 515C535 555 545 600 548 645C540 690 548 720 565 745C620 820 700 850 765 853L760 868C790 862 815 852 860 852L930 760C850 740 815 700 825 660C840 640 880 630 930 630L920 400Z" fill="url(#tail)"/>
<path d="M552 700C600 750 660 740 700 700C672 650 680 610 708 578C705 640 740 690 830 742L850 846C700 850 590 790 552 700Z" fill="#ec94b2" stroke="none"/>
<path d="M600 520C620 580 650 620 662 660C670 590 690 560 715 520C720 570 740 610 770 640C760 560 780 500 810 440C740 440 640 450 600 520Z" fill="#fff" opacity=".45" stroke="none"/>
<g fill="#fff" stroke="none"><circle cx="1255" cy="395" r="9"/><circle cx="1310" cy="440" r="7"/><circle cx="1275" cy="490" r="7"/><circle cx="1350" cy="530" r="7"/></g></g>
<path d="M925 690C900 740 870 780 825 790C820 820 830 845 848 850C820 870 795 892 772 912C820 922 880 905 920 870L1195 880L1235 905C1230 890 1225 885 1222 880C1240 860 1250 830 1240 815C1210 800 1180 770 1150 700Z" fill="#f4d9ee"/>
<path d="M1050 760C1130 770 1195 810 1203 880C1200 920 1195 960 1210 985C1232 1000 1244 1020 1236 1036C1215 1052 1190 1050 1184 1030C1165 980 1110 950 1070 900Z" fill="#f3a0b2"/><ellipse cx="1211" cy="1022" rx="22" ry="20" fill="#fff" stroke="none"/>
<path d="M930 760C900 820 900 875 920 902C960 945 1030 940 1062 912L1100 900L1090 760Z" fill="#f3a0b2"/>
<path d="M985 750C1000 800 1060 835 1120 828C1140 800 1120 740 1060 700C1020 710 990 730 985 750Z" fill="#fff6ee" stroke="none"/>
<ellipse cx="1083" cy="870" rx="28" ry="42" fill="#fff"/><g fill="#ee8ba4" stroke="none"><ellipse cx="1085" cy="880" rx="13" ry="12"/><circle cx="1070" cy="858" r="6"/><circle cx="1085" cy="850" r="6"/><circle cx="1099" cy="860" r="6"/></g>
<path d="M925 640C922 700 928 745 935 787C960 800 1020 790 1062 705C1075 765 1120 812 1150 815C1190 802 1212 785 1222 772C1180 740 1150 700 1140 640Z" fill="#fff"/>
<g fill="url(#bow)" stroke="none"><path d="M950 680C935 730 932 760 938 783C985 765 1015 730 1030 680Z"/><path d="M1090 680C1110 740 1160 768 1214 770C1185 748 1160 715 1140 675Z"/></g>
<path d="M930 600C900 610 895 650 893 665C920 685 950 690 970 685L1050 640L1130 682C1155 677 1175 667 1180 655C1160 640 1145 610 1140 590C1100 560 1080 575 1060 590Z" fill="#fff"/>
<g transform="translate(1010 590) scale(1.13) translate(-1010 -590)">
<g class="earA"><path d="M1015 262C1020 170 1070 130 1120 80C1150 40 1180 5 1215 -30C1260 -58 1340 -66 1375 -42C1396 -20 1392 40 1372 98C1388 104 1390 122 1380 145C1350 200 1270 235 1145 245L1100 300Z" fill="url(#earR)"/><path d="M1300 -56C1322 -20 1328 20 1318 55M1330 130C1345 122 1360 112 1372 98" fill="none"/><path d="M1265 28C1200 80 1110 130 1065 200L1145 228C1180 217 1215 207 1245 195C1235 186 1230 181 1228 175C1245 160 1255 135 1262 118C1250 115 1245 111 1240 108C1255 85 1265 55 1265 28Z" fill="#fffaf2" stroke="none"/><g fill="#fff" stroke="none"><circle cx="1345" cy="0" r="8"/><circle cx="1360" cy="50" r="7"/><circle cx="1350" cy="150" r="7"/></g></g>
<g class="earB"><path d="M898 285C860 215 780 190 730 140C690 90 660 40 620 15C600 0 582 10 582 45C580 90 590 130 605 165C588 160 570 167 568 192C568 240 590 290 628 327C615 326 611 336 625 350C660 385 720 390 790 370C815 362 835 350 860 340Z" fill="url(#earL)"/><path d="M605 165C618 188 635 208 650 220" fill="none"/><path d="M665 195C720 225 790 235 850 270L850 330C800 350 750 345 718 325C735 321 745 318 755 315C730 305 710 290 695 272C705 273 715 272 720 270C695 250 675 225 665 195Z" fill="#fffaf2" stroke="none"/><g fill="#fff" stroke="none"><circle cx="608" cy="60" r="8"/><circle cx="642" cy="105" r="8"/><circle cx="592" cy="205" r="7"/><circle cx="620" cy="250" r="7"/></g></g>
<path d="M870 530C840 525 815 545 802 580C825 592 845 588 865 580C858 600 860 612 870 617C892 605 902 585 905 560ZM1155 425C1190 402 1228 404 1243 428C1235 450 1215 460 1195 462C1212 474 1220 485 1222 495C1200 507 1165 500 1140 480Z" fill="#f08fa6"/>
<path d="M1000 252C1090 254 1160 320 1172 410C1185 505 1130 592 1010 600C930 602 860 562 840 480C820 400 830 330 900 280C930 260 965 252 1000 252Z" fill="#f6a3b1"/>
<path d="M1025 297C1090 300 1140 350 1155 420C1165 510 1110 585 1010 591C940 592 880 556 860 490C848 440 850 400 880 365C910 330 960 295 1025 297Z" fill="#fffaf0" stroke="none"/>
<path d="M878 322C888 272 960 252 1002 270C1028 290 1022 330 1005 347C1003 357 1001 367 998 379C980 390 952 392 934 389C931 381 925 376 918 373C898 366 876 347 878 322Z" fill="#f592a4" stroke-width="6"/>
<g fill="#f592a4" stroke="none"><ellipse cx="896" cy="402" rx="16" ry="8" transform="rotate(-8 896 402)"/><ellipse cx="1032" cy="345" rx="16" ry="9" transform="rotate(-25 1032 345)"/></g>
<ellipse cx="829" cy="316" rx="33" ry="46" fill="#f4ecff" stroke-width="6"/><path d="M842 288C805 278 800 332 828 330C848 326 842 302 828 308" fill="none" stroke="#d58bb0" stroke-width="7"/>
<ellipse cx="1103" cy="244" rx="40" ry="47" fill="#fffaf5" stroke-width="6"/><path d="M1074 232C1080 200 1130 212 1122 244C1112 268 1086 250 1100 236" fill="none" stroke="#e08fa8" stroke-width="7"/>
<g fill="#ff9aa2" opacity=".75" stroke="none"><ellipse cx="908" cy="554" rx="26" ry="15"/><ellipse cx="1120" cy="487" rx="27" ry="17"/></g>
EYES
<ellipse cx="994" cy="487" rx="9" ry="6" fill="#7d3350" stroke="none"/><ellipse cx="1012" cy="524" rx="13" ry="16" fill="#e8636f" stroke="#7d3350" stroke-width="5"/></g>
<path d="M1047 652C1005 628 1008 585 1047 590C1088 585 1090 628 1047 652Z" fill="#e0203c" stroke="#e2ad48" stroke-width="10"/>
<path d="M1000 572C975 600 940 640 930 680C930 706 952 716 976 713C1002 700 1022 640 1024 592C1022 572 1010 566 1000 572Z" fill="#f3a0b2"/><ellipse cx="1005" cy="592" rx="16" ry="21" fill="#fff" stroke="none"/>
<path d="M1138 640C1147 672 1130 702 1090 702C1060 700 1040 682 1045 657C1060 632 1100 612 1122 620Z" fill="#f3a0b2"/><ellipse cx="1065" cy="678" rx="18" ry="16" fill="#fff" stroke="none"/>
</g></g>'''.replace("EYES", EYE % (921, 485, five(921, 479, 27), "M876 492C876 450 900 430 925 430C945 430 958 440 966 456M877 490L858 478") + EYE % (1073, 424, five(1073, 420, 27), "M1027 412C1032 384 1052 370 1076 370C1100 372 1114 388 1118 412M1116 408L1136 398"))


def wheat(x, h, lean, o):
    tip = (x + lean, 190 - h)
    out = '<path d="M%.1f 192Q%.1f %.1f %.1f %.1f" fill="none" stroke-width="1"/>' % (x, x, 190 - h * .6, *tip)
    ang = math.degrees(math.atan2(lean, h * .5))
    grains = "".join('<ellipse cx="%.1f" cy="%.1f" rx="1" ry="2.500" transform="rotate(%d %.1f %.1f)"/>' % (s * 1.2, -k * 3, s * 20, s * 1.2, -k * 3) for k in range(6) for s in (-1, 1))
    hairs = '<path d="M-1 -15L-4 -25M0 -17V-28M1 -15L4 -25" fill="none" stroke-width=".5"/>'
    return '<g opacity="%.2f">%s<g transform="translate(%.1f %.1f) rotate(%.0f)">%s%s</g></g>' % (o, out, *tip, ang, grains, hairs)


def draw(days, c):
    rnd = random.Random(7)
    cells = layout(days)
    width, height = LEFT * 2 + (cells[-1][1] + 1) * STEP - 4, 190
    path, length, when = route(cells, width)
    active = [d for d in cells if d[3]]
    css, buds, flowers, ripples = [], [], [], []
    boxes = "".join("M%d %dh8q2 0 2 2v8q0 2 -2 2h-8q-2 0 -2 -2v-8q0 -2 2 -2z" % (LEFT + a * STEP + 2, TOP + b * STEP) for _, a, b, _, _ in cells)
    for col in sorted({d[1] for d in active}):
        p = when(LEFT + col * STEP + 6)
        css.append("@keyframes b%d{0%%,%.2f%%{transform:scale(0) rotate(-70deg)}%.2f%%{transform:scale(1.25) rotate(8deg)}%.2f%%,96%%{transform:none}100%%{transform:scale(0)}}" % (col, p - .3, p + 2.4, p + 4))
    for _, col, row, n, lv in active:
        x, y = LEFT + col * STEP + 6, TOP + row * STEP + 6
        buds.append('<rect x="%d" y="%d" width="12" height="12" rx="2"/>' % (x - 6, y - 6))
        flowers.append('<g transform="translate(%d %d)"><g class="a" style="animation-name:b%d">%s</g></g>' % (x, y, col, blossom((1.2 if len(active) < 60 else .8) + .1 * lv, c["flower"][max(lv, 1) - 1])))
    for k, (_, col, row, n, lv) in enumerate(sorted(sorted(active, key=lambda d: -d[3])[:MAX_RIPPLES], key=lambda d: d[:2])):
        p = when(LEFT + col * STEP + 6) + (k % 3) * .4
        css.append("@keyframes r%d{0%%,%.2f%%{transform:scale(.02);opacity:0}%.2f%%{opacity:1}%.2f%%{opacity:.85}%.2f%%,100%%{transform:none;opacity:0}}" % (k, p, p + .6, min(p + 8, 98), min(p + 20, 99)))
        ripples.append('<g transform="translate(%d %d)"><circle class="a" style="animation-name:r%d;animation-timing-function:cubic-bezier(.2,.6,.5,1)" r="%d" fill="url(#rip)" opacity="0"/></g>'
                       % (LEFT + col * STEP + 6, TOP + row * STEP + 6, k, 230 + 45 * lv))
    # month names, skipping any that would sit on top of the one before
    months, lastx = [], -99
    for i, (d, col, row, _, _) in enumerate(cells):
        x = LEFT + col * STEP
        if d.day == 1 and x - lastx > 40 and x < width - 40:
            months.append('<text x="%d" y="25">%s</text>' % (x, d.strftime("%b"))); lastx = x
    sparks = "".join('<path class="tw" style="animation-delay:-%.1fs" d="%s"/>' % (rnd.uniform(0, 5), star(rnd.uniform(10, width - 10), rnd.uniform(34, 175), rnd.uniform(2, 4.5))) for _ in range(20))
    petals = "".join('<g transform="translate(%d -12)"><path class="pt" style="animation-duration:%.1fs;animation-delay:-%.1fs" d="M0 -5C4 -2 3 3 0 5C-3 3 -4 -2 0 -5Z"/></g>' % (rnd.uniform(0, width * .95), rnd.uniform(11, 18), rnd.uniform(0, 18)) for _ in range(11))
    stalks = ""
    for i in range(17):
        d = 6 + i * 10.5 + rnd.uniform(-3, 3)
        h, l, o = rnd.uniform(24, 42) * (1 - d / 330), rnd.uniform(-9, 9), rnd.uniform(.55, 1) * (1 - d / 300)
        stalks += wheat(d, h, l, o) + wheat(width - d, h * rnd.uniform(.9, 1.1), -l, o)
    # Mem's ribbon: many copies of the same line, each a little longer and thinner, so it narrows smoothly to a point
    trails = '<path id="way" d="%s"/>' % path
    ribbon = "".join('<use href="#way" class="tr" style="--n:%.1fpx" stroke-dasharray="%.1f %d" stroke-width="%.2f"/>' % (n, n, length + 400, 5.2 * (1 - k / 32) ** 1.15)
                     for k, n in ((k, 24 + 176 * k / 31) for k in range(32)))
    grad = lambda i, cols, extra="": '<linearGradient id="%s" %s>%s</linearGradient>' % (i, extra, "".join('<stop offset="%.2f" stop-color="%s"/>' % (k / (len(cols) - 1), v) for k, v in enumerate(cols)))
    span = 'gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="%d" y2="60"' % width
    r = c["ripple"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">
<title>My GitHub contributions, in bloom</title>
<style>
text{{font:11px system-ui,-apple-system,"Segoe UI",sans-serif;fill:{c["text"]}}}
.a{{animation:{SECONDS}s ease-out infinite}}
.go{{offset-path:path("{path}");offset-rotate:0deg;animation:go {SECONDS}s linear infinite}}
.tr{{fill:none;stroke:url(#trail);stroke-linecap:round;stroke-dashoffset:var(--n);animation:tr {SECONDS}s linear infinite}}
.bob{{animation:bob 1.6s ease-in-out infinite alternate}}
.tail{{transform-origin:930px 700px;animation:ear 1.4s ease-in-out infinite alternate}}.earA{{transform-origin:1080px 260px}}.earB{{transform-origin:870px 310px}}.earA,.earB{{animation:ear 1.1s ease-in-out infinite alternate}}.earB{{animation-delay:-.5s}}
.tw{{animation:tw 5s ease-in-out infinite}}
.pt{{animation:pt 14s linear infinite}}
@keyframes go{{0%{{offset-distance:0%}}{CROSS}%,100%{{offset-distance:100%}}}}
@keyframes tr{{0%{{stroke-dashoffset:var(--n)}}{CROSS}%{{stroke-dashoffset:calc(var(--n) - {length:.0f}px)}}{CROSS + 6}%,100%{{stroke-dashoffset:calc(var(--n) - {length + 260:.0f}px)}}}}
@keyframes bob{{from{{transform:translateY(-3px) rotate(-4deg)}}to{{transform:translateY(3px) rotate(4deg)}}}}
@keyframes ear{{from{{transform:rotate(-7deg)}}to{{transform:rotate(6deg)}}}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:.8}}}}
@keyframes pt{{from{{transform:translate(0,0) rotate(0)}}to{{transform:translate(90px,215px) rotate(400deg)}}}}
{"".join(css)}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.go,.tr{{display:none}}}}
</style>
<defs>{grad("bg", c["bg"], span)}{grad("line", c["line"], span)}{grad("trail", c["trail"], span)}{grad("earL", ("#9a86e8", "#d3a3e2", "#f7a9b6", "#f59fae"))}{grad("earR", ("#f59fae", "#f7a9b6", "#d3a3e2", "#8f80e8"))}{grad("tail", ("#dcb8f2", "#fbd0e0", "#f8b4ca", "#ee97b8"), DOWN)}{grad("tip", ("#dab4f4", "#a992f0", "#7d74e4"))}{grad("bow", ("#fbd7e8", "#9b82e4"), DOWN)}{grad("eye", ("#5a3fa8", "#7a62cc", "#62c4ec", "#c8f2f0"), DOWN)}
<radialGradient id="halo"><stop stop-color="{c["glow"]}" stop-opacity=".75"/><stop offset="1" stop-color="{c["glow"]}" stop-opacity="0"/></radialGradient>
<radialGradient id="rip"><stop offset=".3" stop-color="{r[0]}" stop-opacity="0"/><stop offset=".62" stop-color="{r[0]}" stop-opacity=".65"/><stop offset=".8" stop-color="{r[1]}" stop-opacity=".8"/><stop offset=".92" stop-color="{r[2]}" stop-opacity=".8"/><stop offset="1" stop-color="{r[2]}" stop-opacity="0"/></radialGradient>
<radialGradient id="near"><stop stop-color="{r[1]}" stop-opacity=".6"/><stop offset="1" stop-color="{r[0]}" stop-opacity="0"/></radialGradient>
<clipPath id="days"><path d="{boxes}"/></clipPath>{trails}<clipPath id="card"><rect width="{width}" height="{height}" rx="10"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="{width}" height="{height}" fill="url(#bg)"/>
<g fill="{c["spark"]}">{sparks}</g>
<g fill="{c["wheat"]}" stroke="{c["wheat"]}" stroke-width="0" opacity="{c["wheat_o"]}">{stalks}</g>
{"".join(months)}
<path d="{boxes}" fill="none" stroke="url(#line)" stroke-width=".9" opacity="{c["empty"]}"/>
<g clip-path="url(#days)">{"".join(ripples)}<circle class="go" r="62" fill="url(#near)"/></g>
<g fill="{c["petal"]}" opacity=".55">{"".join(buds)}</g>
<g fill="{c["petal"]}" opacity=".6">{petals}</g>
<g opacity=".75">{ribbon}</g>
{"".join(flowers)}
<g class="go">{SPRITE}</g></g>
</svg>'''


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--file":
        days = json.load(open(sys.argv[2]))
        total, repos, joined = sum(d[1] for d in days), 2, "Joined GitHub (your real date goes here)"
    elif len(sys.argv) == 2:
        days, total, repos, joined = fetch(sys.argv[1])
    else:
        sys.exit(__doc__)
    os.makedirs("dist", exist_ok=True)
    for name, colours in (("light", LIGHT), ("dark", DARK)):
        pictures = {name: draw(days, colours), "stats-" + name: cards.stats("Sophia Chen", days, total, repos, joined, colours)}
        for file, label, icon in cards.SOCIALS + cards.LANGUAGES + cards.TOOLS:
            pictures["%s-%s" % (file, name)] = cards.pill(label, icon, colours)
        for file, picture in pictures.items():
            with open("dist/%s.svg" % file, "w") as f:
                f.write(picture)
