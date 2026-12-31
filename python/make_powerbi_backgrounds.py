"""Draw the Power BI page backgrounds: soft color blobs with frosted glass panels.

Each panel sits exactly where a visual goes, so visuals can stay transparent.
The PNG versions are taken from the SVG files with Microsoft Edge or Chrome.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

from db import ROOT

OUT = ROOT / "powerbi" / "backgrounds"

# Panels as (x, y, width, height). "tile" is a raised clay KPI tile, "glass" a flat panel.
TILES = [("tile", 32 + i * 246, 88, 232, 104) for i in range(5)]
STRIP = ("glass", 32, 632, 1216, 56)
PAGES = {
    "1_overview": TILES + [("glass", 32, 208, 824, 408), ("glass", 872, 208, 376, 408), STRIP],
    "2_delivery_performance": [
        ("glass", 32, 88, 744, 256), ("glass", 32, 360, 744, 256), ("glass", 792, 88, 456, 528), STRIP],
    "3_root_cause": [
        ("glass", 32, 88, 640, 304), ("glass", 32, 408, 312, 208), ("glass", 360, 408, 312, 208),
        ("glass", 688, 88, 560, 256), ("glass", 688, 360, 560, 256), STRIP],
    "4_customer_impact": [
        ("glass", 32, 88, 744, 528), ("tile", 792, 88, 220, 104), ("tile", 1028, 88, 220, 104),
        ("glass", 792, 208, 456, 192), ("glass", 792, 416, 456, 200), STRIP],
    "5_recommendation": [
        ("glass", 32, 88, 640, 528), ("glass", 688, 88, 560, 256), ("glass", 688, 360, 560, 256), STRIP],
    "6_seller_detail": TILES[:4] + [("glass", 32, 208, 744, 408), ("glass", 792, 208, 456, 408), STRIP],
}


def panel(kind, x, y, w, h):
    if kind == "tile":
        return f"""
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#43342D" fill-opacity="0.75" filter="url(#puffy)"/>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="url(#clay)"/>
  <rect x="{x + 1}" y="{y + 1}" width="{w - 2}" height="{h - 2}" rx="21" fill="none" stroke="#FFF4E6" stroke-opacity="0.16"/>"""
    return f"""
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#15110F" fill-opacity="0.35" filter="url(#shadow)"/>
  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#FFF4E6" fill-opacity="0.08"/>
  <rect x="{x + 0.5}" y="{y + 0.5}" width="{w - 1}" height="{h - 1}" rx="19.5" fill="none" stroke="#FFF4E6" stroke-opacity="0.18"/>"""


def draw(panels):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <defs>
    <filter id="blob" color-interpolation-filters="sRGB" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="90"/></filter>
    <filter id="shadow" color-interpolation-filters="sRGB" x="-10%" y="-10%" width="120%" height="130%"><feGaussianBlur stdDeviation="10"/><feOffset dy="6"/></filter>
    <filter id="puffy" color-interpolation-filters="sRGB" x="-20%" y="-30%" width="140%" height="180%"><feDropShadow dx="0" dy="8" stdDeviation="8" flood-color="#0E0B09" flood-opacity="0.6"/></filter>
    <linearGradient id="clay" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FFF4E6" stop-opacity="0.09"/>
      <stop offset="0.45" stop-color="#FFF4E6" stop-opacity="0.03"/>
      <stop offset="1" stop-color="#0E0B09" stop-opacity="0.18"/>
    </linearGradient>
  </defs>
  <rect width="1280" height="720" fill="#1E1916"/>
  <circle cx="170" cy="120" r="210" fill="#E07A5F" fill-opacity="0.22" filter="url(#blob)"/>
  <circle cx="1130" cy="210" r="230" fill="#C9787F" fill-opacity="0.17" filter="url(#blob)"/>
  <circle cx="660" cy="690" r="230" fill="#E8955A" fill-opacity="0.11" filter="url(#blob)"/>{''.join(panel(*p) for p in panels)}
</svg>
"""


def find_browser():
    places = [
        shutil.which("msedge"), shutil.which("google-chrome"), shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ]
    return next((p for p in places if p and Path(p).exists()), None)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    for name, panels in PAGES.items():
        svg = OUT / f"{name}.svg"
        svg.write_text(draw(panels), encoding="utf-8")
        if browser:
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
                subprocess.run(
                    [browser, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profile}",
                     "--window-size=1280,720", f"--screenshot={svg.with_suffix('.png')}", svg.as_uri()],
                    check=True, capture_output=True, timeout=60,
                )
        print(f"Wrote {name}")
    if not browser:
        print("No Edge or Chrome found, so only the SVG files were written.")


if __name__ == "__main__":
    main()
