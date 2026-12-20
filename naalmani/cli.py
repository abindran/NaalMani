"""Command line for scraping a date and rendering its sheet."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from naalmani.monthly_pdf import MonthlyPdfError
from naalmani.render import RenderError, render_png
from naalmani.scrape import ScrapeError, scrape
from naalmani.sheet import document_to_sheet
from naalmani.web_build import build_web


def main(argv: list[str] | None = None) -> int:
    """Run the scrape, render, or sheet command."""
    parser = argparse.ArgumentParser(
        prog="naalmani",
        description="Scrape tamildailycalendar.com and render a Tamil daily sheet.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    scrape_parser = sub.add_parser("scrape", help="Fetch one date and print JSON.")
    scrape_parser.add_argument("date", help="Date as YYYY-MM-DD.")
    scrape_parser.add_argument("-o", "--output", help="Write JSON to this file.")
    scrape_parser.add_argument(
        "--check-image",
        action="store_true",
        help="Also request the sheet JPEG (sends the site Referer) and record if it is a real image.",
    )

    render_parser = sub.add_parser("render", help="Render a scrape JSON or a sheet JSON to PNG.")
    render_parser.add_argument("document", help="Path to JSON.")
    render_parser.add_argument("-o", "--output", required=True, help="PNG path.")
    render_parser.add_argument("--scale", type=float, default=2, help="Device pixel scale. Default 2.")

    sheet_parser = sub.add_parser("sheet", help="Scrape a date and render its sheet.")
    sheet_parser.add_argument("date", help="Date as YYYY-MM-DD.")
    sheet_parser.add_argument("-o", "--output", required=True, help="PNG path.")
    sheet_parser.add_argument("--json", dest="json_output", help="Also write the scrape JSON here.")
    sheet_parser.add_argument("--scale", type=float, default=2)
    sheet_parser.add_argument("--check-image", action="store_true")

    web_parser = sub.add_parser(
        "build-web",
        help="Generate the committed static site under web/ from data/2027.",
    )
    web_parser.add_argument(
        "--root",
        help="Repository root (default: auto-detect from the package).",
    )

    month_parser = sub.add_parser(
        "render-monthly",
        help="Render 2027 monthly sheets to PNG and web/monthly WebP.",
    )
    month_parser.add_argument(
        "--month",
        help="Single month as YYYY-MM (default: all twelve).",
    )
    month_parser.add_argument("--scale", type=float, default=2)
    month_parser.add_argument("--root", help="Repository root override.")

    pdf_parser = sub.add_parser(
        "render-monthly-pdf",
        help="Build the deterministic 12-page 2027 monthly A4 landscape PDF.",
    )
    pdf_parser.add_argument(
        "--output",
        help="PDF destination (default: web/downloads/naalmani-2027-monthly.pdf).",
    )
    pdf_parser.add_argument("--root", help="Repository root override.")

    args = parser.parse_args(argv)
    try:
        if args.command == "scrape":
            document = scrape(_parse_date(args.date), check_image=args.check_image)
            _write_json(document, args.output)
        elif args.command == "render":
            document = json.loads(Path(args.document).read_text(encoding="utf-8"))
            render_png(document_to_sheet(document), args.output, scale=args.scale)
            print(args.output, file=sys.stderr)
        elif args.command == "sheet":
            document = scrape(_parse_date(args.date), check_image=args.check_image)
            if args.json_output:
                _write_json(document, args.json_output)
            render_png(document_to_sheet(document), args.output, scale=args.scale)
            print(args.output, file=sys.stderr)
        elif args.command == "build-web":
            root = Path(args.root) if args.root else None
            path = build_web(root)
            print(path)
        elif args.command == "render-monthly":
            from naalmani.monthly_render import main as monthly_main

            monthly_argv: list[str] = []
            if args.month:
                monthly_argv.extend(["--month", args.month])
            if args.root:
                monthly_argv.extend(["--root", args.root])
            monthly_argv.extend(["--scale", str(args.scale)])
            return monthly_main(monthly_argv)
        elif args.command == "render-monthly-pdf":
            from naalmani.monthly_pdf import main as monthly_pdf_main

            pdf_argv: list[str] = []
            if args.output:
                pdf_argv.extend(["--output", args.output])
            if args.root:
                pdf_argv.extend(["--root", args.root])
            return monthly_pdf_main(pdf_argv)
    except (ScrapeError, RenderError, MonthlyPdfError, ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"naalmani: {exc}", file=sys.stderr)
        return 1
    return 0


def _parse_date(value: str):
    text = value.strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Could not read date {value!r}. Use YYYY-MM-DD.")


def _write_json(document: dict, output: str | None) -> None:
    payload = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload, encoding="utf-8")
        print(output, file=sys.stderr)
    else:
        sys.stdout.write(payload)
