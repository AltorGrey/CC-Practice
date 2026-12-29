# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A small practice repo, not a packaged project: there is no build system, test suite, linter or README. The code is standalone Python scripts using the standard library, plus `openpyxl` (listed in `requirements.txt`, only needed for `--export`), run in a local `.venv` (git-ignored, Windows layout: `.venv\Scripts\python.exe`).

- `filament.py` — the one real tool: a CLI that computes the material cost of a 3D print. `material_cost()` and `grams_per_hour()` are pure functions; `main()` handles argparse, validation (via `parser.error`) and output. The optional `hours` argument adds print time and g/h throughput to the output. Every successful run appends a row (date, weight, price, cost) to `history.csv` (git-ignored, raw numbers); `--history` shows the last 10 on screen with alternating white/light-blue row stripes (black text, readable on any terminal theme) and a Total row; `--export` writes them to `history.xlsx` (git-ignored; bold+underlined headers, same row stripes, Total row of plain summed values, not formulas, so viewers that don't recalculate still show it; fit to one page wide).
- `hello.py` — a one-line permissions smoke test.
- `what is this*` (`.txt`, `.csv`, `.xlsx`, `.docx`) — unrelated sample/scratch data files (a Danish poem, a multiplication table); not used by any code.

## Commands

```powershell
.venv\Scripts\python.exe filament.py <weight_grams> <price_per_kg> [print_hours]
.venv\Scripts\python.exe filament.py 125 22.50 3.5   # example
.venv\Scripts\python.exe filament.py --history       # last 10 prints
.venv\Scripts\python.exe filament.py --export        # last 10 prints to history.xlsx
```

No tests exist; verify changes by running the script with sample arguments, including the error paths (negative weight/price, hours <= 0).

## Conventions

- Currency defaults to DKK.
- Show all amounts with 2 decimals, using "." as thousand separator and "," as decimal separator (e.g. `1.234,50`). If the decimals are `00`, omit them (e.g. `125`, not `125,00`).
- Default output language is English.
- Date format is `dd.mm.yyyy`.
- Always run the tool once before committing.
- Keep explanations short and add the reason behind them. Pitch them for someone who is a beginner with Claude, but adjust to your own evaluation of the user's current skill level.
- If a change is more than a minor fix, commit the current state first, before starting the change.
- When presenting a plan, start with a three-line plain-English summary, then the technical detail.
