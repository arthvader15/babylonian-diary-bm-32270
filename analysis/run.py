"""Rebuild the four result tables and four illustrations from the study inputs."""

import argparse
import csv
import io
import json
from collections import defaultdict
from pathlib import Path

import search
import signs


def summarize(label, total, groups):
    out = []
    for minute in (45, 25, 75):
        for rule in search.LIMITS:
            a, b, c = [groups[minute, rule, n] for n in (1, 2, 3)]
            if not set(c) <= set(b) <= set(a) or len(a) > total:
                raise ValueError("The three comparisons must apply cumulatively")
            out.append(
                {
                    "method": label,
                    "minutes": minute,
                    "limits": rule,
                    "first_evenings": total,
                    "after_venus": len(a),
                    "after_moon_star": len(b),
                    "after_moon_mars": len(c),
                    "first_day_jdn": " | ".join(map(str, c)),
                }
            )
    return out


def compare_candidates(rows, rise):
    """Add dawn geometry only after the three-night search has finished."""
    times = {int(r["start"]): r for r in rise}
    result = []
    for first, r in rows.items():
        t = times[first]
        result.append(
            {
                "first_day_jdn": first,
                "first_sunset": t["evening"],
                "morning_21": t["date"],
                "venus_x": r["venus_x"],
                "venus_y": r["venus_y"],
                "moon_star_x": r["beta_x"],
                "moon_star_y": r["beta_y"],
                "moon_mars_x": r["mars_x"],
                "moon_mars_y": r["mars_y"],
                "mercury_rise_min_before_sunrise": t["rise"],
                "mercury_altitude_at_sunrise": t["height_0"],
                "mercury_solar_separation": t["elong_0"],
            }
        )
    return result


def compare_stars(records, second, candidates):
    """Order all reference stars by separation. Retain the competing years."""
    by_date = defaultdict(list)
    for r in records:
        by_date[int(r["start"])].append(r)
    dates = {r["first_day_jdn"]: r["morning_21"] for r in candidates}
    summaries = []
    for first in sorted(by_date):
        rows = by_date[first]
        if len(rows) != 32 or len({r["ref"] for r in rows}) != 32:
            raise ValueError("The star comparison requires all 32 reference stars")
        a, b = sorted(rows, key=lambda r: float(r["distance"]))[:2]
        best = min(rows, key=lambda r: abs(float(r["distance"]) - 5))
        other = second[first][0]
        summaries.append(
            {
                "first_day_jdn": first,
                "morning_21": dates[first],
                "closest_star": a["ref"],
                "separation_deg": a["distance"],
                "x_deg": a["x"],
                "y_deg": a["y"],
                "closest_to_five_degrees": best["ref"],
                "difference_from_five_deg": round(abs(float(best["distance"]) - 5), 6),
                "mercury_altitude": a["height"],
                "star_altitude": a["ref_height"],
                "next_star": b["ref"],
                "next_distance_deg": b["distance"],
                "second_engine_star": other["star"],
                "second_engine_deg": round(float(other["separation"]), 5),
            }
        )
    return summaries


def line_endings(records):
    # Witness B is a separate copy of an earlier month's entry.
    a = [r for r in records if r["witness"] == "A"]
    return len(a), [r["label"] for r in a if r["line_final"] == "True"]


def csv_text(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def calculate():
    # Import here so the driver can verify the calendar and star list first.
    import sky

    print("Applying the three observations to the DE441 positions.", flush=True)
    days, calendar, count, every, wide = search.primary()
    print("Recalculating the calendar search with Astronomy Engine.", flush=True)
    days2, independent, refs = sky.repeat()
    if days != days2:
        raise ValueError("The two implementations disagree about calendar dates")
    searches = (
        summarize("Calendar", len(days), calendar)
        + summarize("Every evening", count, every)
        + summarize("Astronomy Engine", len(days2), independent)
    )
    for r in searches:
        if r["minutes"] == 45 and r["limits"] == "narrow":
            print(
                r["method"],
                r["first_evenings"],
                r["after_venus"],
                r["after_moon_star"],
                r["after_moon_mars"],
                "first evening",
                *(sky.date(int(j) - 1) for j in r["first_day_jdn"].split(" | ") if j),
            )
    candidates = compare_candidates(wide, search.read("mercury_rise.tsv"))
    stars = compare_stars(search.read("primary_mercury.tsv"), refs, candidates)
    for row in stars:
        print(
            row["morning_21"],
            row["closest_star"],
            row["separation_deg"],
            "degrees from Mercury",
        )
    n, ends = line_endings(search.read("spica_lines.tsv"))
    print(f"Spica in diary A: {n} occurrences, line-final at {', '.join(ends)}")
    ranks = signs.rankings(search.read)
    for r in ranks:
        if r["fragment"] == "BM 32252":
            print(
                r["survey"],
                r["comparison"],
                r["fragment"],
                r["rank"],
                "of",
                r["eligible_peers"],
            )
    return {
        "search": searches,
        "candidates": candidates,
        "mercury": stars,
        "signs": ranks,
    }


def products(tables):
    import figures

    root = search.ROOT
    layout = json.loads((root / "data/layout.json").read_text(encoding="utf-8"))
    mars = [float(r["degrees"]) for r in search.read("mars_examples.tsv")]
    files = {
        Path("results") / (name + ".csv"): csv_text(rows)
        for name, rows in tables.items()
    }
    for name, svg in figures.draw(tables, mars, layout).items():
        files[Path("figures") / (name + ".svg")] = svg
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Compare to the saved files without changing them",
    )
    args = parser.parse_args()
    print("Inputs verified:", search.verify(), flush=True)
    output = products(calculate())
    for path, body in output.items():
        dst = search.ROOT / path
        if args.check:
            if not dst.is_file() or dst.read_bytes() != body.encode("utf-8"):
                raise SystemExit(f"Different or missing file: {path}")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(body.encode("utf-8"))
    print("Verified" if args.check else "Wrote", len(output), "files.")


if __name__ == "__main__":
    main()
