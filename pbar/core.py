"""Core progress bar implementation.

Provides the main `ProgressBar` class and the convenience `pbar()` wrapper.
"""

import sys
import time
import threading
from typing import Any, Iterable, Optional, TextIO, TypeVar, Generic, Iterator, Union

from .styles import Style, get_style, braille_bar
from .renderer import Renderer

T = TypeVar("T")


class ProgressBar(Generic[T]):
    """A terminal progress bar with multiple visual styles.

    Use as an iterator wrapper:

        for item in ProgressBar(items, style="fill"):
            process(item)

    Or as a manual-update context manager:

        with ProgressBar(total=100, style="braille") as pb:
            for i in range(100):
                pb.update(1)
    """

    def __init__(
        self,
        iterable: Optional[Iterable[T]] = None,
        total: Optional[int] = None,
        style: str = "fill",
        desc: Optional[str] = None,
        width: int = 40,
        file: Optional[TextIO] = None,
        color: bool = True,
        unit: str = "it",
        show_percent: bool = True,
        show_count: bool = True,
        show_eta: bool = True,
        min_interval: float = 0.05,
    ):
        self.iterable = iterable
        self.total = total if total is not None else (len(iterable) if iterable is not None else None)  # type: ignore[arg-type]
        self.desc = desc or ""
        self.width = max(1, width)
        self.unit = unit
        self.show_percent = show_percent
        self.show_count = show_count
        self.show_eta = show_eta
        self.min_interval = min_interval

        self._style: Style = get_style(style)
        self._renderer = Renderer(file=file, color=color)

        self._n: int = 0
        self._last_print_n: int = 0
        self._start_time: Optional[float] = None
        self._last_print_time: Optional[float] = None
        self._lock = threading.Lock()
        self._finished = False
        self._spinner_idx = 0

    # ------------------------------------------------------------------
    # Context manager
    # ------------------------------------------------------------------

    def __enter__(self) -> "ProgressBar[T]":
        self._start_time = time.perf_counter()
        self._last_print_time = self._start_time
        return self

    def __exit__(
        self,
        exc_type: Optional[type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[Any],
    ) -> None:
        self.close()

    # ------------------------------------------------------------------
    # Iterator wrapper
    # ------------------------------------------------------------------

    def __iter__(self) -> Iterator[T]:
        if self.iterable is None:
            raise TypeError("ProgressBar is not iterable (no iterable provided)")
        with self:
            for item in self.iterable:
                yield item
                self.update(1)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def update(self, n: int = 1) -> None:
        """Increment the progress counter by *n*."""
        with self._lock:
            self._n += n
            self._maybe_refresh()

    def set_description(self, desc: str) -> None:
        """Update the description prefix dynamically."""
        with self._lock:
            self.desc = desc
            self._refresh()

    def close(self) -> None:
        """Finalize the bar and move to a new line."""
        with self._lock:
            if self._finished:
                return
            self._finished = True
            self._refresh(final=True)
            if self._renderer.is_terminal():
                self._renderer.finish()

    # ------------------------------------------------------------------
    # Refresh logic
    # ------------------------------------------------------------------

    def _maybe_refresh(self) -> None:
        if self._last_print_time is None:
            return
        now = time.perf_counter()
        if now - self._last_print_time < self.min_interval:
            # Force refresh if we hit total
            if self.total and self._n >= self.total:
                pass
            else:
                return
        self._refresh()
        self._last_print_time = now
        self._last_print_n = self._n

    def _refresh(self, final: bool = False) -> None:
        if not self._renderer.is_terminal():
            return  # silent in pipes

        line = self._format_line(final=final)
        self._renderer.clear_line()
        self._renderer.write(line)
        self._renderer.flush()

    # ------------------------------------------------------------------
    # Formatting
    # ------------------------------------------------------------------

    def _format_line(self, final: bool = False) -> str:
        parts: list[str] = []

        # Description
        if self.desc:
            parts.append(self._renderer.bold(self.desc))

        # Bar or spinner
        if self._style.category == "spinner":
            parts.append(self._format_spinner())
        else:
            parts.append(self._format_bar())

        # Metrics
        metrics: list[str] = []
        if self.show_count:
            metrics.append(self._format_count())
        if self.show_percent and self.total:
            metrics.append(self._format_percent())
        if self.show_eta and self.total and not final:
            metrics.append(self._format_eta())

        if metrics:
            parts.append(" | " + " | ".join(metrics))

        return "  ".join(parts)

    def _format_bar(self) -> str:
        if self.total:
            pct = min(1.0, self._n / self.total)
        else:
            pct = 0.0

        if self._style.category == "braille":
            bar = braille_bar(pct, width=self.width)
            return self._renderer.cyan(bar)

        filled_len = int(self.width * pct)
        empty_len = self.width - filled_len

        bar = (
            self._style.left
            + self._style.fill * filled_len
            + self._style.empty * empty_len
            + self._style.right
        )

        # Color by progress stage
        if pct >= 1.0:
            return self._renderer.green(bar)
        elif pct >= 0.5:
            return self._renderer.yellow(bar)
        else:
            return self._renderer.cyan(bar)

    def _format_spinner(self) -> str:
        frames = self._style.frames
        frame = frames[self._spinner_idx % len(frames)]
        self._spinner_idx += 1
        return self._renderer.magenta(frame)

    def _format_count(self) -> str:
        if self.total:
            return f"{self._n}/{self.total} {self.unit}"
        return f"{self._n} {self.unit}"

    def _format_percent(self) -> str:
        if not self.total:
            return ""
        pct = 100 * min(1.0, self._n / self.total)
        return f"{pct:5.1f}%"

    def _format_eta(self) -> str:
        if not self._start_time or not self.total or self._n == 0:
            return "ETA: --:--"
        elapsed = time.perf_counter() - self._start_time
        rate = self._n / elapsed
        remaining = (self.total - self._n) / rate
        return f"ETA: {self._fmt_time(remaining)}"

    @staticmethod
    def _fmt_time(seconds: float) -> str:
        if seconds < 60:
            return f"{int(seconds):02d}s"
        elif seconds < 3600:
            m, s = divmod(int(seconds), 60)
            return f"{m:02d}:{s:02d}"
        else:
            h, rem = divmod(int(seconds), 3600)
            m, s = divmod(rem, 60)
            return f"{h:d}:{m:02d}:{s:02d}"


# ------------------------------------------------------------------
# Convenience wrapper
# ------------------------------------------------------------------

def pbar(
    iterable: Optional[Iterable[T]] = None,
    total: Optional[int] = None,
    *,
    style: str = "fill",
    desc: Optional[str] = None,
    width: int = 40,
    file: Optional[TextIO] = None,
    color: bool = True,
    unit: str = "it",
    show_percent: bool = True,
    show_count: bool = True,
    show_eta: bool = True,
    min_interval: float = 0.05,
) -> ProgressBar[T]:
    """Create a ProgressBar — drop-in replacement for loops.

    Examples
    --------
    >>> for item in pbar(items, style="braille"):
    ...     process(item)

    >>> with pbar(total=100, style="fill") as pb:
    ...     for i in range(100):
    ...         pb.update(1)
    """
    return ProgressBar(
        iterable=iterable,
        total=total,
        style=style,
        desc=desc,
        width=width,
        file=file,
        color=color,
        unit=unit,
        show_percent=show_percent,
        show_count=show_count,
        show_eta=show_eta,
        min_interval=min_interval,
    )
