---
session_id: "yusaku-20260421-195800"
phase: "2"
created: "2026-04-21T19:58:00+09:00"
---

# pbar -- CLI Progress Bar Library with Multiple Styles

## Overview

| Field | Value |
|-------|-------|
| **Project Name** | pbar |
| **Type** | Library + CLI |
| **Language** | Python 3.9+ |
| **Dependencies** | Zero (stdlib only) |
| **License** | MIT |
| **Target** | CLI tool developers, data pipeline builders, script authors |

## Problem Statement

Every CLI script reinvents progress bars poorly with ad-hoc print loops. Existing libraries (tqdm, ora) are powerful but offer limited visual variety and often feel heavy for simple scripts. Developers want lightweight, beautiful progress indication with multiple aesthetic choices -- without adding dependencies.

## Solution

A zero-dependency Python progress bar library offering 10+ visual styles, usable as a drop-in iterator wrapper or context manager. Includes a CLI demo command to preview all styles.

## Core Features

### Library API
- `pbar(iterable, **kwargs)` -- drop-in iterator wrapper
- `pbar(total=100, **kwargs)` -- manual update mode (context manager)
- Styles: `fill`, `blocks`, `dots`, `spinner`, `braille`, `arrow`, `pipe`, `triangle`, `hash`, `minimalist`
- Configurable: `desc`, `width`, `unit`, `show_percent`, `show_count`, `color` (ANSI)
- Graceful fallback: non-TTY environments show nothing (no clutter in pipes)

### CLI
- `pbar demo` -- animated showcase of all styles
- `pbar demo --style blocks` -- single style preview
- `python -m pbar.demo` -- equivalent entry point

## Architecture

```
pbar/
  __init__.py       # Public API: pbar(), styles registry
  core.py           # ProgressBar class, update logic, rendering
  styles.py         # Style definitions (characters, animation frames)
  renderer.py       # Terminal width detection, ANSI color, TTY check
  demo.py           # CLI demo command
  __main__.py       # python -m pbar
```

## Milestones

### M1: Core Library
- ProgressBar class with manual update
- 10 style renderers
- Iterator wrapper API
- Terminal width / TTY detection

### M2: Polish & CLI
- Demo CLI command
- ANSI color support
- Graceful non-TTY fallback
- 80%+ test coverage

### M3: Packaging
- setup.py + pyproject.toml
- README with SVG header
- MIT license
- GitHub Actions CI (test matrix 3.9-3.13)

## API Specification

```python
from pbar import pbar
import time

# Drop-in wrapper
for item in pbar(items, style="braille", desc="Processing"):
    process(item)

# Manual mode
with pbar(total=100, style="fill") as pb:
    for i in range(100):
        pb.update(1)
        time.sleep(0.01)

# Custom config
for item in pbar(items, style="blocks", width=50, show_percent=True):
    pass
```

## Design Decisions

- **Zero deps**: stdlib only (`os`, `sys`, `shutil`, `time`, `threading`)
- **No colorama**: raw ANSI codes, standard in modern terminals
- **Thread-safe**: `threading.Lock` on update
- **Width auto-detect**: `shutil.get_terminal_size()`

## Quality Gates

- [ ] All 10 styles render correctly in terminal
- [ ] Test coverage >= 80%
- [ ] Type hints throughout
- [ ] mypy --strict passes
- [ ] Works on macOS/Linux (Windows via WSL/standard ANSI)
- [ ] README header SVG is original, no external dependencies
- [ ] No broken image links in README
