# Repository Guidelines

## Project Structure & Module Organization
- Data backup in `unzipped/`:
  - `unzipped/Data/` CSVs (Leads, Emails, Attachments, Notes, Business Card images, Users).
  - `unzipped/Attachments/` binaries referenced by Attachments/Business Card CSVs.
  - `unzipped/RecordImages/` lead avatar images (if present).
- Code goes in `scripts/`; tests in `tests/`; temporary outputs in `work/` (gitignored).

## Build, Test, and Development Commands
- Python (recommended 3.11+):
  - Create venv: `python -m venv .venv` → activate (`. .venv/bin/activate` or `.venv\\Scripts\\activate`).
  - Install (when added): `pip install -r requirements.txt`.
  - Run importer (WIP): `python scripts/import_leads.py --data unzipped/Data --out work/run1`.
- Tests (when added): `pytest -q`.

## Coding Style & Naming Conventions
- Indentation: 4 spaces. Line length ≤ 100.
- Naming: `snake_case` for files/functions; `CapWords` for classes.
- Formatting: Black; Linting: Ruff/Flake8 (via `pyproject.toml` when introduced).

## Testing Guidelines
- Use `pytest`; name tests `test_*.py`. Place fixtures under `tests/fixtures/` mirroring `unzipped/Data/` structure.
- Target ≥80% coverage for parsers/linkers. Prefer fast unit tests over full‑dataset runs.

## Commit & Pull Request Guidelines
- Conventional Commits: `feat:`, `fix:`, `chore:`, `docs:`, `test:`.
- PRs: description of change, linked issue, sample CLI command used, small output snippet, and any data migration notes.

## Security & Data Handling
- Treat CSVs as PII: do not commit new raw data. Use `work/` for derived outputs and add to `.gitignore`.
- Large binaries should use Git LFS if they must be tracked.
