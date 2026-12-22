"""Flag generated-looking filenames reported as first-party source."""
import argparse
import csv
import json
import re
import sys

PREFIX = re.compile(r"generated[-_][^.]+\..+", re.IGNORECASE)

def candidates(stream):
    reader = csv.DictReader(stream, strict=True)
    fields = reader.fieldnames or []
    if not {"path", "file_category"} <= set(fields) or len(fields) != len(set(fields)):
        raise ValueError("expected unique CSV columns including path and file_category")
    findings = set()
    for row in reader:
        path, category = row["path"], row["file_category"]
        if None in row or None in row.values() or not path.strip() or not category.strip():
            raise ValueError(f"invalid inventory record ending on line {reader.line_num}")
        name = path.replace("\\", "/").rsplit("/", 1)[-1]
        if category == "source_code" and PREFIX.fullmatch(name):
            findings.add(path)
    return sorted(findings)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", help="UTF-8 CSV with path and file_category")
    args = parser.parse_args()
    try:
        with open(args.inventory, encoding="utf-8-sig", newline="") as stream:
            paths = candidates(stream)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"Inventory error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"candidate_count": len(paths), "candidate_paths": paths}, indent=2))
    return int(bool(paths))

if __name__ == "__main__":
    raise SystemExit(main())
