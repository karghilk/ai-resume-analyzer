"""Produce character/token counts and validation results."""
import argparse
import csv
from pathlib import Path
from resume_input import ResumeInputError, read_resume, token_count

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT / "samples")
    parser.add_argument("--fixtures", action="store_true", help="also check the invalid fixtures")
    parser.add_argument("--report", type=Path, default=ROOT / "reports" / "resume_input_report.csv")
    args = parser.parse_args()
    files = sorted(p for p in args.input.iterdir() if p.is_file() and p.suffix.lower() in {".pdf", ".txt"})
    if args.fixtures:
        files.extend(sorted((ROOT / "fixtures").glob("*")))
    rows = []
    for path in files:
        try:
            text = read_resume(path)
            row = [path.name, "OK", len(text), token_count(text), "cl100k_base", ""]
            print(f"{path.name}: {row[2]} characters, {row[3]} tokens")
        except ResumeInputError as exc:
            row = [path.name, "ERROR", "", "", "", str(exc)]
            print(f"{path.name}: Error - {exc}")
        rows.append(row)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    with args.report.open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output)
        writer.writerow(["file", "status", "characters", "tokens", "tokenizer", "message"])
        writer.writerows(rows)
    print(f"Report: {args.report}")
    print(f"Processed: {len(rows)} | OK: {sum(r[1] == 'OK' for r in rows)} | Errors: {sum(r[1] == 'ERROR' for r in rows)}")


if __name__ == "__main__":
    main()
