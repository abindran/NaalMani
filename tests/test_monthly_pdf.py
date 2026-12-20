"""Tests for the deterministic 2027 monthly PDF bundle."""

from __future__ import annotations

import re
import tempfile
import unittest
from pathlib import Path

from naalmani.directories import (
    extract_holiday_entries,
    extract_muhurtham_entries,
    holidays_body_html,
    load_year_documents,
    muhurtham_body_html,
)
from naalmani.monthly_pdf import (
    A4_HEIGHT_PT,
    A4_WIDTH_PT,
    CLOUDFLARE_ASSET_LIMIT,
    EMBED_HEIGHT_PX,
    EMBED_WIDTH_PX,
    PDF_CREATOR,
    PDF_DATE,
    PDF_TITLE,
    TARGET_MAX_BYTES,
    MonthlyPdfError,
    build_monthly_pdf_bytes,
    default_output_path,
    write_monthly_pdf,
)
from naalmani.monthly_pdf import (
    main as monthly_pdf_main,
)
from naalmani.web_build import (
    PDF_DOWNLOAD_NAME,
    PDF_HREF,
    PDF_LABEL,
    month_html,
    monthly_landing_html,
    pdf_download_cta_html,
)
from tests.tags import publish

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def _pdf_info(payload: bytes) -> dict[str, str]:
    text = payload.decode("latin-1")
    info: dict[str, str] = {}
    for key in ("Title", "Creator", "Producer", "CreationDate", "ModDate"):
        match = re.search(rf"/{key} \(([^)]*)\)", text)
        if match:
            info[key] = match.group(1)
    return info


def _page_count(payload: bytes) -> int:
    match = re.search(rb"/Type /Pages /Kids \[([^\]]+)\] /Count (\d+)", payload)
    if not match:
        raise AssertionError("Pages dictionary missing")
    return int(match.group(2))


def _mediaboxes(payload: bytes) -> list[tuple[float, float, float, float]]:
    boxes = []
    for match in re.finditer(
        rb"/MediaBox \[([0-9.]+) ([0-9.]+) ([0-9.]+) ([0-9.]+)\]",
        payload,
    ):
        boxes.append(tuple(float(part) for part in match.groups()))
    return boxes


class MonthlyPdfTests(unittest.TestCase):
    """REQ-PDF coverage."""


def embed_grid_locked(self):
    self.assertEqual((EMBED_WIDTH_PX, EMBED_HEIGHT_PX), (3508, 2480))


def build_twelve_a4_pages(self):
    from naalmani.monthly_pdf import MONTH_KEYS, encode_page_jpeg, month_raster_paths

    payload = build_monthly_pdf_bytes(root=ROOT)
    self.assertEqual(_page_count(payload), 12)
    boxes = _mediaboxes(payload)
    self.assertEqual(len(boxes), 12)
    for box in boxes:
        self.assertEqual(box[0], 0.0)
        self.assertEqual(box[1], 0.0)
        self.assertAlmostEqual(box[2], A4_WIDTH_PT, places=5)
        self.assertAlmostEqual(box[3], A4_HEIGHT_PT, places=5)
        self.assertGreater(box[2], box[3])
    paths = month_raster_paths(root=ROOT)
    self.assertEqual([path.stem for path in paths], MONTH_KEYS)
    jan = encode_page_jpeg(paths[0])
    apr = encode_page_jpeg(paths[3])
    self.assertIn(jan, payload)
    self.assertIn(apr, payload)
    self.assertLess(payload.index(jan), payload.index(apr))


def metadata_and_size(self):
    payload = build_monthly_pdf_bytes(root=ROOT)
    info = _pdf_info(payload)
    self.assertEqual(info.get("Title"), PDF_TITLE)
    self.assertEqual(info.get("Creator"), PDF_CREATOR)
    self.assertEqual(info.get("CreationDate"), PDF_DATE)
    self.assertEqual(info.get("ModDate"), PDF_DATE)
    self.assertLess(len(payload), CLOUDFLARE_ASSET_LIMIT)
    self.assertLessEqual(len(payload), TARGET_MAX_BYTES)


def deterministic_rebuild(self):
    first = build_monthly_pdf_bytes(root=ROOT)
    second = build_monthly_pdf_bytes(root=ROOT)
    self.assertEqual(first, second)


def artifact_size_limits(self):
    path = write_monthly_pdf(root=ROOT)
    self.assertEqual(path, default_output_path(ROOT))
    self.assertTrue(path.is_file())
    size = path.stat().st_size
    self.assertLess(size, CLOUDFLARE_ASSET_LIMIT)
    self.assertLessEqual(size, TARGET_MAX_BYTES)


def cli_output_override(self):
    with tempfile.TemporaryDirectory() as tmp:
        custom = Path(tmp) / "custom.pdf"
        code = monthly_pdf_main(["--root", str(ROOT), "--output", str(custom)])
        self.assertEqual(code, 0)
        self.assertTrue(custom.is_file())
        self.assertEqual(custom.read_bytes(), build_monthly_pdf_bytes(root=ROOT))


def missing_raster_fails(self):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "web" / "monthly").mkdir(parents=True)
        with self.assertRaises(MonthlyPdfError):
            build_monthly_pdf_bytes(root=root)


def pdf_cta_monthly_pages(self):
    html = month_html(
        "2027-01",
        daily_width=1446,
        daily_height=748,
        monthly_width=1800,
        monthly_height=1272,
    )
    self.assertIn(f'href="{PDF_HREF}"', html)
    self.assertIn(f'download="{PDF_DOWNLOAD_NAME}"', html)
    self.assertIn(PDF_LABEL, html)
    self.assertIn('download="naalmani-2027-01.webp"', html)
    landing = monthly_landing_html()
    self.assertIn(f'href="{PDF_HREF}"', landing)
    self.assertIn(f'download="{PDF_DOWNLOAD_NAME}"', landing)
    self.assertIn(PDF_LABEL, landing)


def pdf_cta_committed_pages(self):
    for relative in (
        "monthly/2027-01/index.html",
        "monthly/2027-04/index.html",
        "monthly/index.html",
        "holidays/index.html",
        "muhurtham/index.html",
    ):
        text = (WEB / relative).read_text(encoding="utf-8")
        self.assertIn(f'href="{PDF_HREF}"', text, relative)
        self.assertIn(f'download="{PDF_DOWNLOAD_NAME}"', text, relative)
        self.assertIn(PDF_LABEL, text, relative)


def directory_builders_include_pdf_cta(self):
    docs = load_year_documents(ROOT / "data" / "2027")
    cta = pdf_download_cta_html()
    holidays = holidays_body_html(extract_holiday_entries(docs), pdf_cta=cta)
    muhurtham = muhurtham_body_html(extract_muhurtham_entries(docs), pdf_cta=cta)
    for text in (holidays, muhurtham):
        self.assertIn(f'href="{PDF_HREF}"', text)
        self.assertIn(f'download="{PDF_DOWNLOAD_NAME}"', text)
        self.assertIn(PDF_LABEL, text)


def monthly_pages_keep_monthly_view(self):
    from naalmani.web_build import site_js

    js = site_js()
    self.assertIn('initialView === "monthly"', js)
    self.assertIn('setView("monthly", page.getAttribute("data-month"))', js)


publish(MonthlyPdfTests, "REQ-PDF-001", deterministic_rebuild)
publish(MonthlyPdfTests, "REQ-PDF-001", missing_raster_fails)
publish(MonthlyPdfTests, "REQ-PDF-002", embed_grid_locked)
publish(MonthlyPdfTests, "REQ-PDF-002", build_twelve_a4_pages)
publish(MonthlyPdfTests, "REQ-PDF-003", metadata_and_size)
publish(MonthlyPdfTests, "REQ-PDF-004", artifact_size_limits)
publish(MonthlyPdfTests, "REQ-PDF-005", cli_output_override)
publish(MonthlyPdfTests, "REQ-PDF-006", pdf_cta_monthly_pages)
publish(MonthlyPdfTests, "REQ-PDF-006", pdf_cta_committed_pages)
publish(MonthlyPdfTests, "REQ-PDF-006", directory_builders_include_pdf_cta)
publish(MonthlyPdfTests, "REQ-PDF-006", monthly_pages_keep_monthly_view)

if __name__ == "__main__":
    unittest.main()
