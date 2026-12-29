# member-csv-sorter

A standard-library Python script for sorting Defence Warriors Club (VIT Bhopal) member lists by batch year (ascending, unknown batches last) and name (alphabetical, case-insensitive).

## Repository Contents

- `sort_members.py` — Main module containing both the reusable `sort_members()` function and the `argparse` CLI. Supports multi-alias columns (`name`, `batch_year`, `reg_number` and common variants) and falls back to VIT-style registration prefixes (for example, `24BCE10412` -> `2024`).
- `sample_members.csv` — Sample roster covering 4-digit years, 2-digit batch codes, registration-number fallbacks, quoted names with commas, and missing/unknown batches.
- `README.md` — Setup and CLI reference.

## Quick Start

```bash
python sort_members.py sample_members.csv -o sorted_members.csv --json sorted_members.json
