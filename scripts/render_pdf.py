#!/usr/bin/env python3
"""Render a notice HTML file to PDF when Playwright is available."""

from __future__ import annotations

import argparse
from pathlib import Path


def render_with_playwright(html_path: Path, output_path: Path) -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except Exception:
        return False

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(output_path),
            format="A4",
            print_background=True,
            margin={"top": "14mm", "right": "14mm", "bottom": "14mm", "left": "14mm"},
        )
        browser.close()
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", required=True, type=Path, help="Input single-file HTML")
    parser.add_argument("--output", default=Path("notice.pdf"), type=Path, help="Output PDF path")
    args = parser.parse_args()

    if render_with_playwright(args.html, args.output):
        print(f"Wrote {args.output}")
        return 0

    print("Automatic PDF rendering is unavailable because Python Playwright/Chromium is not installed.")
    print(f"Open this HTML in a browser and print/save as PDF with paper size A4: {args.html.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
