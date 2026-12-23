"""Construct human-authored expected answers; these are NOT model predictions."""
import json
from pathlib import Path

from extraction import validate_result
from resume_input import read_resume

ROOT = Path(__file__).resolve().parent
# Explicitly reviewed from the eight synthetic source resumes.
ANSWERS = [
    ("Ananya Demo", ["Python", "SQL", "Excel", "Power BI"], 2,
     ["BSc Statistics, Example University, 2022"], ["Built sales dashboards", "automated monthly reports"], ["Cloud deployment"]),
    ("Bala Demo", ["Python", "FastAPI", "PostgreSQL", "Docker"], 4,
     ["BE Computer Science, Example Institute, 2019"], ["Designed REST APIs", "wrote automated tests"], ["Kubernetes"]),
    ("Charu Demo", ["Python", "scikit-learn", "pandas"], None,
     ["BTech Information Technology, Sample College, 2025"], ["Built a classification project", "documented evaluation metrics"], ["Production model monitoring"]),
    ("Dinesh Demo", ["SQL", "Python", "pytest", "Oracle"], 3,
     ["BCA, Example University, 2020"], ["Verified source-to-target data", "investigated reconciliation failures"], ["Streaming pipelines"]),
    ("Esha Demo", ["JavaScript", "React", "CSS", "HTML"], 1.5,
     ["BSc Computer Science, Sample College, 2023"], ["Built responsive forms", "improved keyboard navigation"], ["Automated accessibility testing"]),
    ("Farhan Demo", ["Linux", "Bash", "AWS", "Git"], 2.5,
     ["Diploma Information Technology, Example Polytechnic, 2021"], ["Investigated service alerts", "maintained runbooks"], ["Infrastructure as code"]),
    ("Gita Demo", ["SQL", "Tableau", "Excel", "data modelling"], 5,
     ["MBA Business Analytics, Example University, 2020"], ["Documented business metrics", "created stakeholder dashboards"], ["Python"]),
    ("Hari Demo", ["Windows", "Networking", "PowerShell"], 0,
     [], ["Documented troubleshooting steps", "practiced ticket triage"], ["Enterprise system administration"]),
]


def main():
    records = {}
    for path, answer in zip(sorted((ROOT / "samples").glob("resume_*")), ANSWERS, strict=True):
        name, skills, years, education, strengths, gaps = answer
        text = read_resume(path)
        evidence_line = next(line for line in text.splitlines() if line.startswith("Skills:"))
        record = dict(candidate_name=name, skills=skills, years_of_experience=years,
                      education=education, strengths=strengths, gaps=gaps,
                      skill_evidence=[{"skill": s, "evidence": evidence_line} for s in skills])
        validate_result(record, text)
        records[path.name] = record
    path = ROOT / "reference" / "expected_answers.json"
    path.write_text(json.dumps({"kind": "human-authored reference (not a model run)", "records": records}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
