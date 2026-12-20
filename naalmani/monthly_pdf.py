"""Deterministic 12-page A4 landscape PDF for 2027 monthly sheets."""

from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image

from naalmani.web_build import repo_root

YEAR = 2027
MONTH_KEYS = [f"{YEAR}-{month:02d}" for month in range(1, 13)]
PDF_TITLE = "NaalMani 2027 Tamil Monthly Calendar"
PDF_CREATOR = "NaalMani"
PDF_DATE = "D:20270101000000Z"
A4_WIDTH_MM = 297.0
A4_HEIGHT_MM = 210.0
PRINT_DPI = 300
A4_WIDTH_PT = A4_WIDTH_MM * 72.0 / 25.4
A4_HEIGHT_PT = A4_HEIGHT_MM * 72.0 / 25.4
EMBED_WIDTH_PX = round(A4_WIDTH_MM / 25.4 * PRINT_DPI)
EMBED_HEIGHT_PX = round(A4_HEIGHT_MM / 25.4 * PRINT_DPI)
JPEG_QUALITY = 80
CLOUDFLARE_ASSET_LIMIT = 25 * 1024 * 1024
TARGET_MAX_BYTES = 12 * 1000 * 1000
DEFAULT_RELATIVE_OUTPUT = Path("web") / "downloads" / "naalmani-2027-monthly.pdf"


class MonthlyPdfError(Exception):
    """Raised when the monthly PDF cannot be built."""


def default_output_path(root: Path | None = None) -> Path:
    """Return the committed PDF artifact path under the repo root."""
    return (root or repo_root()) / DEFAULT_RELATIVE_OUTPUT


def monthly_raster_path(month_key: str, *, root: Path | None = None) -> Path:
    """Return the preferred raster path for one month."""
    base = root or repo_root()
    webp = base / "web" / "monthly" / f"{month_key}.webp"
    if webp.is_file():
        return webp
    png = base / "out" / "monthly" / f"{month_key}.png"
    if png.is_file():
        return png
    raise MonthlyPdfError(f"Missing monthly raster for {month_key}")


def month_raster_paths(*, root: Path | None = None) -> list[Path]:
    """Return all twelve monthly raster paths in calendar order."""
    return [monthly_raster_path(key, root=root) for key in MONTH_KEYS]


def encode_page_jpeg(image_path: Path) -> bytes:
    """Scale one monthly raster onto the 300 DPI A4 grid and JPEG-encode it."""
    with Image.open(image_path) as image:
        rgb = image.convert("RGB")
        if rgb.size != (EMBED_WIDTH_PX, EMBED_HEIGHT_PX):
            rgb = rgb.resize((EMBED_WIDTH_PX, EMBED_HEIGHT_PX), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        rgb.save(
            buffer,
            format="JPEG",
            quality=JPEG_QUALITY,
            optimize=False,
            progressive=False,
            subsampling=0,
        )
        return buffer.getvalue()


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def build_pdf_bytes(jpeg_pages: list[bytes]) -> bytes:
    """Build a deterministic PDF-1.4 document from twelve JPEG page payloads."""
    if len(jpeg_pages) != 12:
        raise MonthlyPdfError(f"Expected 12 JPEG pages, got {len(jpeg_pages)}")

    objects: list[bytes | None] = [None]
    page_ids: list[int] = []

    def add(payload: bytes) -> int:
        objects.append(payload)
        return len(objects) - 1

    catalog_id = add(b"")
    pages_id = add(b"")
    info_id = add(
        (
            f"<< /Title ({_pdf_escape(PDF_TITLE)}) "
            f"/Creator ({_pdf_escape(PDF_CREATOR)}) "
            f"/Producer ({_pdf_escape(PDF_CREATOR)}) "
            f"/CreationDate ({PDF_DATE}) "
            f"/ModDate ({PDF_DATE}) >>"
        ).encode("ascii")
    )

    width = f"{A4_WIDTH_PT:.6f}".rstrip("0").rstrip(".")
    height = f"{A4_HEIGHT_PT:.6f}".rstrip("0").rstrip(".")

    for jpeg in jpeg_pages:
        image_id = add(
            (
                f"<< /Type /XObject /Subtype /Image /Width {EMBED_WIDTH_PX} "
                f"/Height {EMBED_HEIGHT_PX} /ColorSpace /DeviceRGB /BitsPerComponent 8 "
                f"/Filter /DCTDecode /Length {len(jpeg)} >>\nstream\n"
            ).encode("ascii")
            + jpeg
            + b"\nendstream"
        )
        content = f"q\n{width} 0 0 {height} 0 0 cm\n/Im0 Do\nQ\n".encode("ascii")
        content_id = add(
            f"<< /Length {len(content)} >>\nstream\n".encode("ascii") + content + b"\nendstream"
        )
        page_id = add(
            (
                f"<< /Type /Page /Parent {pages_id} 0 R "
                f"/MediaBox [0 0 {width} {height}] "
                f"/Resources << /XObject << /Im0 {image_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    objects[pages_id] = (
        f"<< /Type /Pages /Kids [ {kids} ] /Count {len(page_ids)} >>"
    ).encode("ascii")
    objects[catalog_id] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index in range(1, len(objects)):
        offsets.append(len(out))
        out.extend(f"{index} 0 obj\n".encode("ascii"))
        out.extend(objects[index] or b"<< >>")
        out.extend(b"\nendobj\n")

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects)}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        out.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    out.extend(
        (
            f"trailer\n<< /Size {len(objects)} /Root {catalog_id} 0 R "
            f"/Info {info_id} 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(out)


def build_monthly_pdf_bytes(*, root: Path | None = None) -> bytes:
    """Build the twelve-page monthly PDF bytes from repository rasters."""
    jpegs = [encode_page_jpeg(path) for path in month_raster_paths(root=root)]
    return build_pdf_bytes(jpegs)


def write_monthly_pdf(
    output: Path | None = None,
    *,
    root: Path | None = None,
) -> Path:
    """Write the monthly PDF artifact and return its path."""
    base = root or repo_root()
    destination = output or default_output_path(base)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = build_monthly_pdf_bytes(root=base)
    if len(payload) >= CLOUDFLARE_ASSET_LIMIT:
        raise MonthlyPdfError(
            f"PDF size {len(payload)} exceeds Cloudflare asset limit {CLOUDFLARE_ASSET_LIMIT}"
        )
    if len(payload) > TARGET_MAX_BYTES:
        raise MonthlyPdfError(
            f"PDF size {len(payload)} exceeds target max {TARGET_MAX_BYTES}"
        )
    destination.write_bytes(payload)
    return destination


def main(argv: list[str] | None = None) -> int:
    """Run ``python3 -m naalmani.monthly_pdf``."""
    parser = argparse.ArgumentParser(
        description="Build the deterministic 2027 Tamil monthly calendar PDF.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="PDF destination (default: web/downloads/naalmani-2027-monthly.pdf).",
    )
    parser.add_argument("--root", type=Path, help="Repository root override.")
    args = parser.parse_args(argv)
    try:
        path = write_monthly_pdf(args.output, root=args.root)
    except (MonthlyPdfError, OSError) as exc:
        print(f"naalmani.monthly_pdf: {exc}", flush=True)
        return 1
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
