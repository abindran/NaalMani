import unittest
from datetime import date
from pathlib import Path

from naalmani.scrape import image_path, page_url, parse_page
from tests.tags import publish

FIXTURES = Path(__file__).parent / "fixtures"


class ImagePathTests(unittest.TestCase):
    def setUp(self):
        html = (FIXTURES / "live_2027-01-01_page.html").read_text(encoding="utf-8")
        self.doc = parse_page(html, date(2027, 1, 1), fetched_at="2026-12-18T00:00:00+00:00")


def image_filename_pattern(self):
    self.assertEqual(image_path(date(2027, 1, 1)), "2027/1012027.jpg")
    self.assertEqual(image_path(date(2027, 1, 2)), "2027/2012027.jpg")
    self.assertEqual(image_path(date(2027, 1, 10)), "2027/10012027.jpg")
    self.assertEqual(image_path(date(2027, 11, 1)), "2027/1112027.jpg")
    self.assertEqual(image_path(date(2026, 12, 18)), "2026/18122026.jpg")
    self.assertEqual(image_path(date(2026, 4, 14)), "2026/14042026.jpg")


def page_url_uses_the_get_form(self):
    url = page_url(date(2027, 1, 1))
    self.assertTrue(url.startswith("https://www.tamildailycalendar.com/tamil_daily_calendar.php?"))
    self.assertIn("day=1", url)
    self.assertIn("month=01", url)
    self.assertIn("year=2027", url)
    self.assertIn("Submit=Submit", url)


def image_follows_the_requested_date(self):
    image = self.doc["sheet_image"]
    self.assertEqual(image["path"], "2027/1012027.jpg")
    self.assertTrue(image["found_on_page"])
    self.assertTrue(self.doc["coverage"]["sheet_image_follows_requested_date"])


def html_table_stays_on_the_server_day(self):
    self.assertIsNone(self.doc["panchangam"])
    self.assertFalse(self.doc["coverage"]["html_table_follows_requested_date"])
    today = self.doc["server_today"]
    self.assertEqual(today["date"], "2026-12-18")
    self.assertFalse(today["matches_requested_date"])
    self.assertEqual(today["heading"], "18 December 2026 Friday")


def parsed_fields_keep_their_labels(self):
    fields = self.doc["server_today"]["fields"]
    self.assertEqual(fields["tamil_date"]["day"], 3)
    self.assertEqual(fields["tamil_date"]["month"], "மார்கழி")
    self.assertEqual(fields["tamil_date"]["year"], "பராபவ")
    self.assertEqual(fields["tamil_date"]["weekday_ta"], "வெள்ளி")
    self.assertEqual(fields["today"]["text"], "நவமி")
    self.assertEqual(fields["nalla_neram"]["morning"], "09:15 - 10:15")
    self.assertEqual(fields["nalla_neram"]["evening"], "04:45 - 05:45")
    self.assertEqual(fields["gowri_nalla_neram"]["morning"], "12:15 - 01:15")
    self.assertEqual(fields["gowri_nalla_neram"]["evening"], "06:30 - 07:30")
    self.assertNotEqual(fields["gowri_nalla_neram"]["morning"], fields["nalla_neram"]["morning"])
    self.assertEqual(fields["raahu_kaalam"]["text"], "10.30 - 12.00")
    self.assertEqual(fields["yemagandam"]["text"], "03.00 - 04.30")
    self.assertEqual(fields["kuligai"]["text"], "07.30 - 09.00")
    self.assertEqual(fields["soolam"]["ta"], "மேற்கு")
    self.assertEqual(fields["soolam"]["en"], "Merkku")
    self.assertEqual(fields["parigaram"]["ta"], "வெல்லம்")
    self.assertEqual(fields["parigaram"]["en"], "Vellam")
    self.assertEqual(fields["chandirashtamam"]["text"], "உத்திரம் அஸ்தம்")
    self.assertEqual(fields["naal"]["text"], "மேல் நோக்கு நாள்")
    self.assertIn("நாழிகை", fields["lagnam"]["text"])
    self.assertEqual(fields["sunrise"]["text"], "06:24 கா / AM")
    self.assertEqual(fields["sraardha_thithi"]["text"], "நவமி")
    self.assertIn("தசமி", fields["thithi"]["text"])
    self.assertIn("ரேவதி", fields["star"]["text"])
    self.assertIn("ஆபரணம்", fields["subakariyam"]["text"])


def limitations_are_part_of_the_document(self):
    text = " ".join(self.doc["limitations"])
    self.assertIn("HTML panchangam table", text)
    self.assertIn("NoHotLinking", text)
    self.assertIn("rasi palan", text)
    self.assertIn("quote", self.doc["coverage"]["fields_not_in_html"])
    self.assertIn("hijri", self.doc["coverage"]["fields_not_in_html"])


def gregorian_labels_are_marked_derived(self):
    requested = self.doc["requested"]
    self.assertEqual(requested["date"], "2027-01-01")
    self.assertEqual(requested["weekday_en"], "Friday")
    self.assertEqual(requested["month_en"], "January")
    self.assertEqual(requested["weekday_ta"], "வெள்ளி")
    self.assertEqual(requested["month_ta"], "ஜனவரி")
    self.assertIn("weekday_ta", requested["derived"])


def table_is_kept_when_it_matches_the_request(self):
    html = (FIXTURES / "matching_date.html").read_text(encoding="utf-8")
    doc = parse_page(html, date(2027, 1, 1), fetched_at="2026-12-18T00:00:00+00:00")
    self.assertTrue(doc["coverage"]["html_table_follows_requested_date"])
    self.assertEqual(doc["panchangam"]["tamil_date"]["day"], 17)
    self.assertEqual(doc["panchangam"]["tamil_date"]["month"], "மார்கழி")
    self.assertEqual(doc["panchangam"]["nalla_neram"]["morning"], "09:30 - 10:30")
    self.assertEqual(doc["server_today"]["matches_requested_date"], True)
    self.assertEqual(doc["panchangam"]["chandirashtamam"]["text"], "பூரட்டாதி, உத்திரட்டாதி")


publish(ImagePathTests, "REQ-CAL-002", image_filename_pattern)
publish(ImagePathTests, "REQ-CAL-001", page_url_uses_the_get_form)
publish(ImagePathTests, "REQ-CAL-002", image_follows_the_requested_date)
publish(ImagePathTests, "REQ-CAL-003", html_table_stays_on_the_server_day)
publish(ImagePathTests, "REQ-CAL-005", parsed_fields_keep_their_labels)
publish(ImagePathTests, "REQ-CAL-010", limitations_are_part_of_the_document)
publish(ImagePathTests, "REQ-CAL-006", gregorian_labels_are_marked_derived)
publish(ImagePathTests, "REQ-CAL-004", table_is_kept_when_it_matches_the_request)


if __name__ == "__main__":
    unittest.main()
