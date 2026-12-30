"""Draws the soft, rounded buttons and the stats card for the profile page.

Change SOCIALS and TOOLS to change the buttons. Each entry is: file name, label, icon.
"""
import math

SOCIALS = [("website", "Website", "globe"), ("linkedin", "LinkedIn", "linkedin"), ("email", "Email", "mail")]
TOOLS = [("word", "Microsoft Word", "page"), ("excel", "Microsoft Excel", "table"), ("acrobat", "Adobe Acrobat", "pdf")]

FONT = 'font-family="system-ui,-apple-system,\'Segoe UI\',sans-serif"'
DARKER = dict(fill=("#3a2c5c", "#54345c", "#5c4250"), ink="#f1e4fa", soft="#cdb6df", big="#ffd9e8")
LIGHTER = dict(fill=("#efe3fa", "#fde4ec", "#fff0cf"), ink="#5d3a78", soft="#7d5a92", big="#6a3f8a")

# mail and linkedin are from Bootstrap Icons, MIT License. The rest are drawn here, on a 16 by 16 square.
LINES = 'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
    "globe": '<g %s><circle cx="8" cy="8" r="7"/><ellipse cx="8" cy="8" rx="3" ry="7"/><path d="M1.300 6H14.700M1.300 10H14.700"/></g>' % LINES,
    "mail": '<path d="M0 4a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2zm2-1a1 1 0 0 0-1 1v.217l7 4.2 7-4.2V4a1 1 0 0 0-1-1zm13 2.383-4.708 2.825L15 11.105zm-.034 6.876-5.64-3.471L8 9.583l-1.326-.795-5.64 3.47A1 1 0 0 0 2 13h12a1 1 0 0 0 .966-.741M1 11.105l4.708-2.897L1 5.383z"/>',
    "linkedin": '<path d="M0 1.146C0 .513.526 0 1.175 0h13.65C15.474 0 16 .513 16 1.146v13.708c0 .633-.526 1.146-1.175 1.146H1.175C.526 16 0 15.487 0 14.854zm4.943 12.248V6.169H2.542v7.225zm-1.2-8.212c.837 0 1.358-.554 1.358-1.248-.015-.709-.52-1.248-1.342-1.248S2.4 3.226 2.4 3.934c0 .694.521 1.248 1.327 1.248zm4.908 8.212V9.359c0-.216.016-.432.08-.586.173-.431.568-.878 1.232-.878.869 0 1.216.662 1.216 1.634v3.865h2.401V9.25c0-2.22-1.184-3.252-2.764-3.252-1.274 0-1.845.7-2.165 1.193v.025h-.016l.016-.025V6.169h-2.4c.03.678 0 7.225 0 7.225z"/>',
    "page": '<g %s><path d="M3 3Q3 1 5 1H9.500L13 4.500V13Q13 15 11 15H5Q3 15 3 13ZM9.500 1V4.500H13M5.500 8H10.500M5.500 11H10.500"/></g>' % LINES,
    "table": '<g %s><rect x="1" y="2" width="14" height="12" rx="2.500"/><path d="M1 6.200H15M1 10H15M6 2V14"/></g>' % LINES,
    "pdf": '<g %s><path d="M3 3Q3 1 5 1H9.500L13 4.500V13Q13 15 11 15H5Q3 15 3 13ZM9.500 1V4.500H13"/><path d="M5.500 12C8 10.500 8.300 8.500 7.800 6.800C7.400 8.800 8.800 10.600 10.800 10.600C9 10 6.800 10.600 5.500 12Z"/></g>' % LINES,
    "plus": '<g %s><path d="M8 3V13M3 8H13"/></g>' % LINES,
}
FLOWER = "".join('<path transform="rotate(%d)" d="M0 0C-5 -3 -5.4 -8.6 -1.6 -10L0 -8.7L1.6 -10C5.4 -8.6 5 -3 0 0Z"/>' % (72 * k) for k in range(5))


def text_width(s, size):
    return sum(.30 if ch in "iljtfrI .,'" else .86 if ch in "mwMW" else .66 if ch.isupper() else .56 for ch in s) * size


def gradient(name, colours, extra=""):
    return '<linearGradient id="%s" %s>%s</linearGradient>' % (name, extra, "".join('<stop offset="%.2f" stop-color="%s"/>' % (k / (len(colours) - 1), v) for k, v in enumerate(colours)))


def pill(label, icon, c, blank=False):
    """One rounded button. A blank one has a dashed outline and no fill."""
    s = DARKER if c["dark"] else LIGHTER
    w = round(text_width(label, 15) * 1.04 + 62)
    look = 'fill="none" stroke-dasharray="4 4"' if blank else 'fill="url(#f)"'
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d 38" width="%d" height="38" role="img"><title>%s</title><defs>%s%s</defs>'
            '<rect x="1" y="1" width="%d" height="36" rx="18" %s stroke="url(#l)" stroke-width="1.2"/>'
            '<g color="%s" fill="%s"><g transform="translate(17 11)">%s</g><text x="42" y="24.300" font-size="15" font-weight="600" %s>%s</text></g></svg>'
            % (w, w, label, gradient("f", s["fill"]), gradient("l", c["line"]), w - 2, look, s["ink"], s["ink"], ICONS[icon], FONT, label))


def stats(name, days, total, repos, joined, c):
    """The stats card: three numbers and a soft hill showing contributions month by month."""
    s = DARKER if c["dark"] else LIGHTER
    months = {}
    for date, count, _ in days:
        months[date[:7]] = months.get(date[:7], 0) + count
    keys = sorted(months)[-12:]
    top = max([months[k] for k in keys] + [1])
    x0, x1, y0, h = 400, 850, 158, 92
    pts = [(x0 + (x1 - x0) * i / (len(keys) - 1), y0 - h * months[k] / top) for i, k in enumerate(keys)]
    line = "M%.1f %.1f" % pts[0]
    for a, b in zip(pts, pts[1:]):
        m = (b[0] - a[0]) / 2
        line += "C%.1f %.1f %.1f %.1f %.1f %.1f" % (a[0] + m, a[1], b[0] - m, b[1], *b)
    names = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    labels = "".join('<text x="%.1f" y="182" font-size="12" text-anchor="middle">%s</text>' % (p[0], names[int(k[5:]) - 1]) for p, k in zip(pts, keys))
    peak = max(range(len(keys)), key=lambda i: months[keys[i]])
    flower = ""
    if months[keys[peak]]:
        flower = ('<g transform="translate(%.1f %.1f)"><g fill="%s" stroke="#fff" stroke-width=".7">%s</g><circle r="2.300" fill="#ffe29a"/></g><text x="%.1f" y="%.1f" font-size="13" font-weight="600" text-anchor="end">%d</text>'
                  % (*pts[peak], c["flower"][1], FLOWER, pts[peak][0] - 16, pts[peak][1] + 5, months[keys[peak]]))
    rows = ""
    for i, (big, small) in enumerate([(f"{total:,}", "contribution%s this past year" % ("" if total == 1 else "s")), (str(repos), "public repo%s" % ("" if repos == 1 else "s")), (joined, "")]):
        y = 92 + i * 34
        rows += '<path transform="translate(44 %d) rotate(35) scale(1.1)" d="M0 -6C4 -2 3 3 0 6C-3 3 -4 -2 0 -6Z" fill="%s"/>' % (y - 5, c["petal"])
        if small:
            rows += '<text x="62" y="%d" font-size="15"><tspan font-size="19" font-weight="700" fill="%s">%s</tspan> %s</text>' % (y, s["big"], big, small)
        else:
            rows += '<text x="62" y="%d" font-size="15">%s</text>' % (y, big)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 205" width="900" height="205" role="img">
<title>{name}: {total} contributions this past year, {repos} public repos. {joined}.</title>
<defs>{gradient("bg", c["bg"], 'x2="1" y2=".4"')}{gradient("l", c["line"])}<linearGradient id="hill" x2="0" y2="1"><stop stop-color="{c["ripple"][1]}" stop-opacity=".75"/><stop offset="1" stop-color="{c["ripple"][0]}" stop-opacity=".12"/></linearGradient></defs>
<rect x="1" y="1" width="898" height="203" rx="26" fill="url(#bg)" stroke="url(#l)" stroke-opacity=".6"/>
<g fill="{s["soft"]}" {FONT}><text x="36" y="52" font-size="23" font-weight="600" fill="{s["big"]}">{name}</text>{rows}
<text x="850" y="38" font-size="12" text-anchor="end">month by month</text>
<path d="{line}L{x1} {y0}L{x0} {y0}Z" fill="url(#hill)"/><path d="{line}" fill="none" stroke="{c["ripple"][1]}" stroke-width="2.5" stroke-linecap="round"/>{labels}{flower}</g></svg>'''
