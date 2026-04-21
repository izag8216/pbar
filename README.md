<img src="assets/header.svg" width="100%" alt="pbar header">

<div align="center">

[![PyPI](https://img.shields.io/pypi/v/pbar-cli?style=flat-square&color=blue)](https://pypi.org/project/pbar-cli/)
[![Python](https://img.shields.io/badge/python-3.9+-blue.svg?style=flat-square)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg?style=flat-square)](LICENSE)
[![Tests](https://img.shields.io/github/actions/workflow/status/izag8216/pbar/ci.yml?style=flat-square&label=tests)](https://github.com/izag8216/pbar/actions)
[![Coverage](https://img.shields.io/badge/coverage-80%25-brightgreen.svg?style=flat-square)]()

**Lightweight, zero-dependency progress bar library with 10+ visual styles.**

[Installation](#installation) · [Usage](#usage) · [Styles](#styles) · [Demo](#demo)

</div>

---

## Features

- **Zero dependencies** — stdlib only, no external packages
- **10+ built-in styles** — fill, blocks, dots, braille, spinner, moon, and more
- **Drop-in wrapper** — replace `for x in items:` with `for x in pbar(items):`
- **Manual mode** — context-manager for non-iterable loops
- **TTY aware** — silent in pipes, animated in terminals
- **Thread-safe** — lock-protected updates
- **Type-hinted** — fully typed, mypy --strict clean

## Installation

```bash
pip install pbar-cli
```

Or install from source:

```bash
git clone https://github.com/izag8216/pbar.git
cd pbar
pip install -e ".[dev]"
```

## Usage

### Iterator Wrapper

```python
from pbar import pbar

for item in pbar(items, style="braille", desc="Processing"):
    process(item)
```

### Manual Update

```python
from pbar import pbar
import time

with pbar(total=100, style="fill") as pb:
    for i in range(100):
        pb.update(1)
        time.sleep(0.01)
```

### Quick Start

```python
from pbar import pbar

# Default fill style
for x in pbar(range(1000)):
    pass

# With description
for x in pbar(files, desc="Uploading"):
    upload(x)
```

## Styles

| Style | Preview | Category |
|-------|---------|----------|
| `fill` | `████████░░` | bar |
| `blocks` | `■■■■■■□□□□` | bar |
| `dots` | `●●●●●○○○○○` | bar |
| `arrow` | `>>>>>>----` | bar |
| `pipe` | `||||||....` | bar |
| `triangle` | `▲▲▲▲▲△△△△△` | bar |
| `hash` | `######....` | bar |
| `minimalist` | `[====>    ]` | bar |
| `braille` | `⣿⣿⣿⣿⣿⣀⣀⣀⣀⣀` | bar |
| `spinner` | `\|/-\` | spinner |
| `dots_spinner` | `⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏` | spinner |
| `moon` | `🌑🌒🌓🌔🌕🌖🌗🌘` | spinner |

## Demo

See all styles in action:

```bash
python -m pbar
```

Or preview a single style:

```bash
python -m pbar --style braille
```

## API Reference

```python
pbar(
    iterable=None,
    total=None,
    *,
    style="fill",
    desc=None,
    width=40,
    file=None,
    color=True,
    unit="it",
    show_percent=True,
    show_count=True,
    show_eta=True,
    min_interval=0.05,
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `iterable` | `Iterable` | `None` | Items to iterate over |
| `total` | `int` | `None` | Total number of steps |
| `style` | `str` | `"fill"` | Visual style name |
| `desc` | `str` | `None` | Description prefix |
| `width` | `int` | `40` | Bar width in characters |
| `file` | `TextIO` | `stderr` | Output stream |
| `color` | `bool` | `True` | Enable ANSI colors |
| `unit` | `str` | `"it"` | Unit label |
| `show_percent` | `bool` | `True` | Show percentage |
| `show_count` | `bool` | `True` | Show count/total |
| `show_eta` | `bool` | `True` | Show estimated time |

## License

MIT License. See [LICENSE](LICENSE) for details.

## Contributing

Contributions welcome! Please open an issue or pull request on [GitHub](https://github.com/izag8216/pbar).
