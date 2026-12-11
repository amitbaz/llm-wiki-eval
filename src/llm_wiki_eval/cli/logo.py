"""The logo drawn with half-block characters.

One page with a face: the left half is the Raw Source, the right half is the Article, and the mouth
is the verdict (docs/brand/README.md).
"""

from typing import Literal

from rich.style import Style
from rich.text import Text

State = Literal["reading", "supported", "unsupported"]

GREEN = "#17866B"
CREAM = "#FFF1CF"
ORANGE = "#FF6B3D"
"""Only for an unsupported result."""

WIDTH, HEIGHT = 14, 6
_COLOURS = {"G": GREEN, "C": CREAM, "O": ORANGE}
_PAGE = (
    "..GGGGGGGGGG..",
    ".GGGGGGCCCCCG.",
    *("GGGGGGGCCCCCCG",) * 9,
    "GGGGGGGGGGGGGG",
)
_SPLIT = 7  # first column of the Article half
_CHECK = (
    *((9, 6), (10, 6), (3, 7), (4, 7), (8, 7), (9, 7), (4, 8), (5, 8), (7, 8), (8, 8)),
    *((5, 9), (6, 9), (7, 9)),
)
_SQUIGGLE = ((7, 8), (8, 7), (9, 8), (10, 7), (11, 8))


def draw(state: State, look: int = 0, *, blink: bool = False) -> Text:
    """The face, `WIDTH` by `HEIGHT`. `look` is -1 for the source side, 1 for the Article side."""
    pixels = [list(row) for row in _PAGE]

    def mark(x: int, y: int) -> None:
        pixels[y][x] = "C" if x < _SPLIT else "G"

    for y in (4,) if blink else (3, 4):
        for x in (3, 4, 9, 10):
            mark(x + look, y)
    if state == "supported":
        for x, y in _CHECK:
            mark(x, y)
    elif state == "unsupported":
        for x in range(2, 6):
            mark(x, 8)
        for x, y in _SQUIGGLE:
            pixels[y][x] = "O"
    else:
        for x in range(5, 9):
            mark(x, 8)

    face = Text(no_wrap=True)
    for row in range(0, len(pixels), 2):
        if row:
            face.append("\n")
        for top, bottom in zip(pixels[row], pixels[row + 1], strict=True):
            face.append(*_cell(_COLOURS.get(top), _COLOURS.get(bottom)))
    return face


def _cell(top: str | None, bottom: str | None) -> tuple[str, Style]:
    if top is None:
        return ("▄", Style(color=bottom)) if bottom else (" ", Style())
    return "▀", Style(color=top, bgcolor=bottom)
