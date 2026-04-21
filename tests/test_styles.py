"""Tests for pbar.styles."""

import pytest
from pbar.styles import Style, get_style, list_styles, braille_bar, STYLES


class TestStyleRegistry:
    def test_list_styles_returns_names(self):
        names = list_styles()
        assert isinstance(names, list)
        assert len(names) >= 10
        assert "fill" in names
        assert "braille" in names
        assert "spinner" in names

    def test_get_style_fill(self):
        s = get_style("fill")
        assert s.name == "fill"
        assert s.category == "bar"
        assert s.fill == "\u2588"
        assert s.empty == "\u2591"

    def test_get_style_braille(self):
        s = get_style("braille")
        assert s.category == "braille"

    def test_get_style_spinner(self):
        s = get_style("spinner")
        assert s.category == "spinner"
        assert len(s.frames) == 4

    def test_get_style_unknown_raises(self):
        with pytest.raises(ValueError, match="Unknown style"):
            get_style("not_a_style")


class TestBrailleBar:
    def test_zero_percent(self):
        bar = braille_bar(0.0, width=10)
        assert len(bar) == 10
        assert all(c == "\u2800" for c in bar)

    def test_full_percent(self):
        bar = braille_bar(1.0, width=10)
        assert len(bar) == 10
        # All 6 dots filled => U+283F (0x2800 + 0x3F)
        assert all(c == "\u283F" for c in bar)

    def test_half_percent(self):
        bar = braille_bar(0.5, width=10)
        assert len(bar) == 10
        # width=10, total_cols=20, filled_cols=10
        # char_idx 0..4 have at least some dots, 5..9 are blank
        non_blank = sum(1 for c in bar if c != "\u2800")
        assert non_blank == 5

    def test_various_widths(self):
        for w in [1, 5, 20, 100]:
            bar = braille_bar(0.3, width=w)
            assert len(bar) == w

    def test_partial_character(self):
        # width=2, total_cols=4, filled_cols=1
        # Only the very first dot should be on
        bar = braille_bar(0.25, width=2)
        assert len(bar) == 2
        # First char should have some dots, second should be blank
        assert bar[0] != "\u2800"
        assert bar[1] == "\u2800"
