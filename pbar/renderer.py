"""Terminal rendering utilities.

Handles terminal width detection, ANSI escape sequences, TTY checks,
and dynamic line clearing for smooth progress bar updates.
"""

import os
import sys
import shutil
from typing import Optional, TextIO


class Renderer:
    """Low-level terminal output helper."""

    def __init__(self, file: Optional[TextIO] = None, color: bool = True):
        self.file = file or sys.stderr
        self._color = color and self._is_tty()
        self._last_line_len: int = 0

    # ------------------------------------------------------------------
    # TTY / capability detection
    # ------------------------------------------------------------------

    def _is_tty(self) -> bool:
        try:
            return self.file.isatty()
        except (AttributeError, OSError):
            return False

    def is_terminal(self) -> bool:
        """Return True if output is an interactive terminal."""
        return self._is_tty()

    @staticmethod
    def terminal_width(fallback: int = 80) -> int:
        """Return current terminal width in columns."""
        try:
            cols, _ = shutil.get_terminal_size(fallback=(fallback, 24))
            return cols
        except Exception:
            return fallback

    # ------------------------------------------------------------------
    # ANSI helpers
    # ------------------------------------------------------------------

    def _ansi(self, code: str) -> str:
        return f"\033[{code}m" if self._color else ""

    def bold(self, text: str) -> str:
        return f"{self._ansi('1')}{text}{self._ansi('0')}"

    def dim(self, text: str) -> str:
        return f"{self._ansi('2')}{text}{self._ansi('0')}"

    def color(self, text: str, fg: int) -> str:
        """256-color foreground (0-255)."""
        return f"{self._ansi(f'38;5;{fg}')}{text}{self._ansi('0')}"

    def green(self, text: str) -> str:
        return self.color(text, 82)

    def yellow(self, text: str) -> str:
        return self.color(text, 220)

    def cyan(self, text: str) -> str:
        return self.color(text, 51)

    def magenta(self, text: str) -> str:
        return self.color(text, 201)

    # ------------------------------------------------------------------
    # Line control
    # ------------------------------------------------------------------

    def clear_line(self) -> None:
        """Erase the previously drawn line and return cursor to column 0."""
        if self._color:
            self.file.write("\r\033[K")
        else:
            self.file.write("\r" + " " * self._last_line_len + "\r")

    def write(self, text: str) -> None:
        """Write text, tracking length for subsequent clears."""
        self.file.write(text)
        self._last_line_len = len(self._strip_ansi(text))

    def flush(self) -> None:
        self.file.flush()

    def finish(self) -> None:
        """Move to next line after progress completion."""
        self.file.write("\n")
        self._last_line_len = 0

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    @staticmethod
    def _strip_ansi(text: str) -> str:
        """Remove ANSI escape sequences for length calculation."""
        import re
        ansi_escape = re.compile(r"\033\[[0-9;]*m")
        return ansi_escape.sub("", text)

    def measure(self, text: str) -> int:
        """Return visible character width of text (ANSI stripped)."""
        return len(self._strip_ansi(text))
