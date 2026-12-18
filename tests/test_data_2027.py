import json
import unittest
from datetime import date, timedelta
from pathlib import Path

from naalmani.render import build_html
from naalmani.sheet import RASIS, document_to_sheet
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
DATA_2027 = ROOT / "data" / "2027"

REQUIRED_FIELDS = (
    "date",
    "weekday_ta",
    "month_ta",
    "quote",
    "tamil",
    "hijri",
    "summary",
    "strip",
    "gowri_nalla_neram",
    "nalla_neram",
    "soolam",
    "parigaram",
    "karanam",
    "raahu_kaalam",
    "kuligai",
    "yemagandam",
    "note",
    "rasi_palan",
    "chandirashtamam",
    "rasi_chart",
)

RASIPALAN_KEYS = tuple(label for _, label in RASIS)
SIGN_KEYS = tuple(key for key, _ in RASIS)
PLANETS = ("சூ", "செ", "பு", "வி", "சு", "சனி", "ரா", "கே")
SMOKE_DATES = ("2027-01-01", "2027-06-15", "2027-12-31")


def _year_dates() -> list[str]:
    start = date(2027, 1, 1)
    return [(start + timedelta(days=offset)).isoformat() for offset in range(365)]


def _load(day: str) -> dict:
    return json.loads((DATA_2027 / f"{day}.json").read_text(encoding="utf-8"))


def _planets_in_chart(chart: dict) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    for sign in SIGN_KEYS:
        cell = chart.get(sign)
        if not cell:
            continue
        for line in str(cell).split("\n"):
            mark = line.strip()
            if mark:
                found.append((sign, mark))
    return found


class Dataset2027Tests(unittest.TestCase):
    pass


def dataset_covers_every_civil_day(self):
    expected = {f"{day}.json" for day in _year_dates()}
    actual = {path.name for path in DATA_2027.glob("2027-*.json")}
    self.assertEqual(actual, expected)


def dataset_files_match_sheet_schema(self):
    for day in _year_dates():
        with self.subTest(day=day):
            doc = _load(day)
            self.assertEqual(doc["date"], day)
            for field in REQUIRED_FIELDS:
                self.assertIn(field, doc)


def rasi_palan_has_twelve_nonempty_keys(self):
    for day in _year_dates():
        with self.subTest(day=day):
            palan = _load(day)["rasi_palan"]
            self.assertEqual(set(palan), set(RASIPALAN_KEYS))
            for key in RASIPALAN_KEYS:
                self.assertIsInstance(palan[key], str)
                self.assertTrue(palan[key].strip())


def rasi_chart_has_eight_planets_rahu_ketu_opposite_and_newline_cells(self):
    sign_index = {key: index for index, key in enumerate(SIGN_KEYS)}
    for day in _year_dates():
        with self.subTest(day=day):
            chart = _load(day)["rasi_chart"]
            placements = _planets_in_chart(chart)
            marks = [mark for _, mark in placements]
            self.assertEqual(sorted(marks), sorted(PLANETS))
            self.assertEqual(len(marks), len(set(marks)))
            for _sign, cell in chart.items():
                self.assertNotIn(" ", cell)
                for line in cell.split("\n"):
                    self.assertIn(line, PLANETS)
            rahu = next(sign for sign, mark in placements if mark == "ரா")
            ketu = next(sign for sign, mark in placements if mark == "கே")
            self.assertEqual((sign_index[rahu] - sign_index[ketu]) % 12, 6)


def renderer_accepts_sample_dataset_days(self):
    for day in SMOKE_DATES:
        with self.subTest(day=day):
            sheet = document_to_sheet(_load(day))
            page = build_html(sheet)
            self.assertIn('lang="ta"', page)
            self.assertIn(day.split("-")[0], page)


publish(Dataset2027Tests, "REQ-DATA-001", dataset_covers_every_civil_day)
publish(Dataset2027Tests, "REQ-DATA-002", dataset_files_match_sheet_schema)
publish(Dataset2027Tests, "REQ-DATA-003", rasi_palan_has_twelve_nonempty_keys)
publish(
    Dataset2027Tests,
    "REQ-DATA-004",
    rasi_chart_has_eight_planets_rahu_ketu_opposite_and_newline_cells,
)
publish(Dataset2027Tests, "REQ-DATA-005", renderer_accepts_sample_dataset_days)


if __name__ == "__main__":
    unittest.main()
