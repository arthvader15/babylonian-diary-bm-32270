"""Draw the four figures directly from the measured outlines and result tables."""

from collections import Counter
from html import escape

INK = "#192f2c"
MUTED = "#50625f"
TEAL = "#105f59"
CLAY = "#943f22"
RULE = "#cdd5d0"
PAPER = "#fcfbf8"


def label(x, y, text, size=19, color=INK, weight=400, anchor="start", serif=False):
    font = "Georgia,serif" if serif else "Arial,sans-serif"
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-family="{font}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(text))}</text>'
    )


def line(x1, y1, x2, y2, color=RULE, w=1):
    return f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" stroke="{color}" stroke-width="{w}"/>'


def dot(x, y, r, color):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def canvas(height, title, desc, body):
    return "\n".join(
        [
            f'<svg width="920" height="{height}" viewBox="0 0 920 {height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>',
            f'<rect width="920" height="{height}" fill="{PAPER}"/>',
            *body,
            "</svg>",
            "",
        ]
    )


def reading(layout, *, interactive=False):
    """Show both columns on the reverse. Coordinates are millimetres before scaling."""
    scale, origin, baseline = 5.43, 67, 561
    shift = {
        "32270": 0,
        "32252": 6,
    }  # Widen the break without changing the line heights.

    def point(piece, xy):
        x, y = xy
        return round(origin + (x + shift[piece]) * scale, 2), round(
            baseline + y * scale, 2
        )

    def place(piece, key):
        return point(piece, layout["labels"][key])

    def outline(piece):
        return " ".join(
            f"{x},{y}" for x, y in (point(piece, p) for p in layout[piece]["outline"])
        )

    # Extend the measured portion of the column divider through the silhouette
    # for shading. The thin dark stroke covers only the measured interval.
    (x0, y0), (x1, y1) = [point("32252", p) for p in layout["32252"]["ruling"]]

    def divider(y):
        return round(x0 + (y - y0) * (x1 - x0) / (y1 - y0), 2)

    left, right = outline("32270"), outline("32252")
    out = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 663" '
            'role="img" aria-labelledby="planTitle planCaption">'
        ),
        '<title id="planTitle">From Mercury to Spica, then back to the next line in column IV</title>',
        (
            '<desc id="planCaption">Column IV spans both fragments in the proposed arrangement. '
            "The vertical groove on BM 32252 separates it from column III in gray. "
            "The arrows give the reading order. The gap is enlarged.</desc>"
        ),
        f'<defs><clipPath id="diaryRight"><polygon points="{right}"/></clipPath></defs>',
        '<g font-family="Arial, sans-serif" font-size="34" font-weight="600" text-anchor="middle">',
        f'<text x="300" y="41" fill="{INK}">Column IV</text>',
        f'<text x="769" y="41" fill="{MUTED}">Column III</text>',
        line(46, 61, 550, 61, TEAL, 2),
        line(582, 61, 954, 61, "#828e89", 2),
        f'<polygon points="{left}" stroke="{CLAY}" stroke-width="1.5" fill="#af5032"/>',
        '<g clip-path="url(#diaryRight)">',
        '<rect x="320" y="70" width="650" height="518" fill="#d6dcd7"/>',
        f'<path d="M320 70 H{divider(70)} L{divider(590)} 590 H320Z" fill="#17685f"/>',
    ]
    for piece in ("32252", "32270"):
        for p in layout[piece]["points"]:
            x, y = point(piece, p)
            gray = piece == "32252" and x > divider(y)
            ink, opacity = ("#6d7e77", ".58") if gray else (PAPER, ".36")
            out.append(
                f'<path d="M{x - 4.9:.2f} {y}h9.8" stroke="{ink}" opacity="{opacity}" '
                'stroke-width="7.1" stroke-linecap="round"/>'
            )
        if piece == "32252":
            out.extend(
                [
                    line(divider(70), 70, divider(590), 590, PAPER, 7),
                    line(x0, y0, x1, y1, INK, 2.2),
                    "</g>",
                    f'<polygon points="{right}" fill="none" stroke="#495b55" stroke-width="1.6"/>',
                ]
            )

    def arrow(path, head, dashed=False):
        dash = ' stroke-dasharray="8 6"' if dashed else ""
        out.extend(
            [
                f'<path d="{path}" fill="none" stroke="{PAPER}" stroke-width="9"/>',
                f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="3.5"{dash}/>',
                f'<path d="{head}" fill="{INK}" stroke="{PAPER}" stroke-width="2"/>',
            ]
        )

    def marker(x, y, n, name, color, width, dx, dy):
        center = x + dx
        out.extend(
            [
                line(x, y, x, y + dy * 0.64, PAPER, 3.5),
                (
                    f'<rect x="{center - width / 2:.2f}" y="{y + dy - 23:.2f}" width="{width}" '
                    f'height="46" rx="4" fill="{PAPER}"/>'
                ),
                f'<text x="{center:.2f}" y="{y + dy + 11:.2f}" font-size="33" fill="{color}">{name}</text>',
                f'<circle cx="{x}" cy="{y}" r="17" fill="{color}" stroke="{PAPER}" stroke-width="3"/>',
                f'<text x="{x}" y="{y + 8.5:.2f}" font-size="24" fill="white">{n}</text>',
            ]
        )

    def cross(start, end):
        x, y = start
        u, v = end
        arrow(f"M{x} {y} L{u - 37:.2f} {v}", f"M{u - 20:.2f} {v}l-20 -10v20z", True)

    def wrap(start, end):
        x, y = start
        u, v = end
        # Turn inside column IV, before the groove. The curve is a reading aid.
        bend = min(48, divider(y + 20) - x - 7)
        arrow(
            f"M{x} {y} C{x + bend:.2f} {y} {x + bend:.2f} {v + 13:.2f} {x - 8:.2f} {v + 13:.2f}"
            f" H{u + 70:.2f} Q{u + 45:.2f} {v + 13:.2f} {u + 31:.2f} {v + 6:.2f}",
            f"M{u + 18:.2f} {v + 1:.2f}l22 0 -10 17z",
        )

    mercury = place("32270", "mercury")
    spica = place("32252", "spica")
    distance = place("32270", "amount")
    out.append('<g id="g-planet">')
    cross(mercury, spica)
    wrap(spica, distance)
    marker(*mercury, 1, "Mercury", CLAY, 168, -70, -57)
    marker(*spica, 2, "Spica", TEAL, 112, 0, -57)
    marker(*distance, 3, "2½ cubits", CLAY, 185, 77, 57)
    out.append("</g>")
    if interactive:
        stars, cancer = place("32252", "stars"), place("32270", "cancer")
        before, unit = place("32270", "before"), place("32252", "unit")
        out.append('<g id="g-stars" style="display:none">')
        wrap(stars, cancer)
        marker(*stars, 1, "Stars", TEAL, 107, -41, -57)
        marker(*cancer, 2, "Cancer (?)", CLAY, 197, 82, 57)
        out.append('</g><g id="g-gap" style="display:none">')
        cross(before, unit)
        marker(*before, 1, "Moon", CLAY, 119, -43, -57)
        marker(*unit, 2, "⅔ cubit", TEAL, 149, -60, -57)
        out.append("</g>")
    out.extend(
        [
            f'<text x="204" y="632" fill="{CLAY}">BM 32270</text>',
            f'<text x="681" y="632" fill="{TEAL}">BM 32252</text>',
            "</g></svg>",
        ]
    )
    return "\n".join(out) + "\n"


def screening(rows):
    selected = [r for r in rows if r["minutes"] == 45 and r["limits"] == "narrow"]
    out = [label(32, 46, "Possible first evenings of the month", 30, serif=True)]
    cols = [
        ("first_evenings", "At the start", 330),
        ("after_venus", "Venus", 492),
        ("after_moon_star", "Moon and star", 652),
        ("after_moon_mars", "Moon and Mars", 848),
    ]
    out.append('<rect x="762" y="68" width="139" height="203" fill="#e2eee8"/>')
    for _, name, x in cols:
        out.append(label(x if x < 800 else 831, 98, name, 17, MUTED, 400, "middle"))
    for i, r in enumerate(selected):
        y = 151 + i * 52
        out.extend([line(32, y - 34, 888, y - 34), label(32, y, r["method"], 20)])
        for k, _, x in cols:
            last = x > 800
            out.append(
                label(
                    831 if last else x,
                    y,
                    f"{r[k]:,}",
                    24,
                    TEAL if last else INK,
                    700 if last else 400,
                    "middle",
                )
            )
    out.extend(
        [
            line(32, 271, 888, 271),
            label(
                32,
                305,
                "Initial distance limits, 45 minutes after sunset or before sunrise.",
                18,
                MUTED,
            ),
        ]
    )
    return canvas(
        330,
        "Dates remaining after each observation",
        "Each row uses the same three observations. Astronomy Engine repeats the calculation for calendar dates only.",
        out,
    )


def mars_plot(candidates, sample):
    # West is positive in the plot, increasing to the left toward the west.
    def xpos(v):
        return round(866 - 44 * v, 2)

    out = [label(32, 46, "How far west of Mars was the Moon?", 30, serif=True)]
    a, b = xpos(max(sample)), xpos(min(sample))
    out.append(
        f'<rect x="{a}" y="69" width="{b - a:.2f}" height="221" fill="#e1eee7"/>'
    )
    for v in range(16):
        x = xpos(v)
        out.append(line(x, 75 if v % 5 == 0 else 284, x, 296))
        if v % 5 == 0:
            out.append(
                label(x, 321, "Mars" if v == 0 else f"{v}°", 18, MUTED, 400, "middle")
            )
    out.extend([label(32, 125, "12 diary entries", 19), line(206, 141, 866, 141)])
    stack = Counter()
    for v in sample:
        out.append(dot(xpos(v), 134 - 15 * stack[v], 6.5, MUTED))
        stack[v] += 1
    by_year = {int(r["first_sunset"][:4]): r for r in candidates}
    for i, (yr, color) in enumerate([(367, TEAL), (570, CLAY)]):
        y = 202 + 60 * i
        v = -float(by_year[yr]["moon_mars_x"])
        out.extend(
            [
                label(32, y + 6, f"{yr} BCE", 19, color, 700),
                line(206, y, 866, y),
                dot(xpos(v), y, 8, color),
                label(xpos(v) + 16, y - 8, f"{v:.2f}°", 20, color, 700),
            ]
        )
    out.append(
        label(
            32,
            366,
            f"Each dot above represents a recorded distance. The shaded band spans {min(sample):.2f}° to {max(sample):.2f}° west.",
            17,
            MUTED,
        )
    )
    return canvas(
        391,
        "The Moon’s position west of Mars on the 25th",
        "The 367 BCE position falls inside the range of twelve diary measurements. The 570 BCE position falls outside it.",
        out,
    )


def mercury(rows):
    out = [
        label(32, 44, "Mercury’s distance from Spica before dawn", 30, serif=True),
        line(460, 74, 460, 302),
    ]
    ordered = sorted(rows, key=lambda r: r["first_day_jdn"], reverse=True)
    for x0, r, color in zip([233, 687], ordered, [TEAL, CLAY], strict=True):
        day = r["morning_21"]
        date = f"{int(day[8:10])} October {int(day[:4])} BCE"
        out.append(label(x0, 95, date, 21, color, 700, "middle"))
        bottom = 270
        x = round(x0 - 29 * float(r["x_deg"]), 2)
        y = round(bottom - 29 * float(r["y_deg"]), 2)
        out.extend(
            [
                line(x0 - 145, bottom, x0 + 145, bottom),
                line(x0, 122, x0, 290),
                line(x0, bottom, x, y, color, 2.5),
                dot(x, y, 7, color),
                dot(x0, bottom, 7, INK),
            ]
        )
        side = 1 if x > x0 else -1
        out += [
            label(
                x + 15 * side,
                y + 6,
                "Mercury",
                18,
                color,
                700,
                "start" if side > 0 else "end",
            ),
            label(x0 + 15, bottom + 6, "Spica", 18, INK, 700),
            label(
                x0 - 22 * side,
                217,
                f"{float(r['separation_deg']):.2f}°",
                23,
                color,
                700,
                "end" if side > 0 else "start",
            ),
        ]
    out.extend(
        [
            line(32, 318, 888, 318),
            label(
                32,
                348,
                "North is up and east is to the left. The surviving 2½ cubits correspond to about 5°.",
                17,
                MUTED,
            ),
        ]
    )
    return canvas(
        372,
        "Mercury and Spica on the two candidate mornings",
        "Positions use ecliptic offsets, with a common scale for both years. The labels give the angular separation.",
        out,
    )


def draw(tables, sample, layout):
    return {
        "reading": reading(layout),
        "search": screening(tables["search"]),
        "mars": mars_plot(tables["candidates"], sample),
        "mercury": mercury(tables["mercury"]),
    }
