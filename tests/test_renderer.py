"""Tests for pbar.renderer."""

import sys
import io
from unittest.mock import patch
from pbar.renderer import Renderer


class TestRenderer:
    def test_is_terminal_false_on_stringio(self):
        buf = io.StringIO()
        r = Renderer(file=buf, color=True)
        assert not r.is_terminal()

    def test_measure_strips_ansi(self):
        r = Renderer(file=io.StringIO(), color=True)
        colored = r.green("hello")
        assert r.measure(colored) == 5

    def test_bold_adds_ansi(self):
        buf = io.StringIO()
        r = Renderer(file=buf, color=True)
        # Force _color on even though StringIO is not a tty
        r._color = True
        text = r.bold("x")
        assert "\033[" in text

    def test_color_disabled_when_not_tty(self):
        buf = io.StringIO()
        r = Renderer(file=buf, color=True)
        # StringIO is not a tty, so color should be disabled
        assert not r._color

    def test_terminal_width_positive(self):
        w = Renderer.terminal_width()
        assert isinstance(w, int)
        assert w >= 20

    def test_write_tracks_length(self):
        buf = io.StringIO()
        r = Renderer(file=buf)
        r.write("hello")
        assert r._last_line_len == 5

    def test_clear_line_writes_carriage_return(self):
        buf = io.StringIO()
        r = Renderer(file=buf)
        r.write("test")
        r.clear_line()
        output = buf.getvalue()
        assert "\r" in output

    def test_finish_writes_newline(self):
        buf = io.StringIO()
        r = Renderer(file=buf)
        r.finish()
        assert buf.getvalue() == "\n"

    def test_color_methods(self):
        buf = io.StringIO()
        r = Renderer(file=buf)
        r._color = True
        assert "\033[" in r.dim("x")
        assert "\033[" in r.cyan("x")
        assert "\033[" in r.green("x")
        assert "\033[" in r.yellow("x")
        assert "\033[" in r.magenta("x")

    def test_strip_ansi(self):
        raw = "\033[38;5;82mhello\033[0m"
        assert Renderer._strip_ansi(raw) == "hello"

    def test_ansi_returns_empty_when_no_color(self):
        buf = io.StringIO()
        r = Renderer(file=buf, color=False)
        assert r._ansi("1") == ""
