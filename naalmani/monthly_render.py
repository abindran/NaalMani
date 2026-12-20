"""CLI entry for rendering 2027 monthly calendar sheets."""

from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from PIL import Image

from naalmani.monthly import (
    build_month_model,
    monthly_pixel_size,
    render_monthly_png,
)
from naalmani.render import RenderError
from naalmani.web_build import IMAGE_QUALITY, repo_root

RENDER_SCALE = 2


def encode_monthly_webp(png_path: Path, webp_path: Path, *, width: int, height: int) -> None:
    """Downsample a Chrome PNG capture to the monthly size and write WebP."""
    with Image.open(png_path) as image:
        rgb = image.convert("RGB")
        if rgb.size != (width, height):
            rgb = rgb.resize((width, height), Image.Resampling.LANCZOS)
        webp_path.parent.mkdir(parents=True, exist_ok=True)
        rgb.save(webp_path, "WEBP", quality=IMAGE_QUALITY, method=6)


def render_month(
    year: int,
    month: int,
    *,
    root: Path | None = None,
    png_dir: Path | None = None,
    webp_dir: Path | None = None,
    scale: float = RENDER_SCALE,
) -> tuple[Path, Path]:
    """Render one month to PNG and WebP; return both paths."""
    base = root or repo_root()
    model = build_month_model(year, month, root=base)
    width, height = monthly_pixel_size()
    png_root = png_dir or (base / "out" / "monthly")
    web_root = webp_dir or (base / "web" / "monthly")
    png_root.mkdir(parents=True, exist_ok=True)
    web_root.mkdir(parents=True, exist_ok=True)
    png_path = png_root / f"{model.month_key}.png"
    webp_path = web_root / f"{model.month_key}.webp"
    with tempfile.TemporaryDirectory(prefix=f"naalmani-month-{model.month_key}-") as tmp:
        capture = Path(tmp) / f"{model.month_key}.png"
        render_monthly_png(model, capture, scale=scale)
        encode_monthly_webp(capture, webp_path, width=width, height=height)
        with Image.open(capture) as image:
            rgb = image.convert("RGB")
            if rgb.size != (width, height):
                rgb = rgb.resize((width, height), Image.Resampling.LANCZOS)
            rgb.save(png_path)
    return png_path, webp_path


def render_all_months(
    *,
    root: Path | None = None,
    png_dir: Path | None = None,
    webp_dir: Path | None = None,
    scale: float = RENDER_SCALE,
) -> list[tuple[Path, Path]]:
    """Render all twelve 2027 monthly sheets."""
    outputs: list[tuple[Path, Path]] = []
    for month in range(1, 13):
        outputs.append(
            render_month(
                2027,
                month,
                root=root,
                png_dir=png_dir,
                webp_dir=webp_dir,
                scale=scale,
            )
        )
        print(f"monthly sheet 2027-{month:02d} ready", flush=True)
    return outputs


def main(argv: list[str] | None = None) -> int:
    """Run ``python3 -m naalmani.monthly_render``."""
    parser = argparse.ArgumentParser(
        description="Render printable Tamil monthly calendar sheets for 2027.",
    )
    parser.add_argument(
        "--month",
        help="Single month as YYYY-MM (default: all twelve 2027 months).",
    )
    parser.add_argument(
        "--png-dir",
        type=Path,
        help="Directory for printable PNGs (default: out/monthly).",
    )
    parser.add_argument(
        "--webp-dir",
        type=Path,
        help="Directory for web WebPs (default: web/monthly).",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=RENDER_SCALE,
        help="Chrome device scale factor (default: 2).",
    )
    parser.add_argument(
        "--root",
        type=Path,
        help="Repository root override.",
    )
    args = parser.parse_args(argv)
    try:
        if args.month:
            text = str(args.month).strip()
            parts = text.split("-")
            if len(parts) != 2 or not all(part.isdigit() for part in parts):
                raise RenderError(f"Month must be YYYY-MM, got {args.month!r}")
            year, month = int(parts[0]), int(parts[1])
            render_month(
                year,
                month,
                root=args.root,
                png_dir=args.png_dir,
                webp_dir=args.webp_dir,
                scale=args.scale,
            )
        else:
            render_all_months(
                root=args.root,
                png_dir=args.png_dir,
                webp_dir=args.webp_dir,
                scale=args.scale,
            )
    except RenderError as exc:
        print(exc, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
