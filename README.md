# Palette Lab

Palette Lab is a small web application for exploring harmonious color combinations.
Generate a new palette, lock the shades you want to keep, and save named palettes
to a local SQLite database.

## Features

- Generate 3–8 color palettes using analogous, complementary, and triadic hue
  relationships.
- Lock individual colors so randomization preserves them.
- Save, reopen, list, and delete palettes.
- Persist saved palettes and lock state in SQLite.
- Use a responsive interface with no external API dependency.

## Run locally

Requires Python 3.10 or later.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python run.py
```

Open `http://127.0.0.1:5000`. The SQLite file is created at `instance/palettes.sqlite3` and starts with four
synthetic example palettes. Set `PALETTE_DATABASE` to use another database path.

## Run checks

```powershell
ruff check .
pytest -q
```

Detailed scenarios and current test gaps are listed in
[docs/TEST_CASES.md](docs/TEST_CASES.md).

## Data model

`palettes` stores the palette name and creation time. `palette_colors` stores each
color in order, together with its lock state. Deleting a palette cascades to its
color rows. SQLite is intentionally local and needs no separate database service.

## Current limits

There is no authentication or cloud sync, and database/network failure behavior
is not tested yet. The randomizer uses standard hue relationships as a practical
starting point, not a guarantee of accessibility or expert-approved color
perception. Browser automation, contrast scoring, concurrency/load tests, and
deployment can be added in later iterations.
