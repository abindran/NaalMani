import unittest
from datetime import date
from pathlib import Path

from naalmani.scrape import parse_page
from naalmani.sheet import to_sheet
from tests.tags import publish

FIXTURES = Path(__file__).parent / "fixtures"


class SheetMappingTests(unittest.TestCase):
    pass


def mismatched_table_is_not_painted_onto_the_requested_day(self):
    html = (FIXTURES / "live_2027-01-01_page.html").read_text(encoding="utf-8")
    sheet = to_sheet(parse_page(html, date(2027, 1, 1)))
    self.assertEqual(sheet["date"], "2027-01-01")
    self.assertEqual(sheet["data_from"], "date-only")
    self.assertEqual(sheet["month_ta"], "ஜனவரி")
    self.assertEqual(sheet["weekday_ta"], "வெள்ளி")
    self.assertIsNone(sheet["tamil"]["day"])
    self.assertIsNone(sheet["tamil"]["month"])
    self.assertIsNone(sheet["nalla_neram"]["morning"])
    self.assertIsNone(sheet["quote"])
    self.assertIsNone(sheet["hijri"]["day"])
    self.assertEqual(sheet["summary"], [])
    self.assertNotIn("நவமி", " ".join(sheet["summary"]))


def matching_table_fills_the_sheet(self):
    html = (FIXTURES / "matching_date.html").read_text(encoding="utf-8")
    sheet = to_sheet(parse_page(html, date(2027, 1, 1)))
    self.assertEqual(sheet["data_from"], "panchangam")
    self.assertEqual(sheet["tamil"]["day"], 17)
    self.assertEqual(sheet["tamil"]["month"], "மார்கழி")
    self.assertEqual(sheet["tamil"]["year"], "பராபவ")
    self.assertEqual(sheet["weekday_ta"], "வெள்ளி")
    self.assertEqual(sheet["nalla_neram"]["evening"], "04:30 - 05:30")
    self.assertEqual(sheet["gowri_nalla_neram"]["morning"], "12:30 - 01:30")
    self.assertEqual(sheet["soolam"], "மேற்கு")
    self.assertEqual(sheet["parigaram"], "வெல்லம்")
    self.assertEqual(sheet["strip"]["sunrise"], "சூ.உ. 06:30")
    self.assertEqual(sheet["strip"]["thithi"], "திதி: நவமி")
    self.assertEqual(sheet["note"], "ஆபரணம் அணிய சிறந்த நாள்")
    self.assertTrue(any("தசமி" in line for line in sheet["summary"]))
    self.assertEqual(sheet["rasi_palan"], {})
    self.assertIsNone(sheet["karanam"])


publish(SheetMappingTests, "REQ-CAL-007", mismatched_table_is_not_painted_onto_the_requested_day)
publish(SheetMappingTests, "REQ-CAL-007", matching_table_fills_the_sheet)


if __name__ == "__main__":
    unittest.main()
