from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any

NAME_COLUMNS = ("name", "member_name", "full_name", "student_name")
BATCH_COLUMNS = ("batch_year", "batch", "year", "grad_year", "graduation_year")
REG_COLUMNS = ("reg_number", "registration_number", "reg_no", "roll_no", "enrollment_no")


def find_column(fieldnames: list[str] | None, candidates: tuple[str, ...]) -> str | None:
    if not fieldnames:
        return None
    normalized = {col.strip().lower(): col for col in fieldnames}
    for key in candidates:
        if key in normalized:
            return normalized[key]
    return None


def parse_batch_year(raw_value: str | None, reg_number: str | None = None) -> int | None:
    if raw_value:
        cleaned = raw_value.strip()
        match = re.search(r"\b(19|20)\d{2}\b", cleaned)
        if match:
            return int(match.group(0))
        short_match = re.fullmatch(r"\d{2}", cleaned)
        if short_match:
            return 2000 + int(short_match.group(0))

    # Fallback: VIT-style registration number prefix (e.g., "24BCE10000" -> 2024)
    if reg_number:
        reg_match = re.match(r"^\s*(\d{2})[A-Za-z]{2,}", reg_number.strip())
        if reg_match:
            return 2000 + int(reg_match.group(1))

    return None


def sort_members(rows: list[dict[str, str]], fieldnames: list[str] | None) -> list[dict[str, Any]]:
    name_col = find_column(fieldnames, NAME_COLUMNS)
    batch_col = find_column(fieldnames, BATCH_COLUMNS)
    reg_col = find_column(fieldnames, REG_COLUMNS)

    if not name_col:
        raise ValueError(f"CSV must include a name column ({', '.join(NAME_COLUMNS)}).")

    enriched: list[dict[str, Any]] = []
    for row in rows:
        name = (row.get(name_col) or "").strip()
        if not name:
            continue
        reg_no = (row.get(reg_col) or "").strip() if reg_col else ""
        batch_year = parse_batch_year(row.get(batch_col) if batch_col else None, reg_no)
        enriched.append({
            "name": name,
            "batch_year": batch_year,
            "reg_number": reg_no,
        })

    # Sort by batch_year (unknowns last), then alphabetically by name
    enriched.sort(key=lambda item: (
        item["batch_year"] is None,
        item["batch_year"] if item["batch_year"] is not None else 9999,
        item["name"].casefold(),
    ))
    return enriched


def main() -> None:
    parser = argparse.ArgumentParser(description="Sort club members by batch year and name.")
    parser.add_argument("input_csv", type=Path, help="Path to input members CSV")
    parser.add_argument("-o", "--output", type=Path, default=Path("sorted_members.csv"), help="Output CSV path")
    parser.add_argument("--json", type=Path, default=None, help="Optional JSON output path for APIs/backends")
    args = parser.parse_args()

    with args.input_csv.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        sorted_rows = sort_members(list(reader), reader.fieldnames)

    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["name", "batch_year", "reg_number"])
        writer.writeheader()
        for row in sorted_rows:
            writer.writerow({
                "name": row["name"],
                "batch_year": row["batch_year"] if row["batch_year"] is not None else "",
                "reg_number": row["reg_number"],
            })

    if args.json:
        args.json.write_text(json.dumps(sorted_rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
