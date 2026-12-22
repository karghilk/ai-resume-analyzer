"""Interactive human review of three actual model responses."""
import argparse
import csv
import json
from pathlib import Path

from resume_input import read_resume

ROOT = Path(__file__).resolve().parent
CORE = ["candidate_name", "skills", "years_of_experience", "education", "strengths", "gaps"]
FIELDS = CORE + ["skill_evidence"]
REVIEW_FILES = ["resume_01.pdf", "resume_02.txt", "resume_03.pdf"]
MISSING = "<MISSING FIELD>"


def prompt_error():
    while True:
        error = input("Mark 0 = correct/supported, 1 = error: ").strip()
        if error in {"0", "1"}:
            return int(error)
        print("Enter 0 or 1.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/task2-real")
    args = parser.parse_args()
    manifest_path = args.output / "manifest.json"
    if not manifest_path.is_file():
        parser.error("real model run missing; run run_task2.py first")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("mode") != "real_llm":
        parser.error("manual review requires real model outputs, not reference answers")
    results = {row["file"]: row for row in manifest["results"]}
    references = json.loads((ROOT / "reference/expected_answers.json").read_text(encoding="utf-8"))["records"]
    rows = []
    for filename in REVIEW_FILES:
        print("\n" + "=" * 75)
        print(filename + " | SOURCE RESUME\n" + read_resume(ROOT / "samples" / filename))
        row = results[filename]
        if row["status"] != "OK":
            print("Validation error:", row["error"])
        actual = row["result"] if isinstance(row["result"], dict) else {}
        for field in FIELDS:
            print("\nField:", field)
            print("Reference:", json.dumps(references[filename][field], ensure_ascii=False))
            print("Model:    ", json.dumps(actual.get(field, MISSING), ensure_ascii=False))
            print("Compare with the resume above. Accept equivalent factually supported wording/order.")
            error = prompt_error()
            note = input("Reason (required for errors; optional for correct): ").strip()
            while error and not note:
                note = input("Please describe the error: ").strip()
            rows.append({"resume": filename, "field": field, "group": "core" if field in CORE else "bonus",
                         "error": error, "reviewer_note": note,
                         "reference": json.dumps(references[filename][field], ensure_ascii=False),
                         "actual": json.dumps(actual.get(field, MISSING), ensure_ascii=False)})
    report = args.output / "manual_review.csv"
    with report.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    core_errors = sum(row["error"] for row in rows if row["group"] == "core")
    bonus_errors = sum(row["error"] for row in rows if row["group"] == "bonus")
    summary = {
        "method": "manual field-level review of three actual model outputs",
        "files_reviewed": REVIEW_FILES,
        "per_resume": {
            f: {"core_errors": sum(r["error"] for r in rows if r["resume"] == f and r["group"] == "core"),
                "bonus_errors": sum(r["error"] for r in rows if r["resume"] == f and r["group"] == "bonus")}
            for f in REVIEW_FILES
        },
        "core_errors": core_errors, "core_fields_checked": 18,
        "bonus_errors": bonus_errors, "bonus_fields_checked": 3,
        "total_errors": core_errors + bonus_errors,
        "total_fields_checked": 21,
    }
    (args.output / "manual_review_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Core errors: {core_errors}/18 | Bonus evidence errors: {bonus_errors}/3")
    print(f"Review saved: {report}")


if __name__ == "__main__":
    main()
