#!/usr/bin/env python3
"""Regenerate brand.json from the files under logos/, colors/, and guidelines/.

Run from the repo root after adding or renaming assets:  python3 scripts/build_manifest.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = "https://isomer-ai.github.io/brand/"
RAW = "https://raw.githubusercontent.com/isomer-ai/brand/main/"

COLORS = [
    {"name": "Isomer Blue", "token": "isomer-blue", "role": "primary",
     "hex": "#000441", "rgb": [0, 4, 65], "cmyk": [97, 99, 38, 45], "pantone": "2766 C"},
    {"name": "Accent Purple", "token": "accent-purple", "role": "accent",
     "hex": "#776DEB", "rgb": [119, 109, 235], "cmyk": [70, 60, 0, 0], "pantone": "7456 C"},
    {"name": "Light Purple", "token": "light-purple", "role": "accent",
     "hex": "#9188F5", "rgb": [145, 136, 245], "cmyk": [48, 48, 0, 0], "pantone": "7446 C"},
    {"name": "Secondary Orange", "token": "secondary-orange", "role": "secondary",
     "hex": "#FFA574", "rgb": [255, 165, 116], "cmyk": [0, 45, 61, 0], "pantone": "1565 C"},
    {"name": "Light Gray", "token": "light-gray", "role": "background",
     "hex": "#F8F6FF", "rgb": [248, 246, 255], "cmyk": [2, 2, 0, 0], "pantone": "663 C"},
    {"name": "White", "token": "white", "role": "background",
     "hex": "#FFFFFF", "rgb": [255, 255, 255], "cmyk": [0, 0, 0, 0], "pantone": "1-1 C"},
]

TINTS = {
    "isomer-blue": {"100": "#000441", "70": "#4D507A", "60": "#66688D", "50": "#8082A0", "40": "#999BB3"},
    "accent-purple": {"100": "#776DEB", "80": "#9188F5", "60": "#ADA7F3", "45": "#C2BDF6"},
}

TYPOGRAPHY = {
    "rule": "Titles and headlines in Fustat; body text in Inter; labels and metadata in IBM Plex Mono.",
    "titles": {
        "family": "Fustat",
        "use": "Titles, headlines and display numbers",
        "source": "Google Fonts",
        "url": "https://fonts.google.com/specimen/Fustat",
        "css_import": "https://fonts.googleapis.com/css2?family=Fustat:wght@200..800&display=swap",
        "fallback": "system-ui, -apple-system, 'Segoe UI', sans-serif",
    },
    "body": {
        "family": "Inter",
        "use": "Body text, UI, buttons, tables and captions",
        "source": "Google Fonts",
        "url": "https://fonts.google.com/specimen/Inter",
        "css_import": "https://fonts.googleapis.com/css2?family=Inter:wght@300..800&display=swap",
        "fallback": "system-ui, -apple-system, 'Segoe UI', sans-serif",
    },
    "labels": {
        "family": "IBM Plex Mono",
        "use": "Labels, step numbers, metadata, footer titles and code",
        "source": "Google Fonts",
        "url": "https://fonts.google.com/specimen/IBM+Plex+Mono",
        "css_import": "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&display=swap",
        "fallback": "ui-monospace, 'SF Mono', Menlo, monospace",
    },
    "css_import": "https://fonts.googleapis.com/css2?family=Fustat:wght@200..800&family=Inter:wght@300..800&family=IBM+Plex+Mono:wght@400;500&display=swap",
}

# Screen-only rules taken from isomer.ai. Kept apart from COLORS, which is the print-matched palette.
UI = {
    "colors": [
        {"name": "Purple Ink", "token": "purple-ink", "hex": "#5B50D6", "use": "Purple text and links on light backgrounds"},
        {"name": "Line", "token": "line", "hex": "#E6E3F8", "use": "Borders and dividers on light backgrounds"},
        {"name": "Night", "token": "night", "hex": "#04072B", "use": "Dark page background"},
        {"name": "Night Surface", "token": "night-surface", "hex": "#0B0F3D", "use": "Cards and panels on dark"},
        {"name": "Night Line", "token": "night-line", "hex": "#1F2458", "use": "Borders on dark"},
        {"name": "Night Ink", "token": "night-ink", "hex": "#F2F0FF", "use": "Text on dark"},
        {"name": "Night Muted", "token": "night-muted", "hex": "#A9ABC8", "use": "Secondary text on dark"},
    ],
    "shape": {
        "radius_sm": "4px",
        "radius": "8px",
        "shadow": "none",
        "rules": [
            "Use a 4px radius by default: buttons, chips, tags, inputs and small tiles.",
            "Use 8px for cards and large panels. Never go above 8px.",
            "No pills: no fully rounded buttons, chips, tags, toggles or segmented controls.",
            "Use 50% only for small dots, status marks, checkmarks and numbered step markers.",
            "No drop shadows. Separate surfaces with a 1px line border.",
        ],
    },
    "labels": {
        "rules": [
            "Use eyebrows sparingly. Most headlines stand on their own, with no label above them.",
            "When an eyebrow earns its place, such as the provenance line on a case study, set it at 12-13px, uppercase, with 0.08-0.1em tracking, in Blue 70 or Purple 80 on dark, led by a short 2px purple rule.",
            "Set labels, step numbers and metadata in IBM Plex Mono.",
        ],
    },
}

NAME = re.compile(r"isomer-(logo-horiz|logo-vert|logomark)-(color|solid|monochrome)-(.+)")
LAYOUT = {"logo-horiz": "horizontal", "logo-vert": "vertical", "logomark": "mark"}
USE_ON = {"dark-bg": "dark", "transp-dark-bg": "dark", "white-bg": "light",
          "transp-white-bg": "light", "dark": "light", "light": "dark"}


def logos():
    out = {}
    for f in sorted((ROOT / "logos" / "web" / "svg").glob("*.svg")):
        m = NAME.fullmatch(f.stem)
        layout, style, rest = m.groups()
        variant = {
            "id": f.stem,
            "layout": LAYOUT[layout],
            "style": style,
            "transparency": rest.startswith("transp-") or style == "monochrome",
            "use_on": USE_ON[rest],
            "files": {},
        }
        for medium in ("web", "print"):
            for ext in ("svg", "png", "pdf", "ai"):
                p = ROOT / "logos" / medium / ext / f"{f.stem}.{ext}"
                if p.exists():
                    rel = p.relative_to(ROOT).as_posix()
                    variant["files"].setdefault(medium, {})[ext] = PAGES + rel
        out[f.stem] = variant
    return list(out.values())


manifest = {
    "name": "Isomer",
    "legal_name": "Isomer AI, Inc.",
    "website": "https://isomer.ai",
    "tagline": "Built for insurance.",
    "description": "Claims risk detection for commercial insurance.",
    "base_url": PAGES,
    "raw_base_url": RAW,
    "colors": COLORS,
    "tints": TINTS,
    "typography": TYPOGRAPHY,
    "ui": UI,
    "logo_defaults": {
        "light_background": "isomer-logo-horiz-color-white-bg",
        "dark_background": "isomer-logo-horiz-color-dark-bg",
        "favicon_or_avatar": "isomer-logomark-color-white-bg",
    },
    "logos": logos(),
    "palette_files": {
        "rgb": {"ase": PAGES + "colors/rgb/isomer-colors-rgb.ase", "ai": PAGES + "colors/rgb/isomer-colors-rgb.ai"},
        "cmyk": {"ase": PAGES + "colors/cmyk/isomer-colors-cmyk.ase", "ai": PAGES + "colors/cmyk/isomer-colors-cmyk.ai"},
    },
    "guideline_pdf": PAGES + "guidelines/isomer-design-guideline.pdf",
    "tokens_css": PAGES + "tokens.css",
}

(ROOT / "brand.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(f"brand.json: {len(manifest['logos'])} logo variants")
