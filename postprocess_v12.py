import json
import re
from pathlib import Path

import extraction
from resume_input import read_resume

source = Path("outputs/task2-v11/manifest.json")
output = Path("outputs/task2-v12")

manifest = json.loads(source.read_text(encoding="utf-8"))

if manifest["prompt_version"] != "1.1.0":
    raise ValueError("Expected v1.1.0 model results")

extraction.configure_version("1.1.0")

def find_evidence(skill, resume):
    for line in resume.splitlines():
        label, separator, content = line.partition(":")
        if separator and label.strip().lower() == "skills":
            items = [
                item.strip().rstrip(".").casefold()
                for item in re.split(r"[,;]", content)
            ]
            if skill.casefold() in items:
                return line
    raise ValueError(f"No explicit supporting quote for {skill}")

output.mkdir(parents=True, exist_ok=False)
results = []

for original in manifest["results"]:
    row = dict(original)
    try:
        resume = read_resume(Path("samples") / row["file"])
        result = dict(original["result"])

        result["skill_evidence"] = [
            {
                "skill": skill,
                "evidence": find_evidence(skill, resume)
            }
            for skill in result["skills"]
        ]

        row["result"] = result
        extraction.validate_result(result, resume)
        row["status"] = "OK"
        row["error"] = None

    except Exception as exc:
        row["status"] = "ERROR"
        row["error"] = str(exc)

    results.append(row)

    path = output / (Path(row["file"]).stem + ".json")
    path.write_text(json.dumps(row, indent=2), encoding="utf-8")

    print(f'{row["file"]}: {row["status"]}')
    if row["error"]:
        print(row["error"])

summary = dict(manifest)
summary.update({
    "mode": "hybrid_postprocess",
    "pipeline_version": "1.2.0",
    "source_manifest": str(source),
    "new_model_calls": 0,
    "evidence_method": "Exact source Skills line matching",
    "attempted": len(results),
    "valid": sum(r["status"] == "OK" for r in results),
    "invalid": sum(r["status"] != "OK" for r in results),
    "results": results
})

(output / "manifest.json").write_text(
    json.dumps(summary, indent=2), encoding="utf-8"
)

print(f"Completed: {len(results)} | Valid: {summary['valid']} | Invalid: {summary['invalid']}")
