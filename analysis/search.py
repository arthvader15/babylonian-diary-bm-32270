"""Apply the three diary observations to the DE441 measurements, in order."""

import csv
import gzip
import hashlib
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data"
# Venus |longitude| limit, Moon |latitude| limit and lunar longitude interval.
LIMITS = {
    "narrow": (2, 8, -10, -1),
    "medium": (4, 10, -14, 0),
    "broad": (7, 12, -18, 2),
}


def verify():
    manifest = (
        (ROOT / "results/sources.sha256").read_text(encoding="utf-8").splitlines()
    )
    files = {p.relative_to(ROOT).as_posix() for p in INPUT.iterdir() if p.is_file()}
    for line in manifest:
        want, name = line.split("  ", 1)
        if name not in files:
            raise ValueError(f"Unexpected input: {name}")
        files.remove(name)
        with (ROOT / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != want:
                raise ValueError(f"Changed input: {name}")
    if files or not manifest:
        raise ValueError(f"Missing checksums: {sorted(files)}")
    return len(manifest)


def read(name):
    path = INPUT / name
    fn = gzip.open if path.suffix == ".gz" else open
    with fn(path, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t")


def months():
    dates = {}
    for r in read("calendar.tsv"):
        year, month, day = (
            int(r["julian_" + n]) for n in ["year_astro", "month", "day"]
        )
        # Alternative formula for the proleptic Julian calendar. Day 1 is
        # numbered at noon after the first evening of the Babylonian month.
        if month < 3:
            year -= 1
            month += 12
        noon = (
            math.floor(365.25 * (year + 4716))
            + math.floor(30.6001 * (month + 1))
            + day
            - 1524
        )
        for j in [-1, 0, 1]:
            if noon + j in dates:
                raise ValueError("Calendar dates overlap")
            dates[noon + j] = (int(r["bab_year_astro"]), int(r["month_index"]), j)

    return dates


def steps(row):
    x = float(row["venus_x"])
    y = float(row["venus_y"])
    if (
        abs(x) > 7
        or y >= 0
        or y < -10
        or min(float(row["venus_h"]), float(row["venus_b"])) <= 0
    ):
        return (0, 0, 0)

    def lunar(key, lo, hi, lim):
        return (
            lo <= float(row[key + "_x"]) <= hi
            and abs(float(row[key + "_y"])) <= lim
            and min(float(row[key + "_h"]), float(row[key + "_b"])) > 0
        )

    s = []
    for v, lim, lo, hi in LIMITS.values():
        n = 0
        if abs(x) <= v:
            n = 1
            if lunar("beta", lo, hi, lim):
                n = 2 + int(lunar("mars", lo, hi, lim))
        s.append(n)
    return tuple(s)


def primary():
    """Keep both searches separate until the end. Blank lunar cells occur
    only outside the calendar, after a failure of the broadest Venus test."""
    months_by_day = months()
    min_day = min(months_by_day)
    last_day = max(months_by_day) + 32
    calendar, all_days = defaultdict(list), defaultdict(list)
    candidates = {}
    for minutes in (25, 45, 75):
        count = 0
        tested = set()
        for row in read(f"primary_{minutes}.tsv.gz"):
            first = int(row["first"])
            if first != min_day + count or int(row["minutes"]) != minutes:
                raise ValueError(f"Sequence error at {first}, {minutes} minutes")
            count += 1
            inside = first in months_by_day
            if inside:
                tested.add(first)
            for rule, n in zip(LIMITS, steps(row), strict=True):
                for i in range(1, n + 1):
                    all_days[minutes, rule, i].append(first)
                    if inside:
                        calendar[minutes, rule, i].append(first)
                if inside and (minutes, rule, n) == (45, "medium", 3):
                    candidates[first] = row
        if tested != set(months_by_day) or count != last_day - min_day + 1:
            raise ValueError("Incomplete search grid")
    return set(months_by_day), calendar, count, all_days, candidates
