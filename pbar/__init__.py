"""pbar — A lightweight, zero-dependency progress bar library.

  import time
  from pbar import pbar

  # Drop-in iterator wrapper
  for item in pbar(items, style="braille", desc="Processing"):
      process(item)

  # Manual update mode
  with pbar(total=100, style="fill") as pb:
      for i in range(100):
          pb.update(1)
          time.sleep(0.01)

Available styles
----------------
Bar (determinate): fill, blocks, dots, arrow, pipe, triangle, hash, minimalist, braille
Spinner (indeterminate): spinner, dots_spinner, moon

For a live demo run:  python -m pbar
"""

__version__ = "1.0.0"
__all__ = ["pbar", "ProgressBar", "list_styles", "get_style"]

from .core import pbar, ProgressBar
from .styles import list_styles, get_style
