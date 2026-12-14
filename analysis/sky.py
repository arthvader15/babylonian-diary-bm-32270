"""Repeat the calendar search with Astronomy Engine.

This module uses the calendar and 32 star positions. It has no access to the
DE441 tables through its interface. Night 21 enters only after screening.
"""

import csv
import math
from collections import defaultdict
from pathlib import Path

import astronomy as ae

DATA = Path(__file__).resolve().parents[1] / "data"
SITE = ae.Observer(32.543395, 44.422236, 0.0)
J2000 = 2451545
MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)
EQ_TO_ECL = ae.Rotation_EQJ_ECL()
LIMITS = {
    "narrow": (2.0, -10.0, -1.0, 8.0),
    "medium": (4.0, -14.0, 0.0, 10.0),
    "broad": (7.0, -18.0, 2.0, 12.0),
}


def read(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def jdn(y, m, d):
    """Julian day number at noon, Julian civil date with year zero."""
    a = (14 - m) // 12
    p = y + 4800 - a
    return d + (153 * (m + 12 * a - 3) + 2) // 5 + 365 * p + p // 4 - 32083


def year(y):
    return (str(1 - y) + " BCE") if y <= 0 else (str(y) + " CE")


def date(d):
    n = d + 32082
    p = (4 * n + 3) // 1461
    r = n - (1461 * p) // 4
    u = (5 * r + 2) // 153
    dd = r - (153 * u + 2) // 5 + 1
    mm = u + 3 - 12 * (u // 10)
    yy = p - 4800 + u // 10
    assert jdn(yy, mm, dd) == d
    return f"{dd:02d} {MONTHS[mm - 1]} {year(yy)}"


def calendar():
    for row in read("calendar.tsv"):
        y, m, d = [int(row["julian_" + key]) for key in ("year_astro", "month", "day")]
        first = jdn(y, m, d)
        n = int(row["month_index"])
        num = n
        if row["intercalary_month"] == "VI2" and n >= 7:
            num = "VI.2" if n == 7 else n - 1
        elif n == 13:
            num = "XII.2"
        for shift in (-1, 0, 1):
            yield {
                "first": first + shift,
                "evening": date(first + shift - 1),
                "year": int(row["bab_year_astro"]),
                "month": num,
                "idx": n,
                "shift": shift,
            }


STARS = {r["name"]: r for r in read("stars.tsv")}


def star(key, t):
    # Tangent-plane Hipparcos motion. pmra already includes cos(dec).
    s = STARS[key]
    a, b = map(math.radians, (float(s["ra"]), float(s["dec"])))
    dt = (J2000 + t.tt - 2448349.0625) / 365.25
    k = math.radians(dt / 3600000.0)
    da = k * float(s["pmra"])
    db = k * float(s["pmde"])
    f = math.cos(b) - db * math.sin(b)
    return ae.Vector(
        f * math.cos(a) - da * math.sin(a),
        f * math.sin(a) + da * math.cos(a),
        math.sin(b) + db * math.cos(b),
        t,
    )


def vector(key, t):
    return (
        star(key, t)
        if key in STARS
        else ae.Equator(getattr(ae.Body, key), t, SITE, False, True).vec
    )


def event(first, night):
    # The first daylight follows the first evening. The test has one
    # evening (night 23) and three mornings (21, 24, 25).
    evening = night == 23
    noon = first + night - 1 - J2000
    t = ae.Time(noon - 1.0 if evening else noon - 0.5)
    return ae.SearchRiseSet(
        ae.Body.Sun, SITE, ae.Direction.Set if evening else ae.Direction.Rise, t, 0.5
    )


def angles(key, t):
    v = vector(key, t)
    z = ae.SphereFromVector(ae.RotateVector(EQ_TO_ECL, v))
    h = ae.SphereFromVector(ae.RotateVector(ae.Rotation_EQJ_HOR(t, SITE), v)).lat
    return z.lon, z.lat, h, v


def delta(a, b):
    return (a - b + 180) % 360 - 180


def pair(body, ref, t):
    u, v, h, _ = angles(body, t)
    x, y, k, _ = angles(ref, t)
    return (delta(u, x), v - y, h, k)


def passes(p, first, rule):
    vx, left, right, dy = LIMITS[rule]
    x, y, h, k = p
    if min(h, k) <= 0:
        return False
    return (
        (abs(x) <= vx and -10 <= y < 0)
        if first
        else (left <= x <= right and abs(y) <= dy)
    )


def mercury(row, minutes):
    t = event(row["first"], 21).AddDays(-minutes / 1440.0)
    l, b, h, v = angles("Mercury", t)
    choices = []
    for name in STARS:
        x, y, k, s = angles(name, t)
        choices.append((ae.AngleBetween(v, s), name, delta(l, x), b - y, h, k))
    return [
        {
            "first": row["first"],
            "evening": row["evening"],
            "minutes": minutes,
            "morning": date(row["first"] + 20),
            "rank": i,
            "star": name,
            "separation": dist,
            "mercury_x": x,
            "mercury_y": y,
            "mercury_alt": mh,
            "star_alt": sh,
        }
        for i, (dist, name, x, y, mh, sh) in enumerate(sorted(choices), 1)
    ]


def positions(row, mins):
    # Reuse *only* the Sun event across the different offsets.
    first = row["first"]
    e = event(first, 23)
    b = m = None
    for minutes in mins:
        off = minutes / 1440.0
        v = pair("Venus", "θ Ophiuchi", e.AddDays(off))
        if not passes(v, True, "broad"):
            continue
        if b is None:
            b = event(first, 24)
        s = pair("Moon", "β Virginis", b.AddDays(-off))
        if m is None:
            m = event(first, 25)
        r = pair("Moon", "Mars", m.AddDays(-off))
        yield dict(
            row,
            minutes=minutes,
            **{
                obj + "_" + field: a
                for obj, p in [("venus", v), ("beta", s), ("mars", r)]
                for field, a in zip("xyhb", p)
            },
        )


def repeat(minutes=(25, 45, 75)):
    """Return first-day numbers at each step, plus the night 21 star rankings."""
    starts = list(calendar())
    first_days = {item["first"] for item in starts}
    if len(starts) != len(first_days):
        raise ValueError("Calendar starts overlap")
    groups = defaultdict(list)
    references = {}
    for start in starts:
        for row in positions(start, minutes):
            m = row["minutes"]
            pairs = [
                tuple(row[obj + "_" + k] for k in "xyhb")
                for obj in ("venus", "beta", "mars")
            ]
            for rule in LIMITS:
                for step, value in enumerate(pairs, 1):
                    if not passes(value, step == 1, rule):
                        break
                    groups[m, rule, step].append(row["first"])
                    if (m, rule, step) == (45, "medium", 3):
                        references[row["first"]] = mercury(row, m)
    return first_days, groups, references
