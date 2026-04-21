"""Tests for pbar.core."""

import io
import time
from unittest.mock import patch
import pytest
from pbar.core import ProgressBar, pbar


class TestProgressBarBasics:
    def test_init_defaults(self):
        pb = ProgressBar(total=100)
        assert pb.total == 100
        assert pb._n == 0
        assert pb.desc == ""

    def test_init_with_iterable(self):
        items = [1, 2, 3]
        pb = ProgressBar(iterable=items)
        assert pb.total == 3

    def test_update_increments(self):
        pb = ProgressBar(total=100)
        with pb:
            pb.update(5)
            assert pb._n == 5
            pb.update(3)
            assert pb._n == 8

    def test_set_description(self):
        pb = ProgressBar(total=10)
        with pb:
            pb.set_description("working")
            assert pb.desc == "working"

    def test_close_idempotent(self):
        pb = ProgressBar(total=10)
        with pb:
            pass
        # second close should be safe
        pb.close()

    def test_iterable_wrapper(self):
        items = [10, 20, 30]
        result = []
        for x in ProgressBar(iterable=items, style="fill"):
            result.append(x)
        assert result == items

    def test_pbar_wrapper(self):
        items = ["a", "b", "c"]
        result = []
        for x in pbar(items, style="fill"):
            result.append(x)
        assert result == items

    def test_pbar_manual_mode(self):
        with pbar(total=5, style="fill") as pb:
            for _ in range(5):
                pb.update(1)
            assert pb._n == 5

    def test_fmt_time(self):
        assert ProgressBar._fmt_time(45.0) == "45s"
        assert ProgressBar._fmt_time(125.0) == "02:05"
        assert ProgressBar._fmt_time(3665.0) == "1:01:05"

    def test_no_iterable_raises(self):
        pb = ProgressBar(total=10)
        with pytest.raises(TypeError, match="not iterable"):
            next(iter(pb))

    def test_update_without_start_time(self):
        pb = ProgressBar(total=10)
        # update before __enter__ should not crash
        pb.update(1)
        assert pb._n == 1

    def test_maybe_refresh_no_start_time(self):
        pb = ProgressBar(total=10)
        pb._maybe_refresh()
        assert pb._n == 0


class TestProgressBarNonTTY:
    def test_silent_in_pipe(self):
        buf = io.StringIO()
        pb = ProgressBar(iterable=range(3), file=buf)
        for _ in pb:
            pass
        # Should not write anything when not a tty
        assert buf.getvalue() == ""


class TestProgressBarSpinner:
    def test_spinner_advances(self):
        buf = io.StringIO()
        pb = ProgressBar(total=5, style="spinner", file=buf, color=False)
        with patch.object(pb._renderer, "is_terminal", return_value=True):
            with pb:
                for _ in range(5):
                    pb.update(1)
        out = buf.getvalue()
        assert len(out) > 0


class TestProgressBarBraille:
    def test_braille_renders(self):
        buf = io.StringIO()
        pb = ProgressBar(total=10, style="braille", file=buf, color=False)
        with patch.object(pb._renderer, "is_terminal", return_value=True):
            with pb:
                for _ in range(10):
                    pb.update(1)
        out = buf.getvalue()
        assert "\u2800" in out or "\u283F" in out


class TestProgressBarFormats:
    def test_format_count_with_total(self):
        pb = ProgressBar(total=100)
        with pb:
            pb.update(42)
            assert pb._format_count() == "42/100 it"

    def test_format_count_without_total(self):
        pb = ProgressBar()
        with pb:
            pb.update(5)
            assert pb._format_count() == "5 it"

    def test_format_percent(self):
        pb = ProgressBar(total=100)
        with pb:
            pb.update(25)
            assert "25.0%" in pb._format_percent()

    def test_format_percent_no_total(self):
        pb = ProgressBar()
        assert pb._format_percent() == ""

    def test_format_eta_no_start(self):
        pb = ProgressBar(total=100)
        assert pb._format_eta() == "ETA: --:--"

    def test_format_eta_running(self):
        buf = io.StringIO()
        pb = ProgressBar(total=10, file=buf, color=False)
        with patch.object(pb._renderer, "is_terminal", return_value=True):
            with pb:
                pb.update(5)
                eta = pb._format_eta()
                assert eta.startswith("ETA:")

    def test_format_line_final(self):
        buf = io.StringIO()
        pb = ProgressBar(total=10, desc="test", file=buf, color=False)
        with patch.object(pb._renderer, "is_terminal", return_value=True):
            with pb:
                pb.update(10)
                line = pb._format_line(final=True)
                assert "test" in line


class TestProgressBarStyles:
    def test_fill_style(self):
        buf = io.StringIO()
        pb = ProgressBar(total=10, style="fill", file=buf, color=False)
        with patch.object(pb._renderer, "is_terminal", return_value=True):
            with pb:
                pb.update(5)
        out = buf.getvalue()
        assert len(out) > 0

    def test_blocks_style(self):
        buf = io.StringIO()
        pb = ProgressBar(total=10, style="blocks", file=buf, color=False)
        with patch.object(pb._renderer, "is_terminal", return_value=True):
            with pb:
                pb.update(5)
        assert len(buf.getvalue()) > 0

    def test_minimalist_style(self):
        buf = io.StringIO()
        pb = ProgressBar(total=10, style="minimalist", file=buf, color=False)
        with patch.object(pb._renderer, "is_terminal", return_value=True):
            with pb:
                pb.update(5)
        assert len(buf.getvalue()) > 0
