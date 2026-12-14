"""Checks for the date conventions, angular limits and the two textual witnesses."""

import csv
import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import run
import search
import signs
import sky

import figures


def example(**changes):
    row = {name + "_" + k: 5 for name in ("venus", "beta", "mars") for k in "xyhb"}
    row.update(venus_x=0, venus_y=-2, beta_x=-5, mars_x=-5)
    return row | changes


def result(name):
    with (search.ROOT / "results" / (name + ".csv")).open(
        encoding="utf-8", newline=""
    ) as f:
        return list(csv.DictReader(f))


class Calendar(unittest.TestCase):
    def test_first_evening_and_morning(self):
        first = sky.jdn(-366, 9, 16)
        self.assertEqual(first, 1587635)
        self.assertEqual(sky.date(first - 1), "15 Sep 367 BCE")
        self.assertEqual(sky.date(first + 20), "06 Oct 367 BCE")
        self.assertEqual(sky.date(first + 24), "10 Oct 367 BCE")
        self.assertEqual(search.months()[first], (-366, 6, 0))

    def test_calendar_starts(self):
        starts = search.months()
        self.assertEqual(len(starts), 8670 * 3)
        self.assertEqual(set(starts), {v["first"] for v in sky.calendar()})
        self.assertEqual(starts[1513484], (-569, 6, 1))

    def test_screen_limits(self):
        self.assertEqual(
            search.steps(
                example(venus_x=2, venus_y=-10, beta_x=-1, mars_x=-10, mars_y=8)
            ),
            (3, 3, 3),
        )
        self.assertEqual(search.steps(example(venus_y=0)), (0, 0, 0))
        self.assertEqual(search.steps(example(beta_x=0)), (1, 3, 3))
        self.assertEqual(search.steps(example(mars_x=-13.86)), (2, 3, 3))
        for k, level in [("venus_h", 0), ("beta_b", 1), ("mars_h", 2)]:
            self.assertEqual(search.steps(example(**{k: 0})), (level,) * 3)

    def test_all_searches(self):
        rows = result("search")
        self.assertEqual(len(rows), 27)
        self.assertEqual(
            [r["first_day_jdn"] for r in rows if r["limits"] == "narrow"],
            ["1587635"] * 9,
        )
        center = [r for r in rows if r["limits"] == "narrow" and r["minutes"] == "45"]
        self.assertEqual(
            [
                (r["first_evenings"], r["after_venus"], r["after_moon_star"])
                for r in center
            ],
            [("26010", "65", "17"), ("256036", "614", "17"), ("26010", "65", "18")],
        )
        self.assertEqual(
            {r["first_sunset"][:4] for r in result("candidates")},
            {"0589", "0570", "0367", "0036"},
        )

    def test_mercury_both_years(self):
        for first, expected in [(1587635, 4.15), (1513484, 3.89)]:
            day = next(item for item in sky.calendar() if item["first"] == first)
            r = sky.mercury(day, 45)
            self.assertEqual(len(r), 32)
            self.assertEqual(r[0]["star"], "α Virginis")
            self.assertAlmostEqual(r[0]["separation"], expected, delta=0.04)
            self.assertGreater(r[1]["separation"], 12)
            self.assertGreater(min(r[0]["mercury_alt"], r[0]["star_alt"]), 0)


class Reading(unittest.TestCase):
    def test_line_position_excludes_the_other_copy(self):
        lines = list(search.read("spica_lines.tsv"))
        self.assertEqual(len(lines), 6)
        self.assertEqual(run.line_endings(lines), (5, ["iv 9'"]))
        for r in lines:
            if r["witness"] == "B":
                r["line_final"] = "True"
        self.assertEqual(run.line_endings(lines), (5, ["iv 9'"]))

    def test_reading_order_and_columns(self):
        layout = json.loads(
            (search.ROOT / "data/layout.json").read_text(encoding="utf-8")
        )
        (x0, y0), (x1, y1) = layout["32252"]["ruling"]
        x, y = layout["labels"]["spica"]
        margin = x0 + (x1 - x0) * (y - y0) / (y1 - y0)
        self.assertLess(y0, y)
        self.assertLess(y, y1)
        self.assertLess(x, margin)
        self.assertTrue(any(u > margin for u, _ in layout["32252"]["points"]))
        for interactive in (False, True):
            svg = ET.fromstring(figures.reading(layout, interactive=interactive))
            names = [t.text for t in svg.findall(".//{*}text")]
            self.assertEqual(names[:2], ["Column IV", "Column III"])
            self.assertEqual(names[2:8:2], ["Mercury", "Spica", "2½ cubits"])
            self.assertEqual("⅔ cubit" in names, interactive)

    def test_mars(self):
        numbers = [float(r["degrees"]) for r in search.read("mars_examples.tsv")]
        self.assertEqual(len(numbers), 12)
        values = {
            int(r["first_sunset"][:4]): -float(r["moon_mars_x"])
            for r in result("candidates")
        }
        self.assertTrue(min(numbers) < values[367] < max(numbers))
        self.assertGreater(values[570], 2 * max(numbers))

    def test_sign_eligibility(self):
        a = {key: [1.0, 0.0] for key in signs.TYPES[:3]}
        self.assertIsNone(signs.score(a, a, 5))
        self.assertEqual(signs.score(a, a, 3), 1.0)
        self.assertEqual(signs.score(a, {k: [0, 1] for k in a}, 3), 0.0)

    def test_masking_and_counts(self):
        got = {
            (r["survey"], r["comparison"]): (r["rank"], r["eligible_peers"])
            for r in result("signs")
            if r["fragment"] == "BM 32252"
        }
        for year, whole, cropped in [("2024", "155", "110"), ("2026", "200", "140")]:
            self.assertEqual(got[year, "by sign"], ("1", whole))
            self.assertEqual(got[year, "passage omitted"], ("1", cropped))

    def test_checksum_rejects_an_altered_file(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "results").mkdir()
            data = root / "data"
            data.mkdir()
            (data / "value").write_bytes(b"changed")
            (root / "results/sources.sha256").write_text("0" * 64 + "  data/value\n")
            with (
                patch.object(search, "ROOT", root),
                patch.object(search, "INPUT", data),
                self.assertRaisesRegex(ValueError, "Changed input"),
            ):
                search.verify()


if __name__ == "__main__":
    unittest.main()
