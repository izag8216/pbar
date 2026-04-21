"""Tests for pbar.demo."""

import sys
from unittest.mock import patch
from pbar.demo import run_demo, main, demo_style
from pbar.styles import list_styles


class TestDemoStyle:
    def test_demo_style_bar(self):
        # Should not raise
        demo_style("fill", duration=0.01)

    def test_demo_style_spinner(self):
        demo_style("spinner", duration=0.01)

    def test_demo_style_braille(self):
        demo_style("braille", duration=0.01)


class TestRunDemo:
    def test_run_demo_all(self, capsys):
        from argparse import Namespace
        args = Namespace(style=None, duration=0.01)
        run_demo(args)
        captured = capsys.readouterr()
        assert "pbar" in captured.out or "Done" in captured.out

    def test_run_demo_single_style(self, capsys):
        from argparse import Namespace
        args = Namespace(style="fill", duration=0.01)
        run_demo(args)
        captured = capsys.readouterr()
        assert "fill" in captured.out or "Done" in captured.out

    def test_run_demo_invalid_style(self, capsys):
        from argparse import Namespace
        args = Namespace(style="bad_style", duration=0.01)
        run_demo(args)
        captured = capsys.readouterr()
        assert "skip" in captured.err


class TestMain:
    def test_main_runs(self):
        with patch("sys.argv", ["pbar-demo"]):
            main()

    def test_main_with_style(self):
        with patch("sys.argv", ["pbar-demo", "--style", "fill", "--duration", "0.01"]):
            main()

    def test_main_entry_point(self):
        from pbar.__main__ import main as entry_main
        with patch("sys.argv", ["pbar-demo", "--duration", "0.01"]):
            entry_main()
