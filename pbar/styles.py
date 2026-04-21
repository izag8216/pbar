"""Progress bar style definitions.

Each style defines the characters used to render a progress bar.
Styles are categorized as:
  - bar: classic progress bar with fill/empty characters
  - spinner: indeterminate animation for unknown total
  - braille: high-resolution Braille-based bar
"""

from typing import NamedTuple, List


class Style(NamedTuple):
    name: str
    category: str  # "bar", "spinner", "braille"
    fill: str = ""
    empty: str = ""
    left: str = ""
    right: str = ""
    frames: List[str] = []


# ---------------------------------------------------------------------------
# Bar styles (determinate progress)
# ---------------------------------------------------------------------------

STYLES = {
    "fill": Style(
        name="fill",
        category="bar",
        fill="\u2588",      # █ Full block
        empty="\u2591",     # ░ Light shade
    ),
    "blocks": Style(
        name="blocks",
        category="bar",
        fill="\u25A0",      # ■ Black square
        empty="\u25A1",     # □ White square
    ),
    "dots": Style(
        name="dots",
        category="bar",
        fill="\u25CF",      # ● Black circle
        empty="\u25CB",     # ○ White circle
    ),
    "arrow": Style(
        name="arrow",
        category="bar",
        fill=">",
        empty="-",
    ),
    "pipe": Style(
        name="pipe",
        category="bar",
        fill="|",
        empty=".",
    ),
    "triangle": Style(
        name="triangle",
        category="bar",
        fill="\u25B2",      # ▲ Black up-pointing triangle
        empty="\u25B3",     # △ White up-pointing triangle
    ),
    "hash": Style(
        name="hash",
        category="bar",
        fill="#",
        empty=".",
    ),
    "minimalist": Style(
        name="minimalist",
        category="bar",
        fill="=",
        empty=" ",
        left="[",
        right="]",
    ),
    # -----------------------------------------------------------------------
    # Braille style (determinate, high-resolution)
    # -----------------------------------------------------------------------
    "braille": Style(
        name="braille",
        category="braille",
        fill="",            # unused – custom renderer
        empty="",
    ),
    # -----------------------------------------------------------------------
    # Spinner styles (indeterminate)
    # -----------------------------------------------------------------------
    "spinner": Style(
        name="spinner",
        category="spinner",
        frames=["|", "/", "-", "\\"],
    ),
    "dots_spinner": Style(
        name="dots_spinner",
        category="spinner",
        frames=["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"],
    ),
    "moon": Style(
        name="moon",
        category="spinner",
        frames=["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘"],
    ),
}

# Braille Unicode block: U+2800 .. U+28FF
# Each character encodes a 2x3 dot grid:
#   dots 1-3 in left column, dots 4-6 in right column.
# We map progress 0..1 to a 2-character-wide "super-pixel" where each
# Braille char provides 2 vertical columns of 3 dots = 6 bits.
# For a bar of `width` chars we have `width * 2` columns and `3` rows.

BRAILLE_OFFSET = 0x2800
BRAILLE_DOT_MAP = [
    [0x01, 0x08],
    [0x02, 0x10],
    [0x04, 0x20],
]


def braille_bar(percent: float, width: int = 20) -> str:
    """Render a high-resolution Braille progress bar.

    percent: 0.0 .. 1.0
    width:   number of Braille characters wide
    """
    total_cols = width * 2
    filled_cols = int(percent * total_cols)
    result = []
    for char_idx in range(width):
        col_base = char_idx * 2
        code = 0
        for row in range(3):
            for sub_col in range(2):
                global_col = col_base + sub_col
                if global_col < filled_cols:
                    code |= BRAILLE_DOT_MAP[row][sub_col]
        result.append(chr(BRAILLE_OFFSET + code))
    return "".join(result)


def list_styles() -> List[str]:
    """Return all registered style names."""
    return list(STYLES.keys())


def get_style(name: str) -> Style:
    """Return a Style by name, raising ValueError if unknown."""
    if name not in STYLES:
        raise ValueError(
            f"Unknown style '{name}'. Available: {', '.join(list_styles())}"
        )
    return STYLES[name]
