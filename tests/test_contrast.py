"""WCAG 2.1 contrast checks on the CSS colour tokens, in both themes.

Automated page scanners can't reliably measure text inside inline SVG diagrams, so this
verifies every foreground/background pairing the stylesheet uses directly from the tokens.
"""

import re
from pathlib import Path

import pytest

CSS = (Path(__file__).resolve().parent.parent / "static" / "css" / "site.css").read_text()

# (foreground, background, minimum ratio)
PAIRS = [
    ("text", "bg", 4.5), ("text", "surface", 4.5), ("text", "surface-2", 4.5),
    ("muted", "bg", 4.5), ("muted", "surface", 4.5), ("muted", "surface-2", 4.5),
    ("accent", "bg", 4.5), ("accent", "surface", 4.5),
    ("accent-strong", "bg", 4.5),
    ("on-accent", "accent", 4.5), ("on-accent", "accent-strong", 4.5),
    ("text", "accent-soft", 4.5),            # stack tags, diagram accent nodes
    ("badge-text", "badge-bg", 4.5), ("text", "badge-bg", 4.5),
    ("prompt", "bg", 4.5), ("prompt", "surface", 4.5),   # prompts, h2 headings
    ("on-accent", "prompt", 4.5),                        # active nav, status bar tag
    ("accent", "surface-2", 4.5), ("text", "surface-2", 4.5),  # status bar links/text
    ("accent", "accent-soft", 4.5),
    ("focus", "bg", 3.0), ("focus", "surface", 3.0),  # non-text UI contrast
]


def tokens(block_selector: str) -> dict[str, str]:
    block = re.search(re.escape(block_selector) + r"\s*\{(.*?)\}", CSS, re.S).group(1)
    return dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})", block))


def luminance(hex_colour: str) -> float:
    rgb = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


THEMES = {
    "light": tokens(":root"),
    "dark": tokens(':root[data-theme="dark"]'),
}


def test_dark_tokens_match_media_query_block():
    media = tokens(':root:not([data-theme="light"])')
    assert media == THEMES["dark"], "dark tokens must be identical in both dark-mode blocks"


@pytest.mark.parametrize("theme", THEMES)
@pytest.mark.parametrize("fg,bg,minimum", PAIRS)
def test_contrast(theme, fg, bg, minimum):
    t = THEMES[theme]
    r = ratio(t[fg], t[bg])
    assert r >= minimum, f"{theme}: --{fg} {t[fg]} on --{bg} {t[bg]} = {r:.2f}:1 (< {minimum})"
