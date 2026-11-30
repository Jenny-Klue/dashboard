# -*- coding: utf-8 -*-
"""Capture real dashboard sections for the walkthrough video.

Run while the Streamlit app is available at http://localhost:8501:

    py tools/capture_walkthrough_shots.py

Each crop is saved in videos/screens/ and embedded in the matching video slide.
"""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "videos" / "screens"
SHOTS.mkdir(parents=True, exist_ok=True)

WIDTH = 1580
HEIGHT = 9000

BOX_JS = """
(text) => {
  let el = null;
  if (text.startsWith('.') || text.startsWith('[')) {
    el = document.querySelector(text);
  } else {
    const clean = text.toLowerCase();
    el = [...document.querySelectorAll('h2, h1, [data-testid="stAlert"], [data-testid="stExpander"], [data-testid="stRadio"]')]
      .find(node => (node.innerText || '').trim().toLowerCase().includes(clean));
  }
  if (!el) return null;
  const r = el.getBoundingClientRect();
  return {top: r.top, bottom: r.bottom, left: r.left, right: r.right};
}
"""


def box(page, text: str) -> tuple[float, float] | None:
    result = page.evaluate(BOX_JS, text)
    if not result:
        return None
    return float(result["top"]), float(result["bottom"])


def crop_self(page, full: Path, name: str, text: str, pad: int = 8) -> None:
    bounds = box(page, text)
    if bounds is None:
        print(f"skip {name}: element not found ({text})")
        return
    top_y, bottom_y = bounds
    with Image.open(full) as image:
        area = image.crop((0, max(0, int(top_y - pad)), WIDTH, min(image.height, int(bottom_y + pad))))
        area.save(SHOTS / f"{name}.png")
        print(f"{name}.png: {area.width}x{area.height}")


def crop(page, full: Path, name: str, start: str, end: str | None, pad: int = 18) -> None:
    top = box(page, start)
    if top is None:
        print(f"skip {name}: start not found ({start})")
        return
    top_y = top[0]
    if end and box(page, end):
        bottom_y = box(page, end)[1]
    else:
        bottom_y = page.evaluate(
            "() => { const f=document.querySelector('.nt-footer'); "
            "return f ? f.getBoundingClientRect().bottom : document.body.scrollHeight; }"
        )
    if bottom_y <= top_y:
        print(f"skip {name}: bad range")
        return
    with Image.open(full) as image:
        area = image.crop((0, max(0, int(top_y - pad)), WIDTH, min(image.height, int(bottom_y + pad))))
        area.save(SHOTS / f"{name}.png")
        print(f"{name}.png: {area.width}x{area.height}")


def select(page, label: str) -> None:
    page.locator('[data-testid="stRadio"] label').filter(has_text=label).click()
    page.wait_for_timeout(1200)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": WIDTH, "height": 1000}, device_scale_factor=1)
    page.goto("http://localhost:8501", wait_until="load", timeout=60000)
    page.wait_for_selector(".nt-hero", timeout=60000)
    page.add_style_tag(
        content="""
        [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"],
        header[data-testid="stHeader"] { display: none !important; }
        .block-container { padding-top: 1.4rem !important; }
        """
    )

    def full_page() -> Path:
        page.set_viewport_size({"width": WIDTH, "height": HEIGHT})
        page.wait_for_timeout(1200)
        target = Path(tempfile.gettempdir()) / "odin_walkthrough_full.png"
        page.screenshot(path=str(target), full_page=False)
        return target

    # --- Command Centre
    full = full_page()
    crop(page, full, "hero", ".nt-hero", "Shift at a glance")
    crop_self(page, full, "safety", "Toy data only")
    crop(page, full, "charts", "Shift at a glance", "Priority alerts")
    crop(page, full, "alerts", "Priority alerts", "Login activity")
    crop(page, full, "logintable", "Login activity", "Network activity")
    crop(page, full, "networktable", "Network activity", "Detection rule book")
    crop_self(page, full, "nav", '[data-testid="stRadio"]')

    page.get_by_text("Show the six project rules").click()
    page.get_by_text("Data quality checks (Data Detective evidence)").click()
    page.wait_for_timeout(1000)
    full = full_page()
    crop_self(page, full, "rules", "Show the six project rules")
    crop(page, full, "notes", "Investigation notes", "Data quality checks (Data Detective evidence)")
    crop_self(page, full, "dataquality", "Data quality checks (Data Detective evidence)")
    page.set_viewport_size({"width": WIDTH, "height": 1000})

    # --- Investigation
    select(page, "Investigation")
    full = full_page()
    crop(page, full, "risk", ".nt-hero", "Filter the evidence")
    crop(page, full, "filters", "Filter the evidence", "Event timeline")
    crop(page, full, "timeline", "Event timeline", "Rule-based alerts")
    crop(page, full, "investalert", "Rule-based alerts", "Recommended defensive actions")
    crop(page, full, "actions", "Recommended defensive actions", "Full event log")
    crop(page, full, "eventlog", "Full event log", "Event mix")
    crop(page, full, "eventmix", "Event mix", None)
    page.set_viewport_size({"width": WIDTH, "height": 1000})

    # --- Message Checker with a live prediction
    select(page, "Message Checker")
    page.get_by_label("Message text").fill("URGENT: your account will close today. Verify your password now.")
    page.wait_for_timeout(1500)
    full = full_page()
    crop(page, full, "message", ".nt-hero", "What the model learned")
    crop(page, full, "signals", "What the model learned", "Score every practice message")
    crop(page, full, "scored", "Score every practice message", None)
    page.set_viewport_size({"width": WIDTH, "height": 1000})

    # --- Incident Report
    select(page, "Incident Report")
    full = full_page()
    crop(page, full, "report", ".nt-hero", "Auto-generated findings")
    crop(page, full, "findings", "Auto-generated findings", "Report preview")
    crop(page, full, "reporttext", "Report preview", "Fictional practice logs", pad=8)
    page.set_viewport_size({"width": WIDTH, "height": 1000})

    (SHOTS / "captured.json").write_text(
        json.dumps(sorted(p.name for p in SHOTS.glob("*.png")), indent=2), encoding="utf-8"
    )
    browser.close()
