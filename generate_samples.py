"""Generate reproducible, entirely fictional PDF/TXT sample resumes."""
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent
# Every person, employer and achievement below is fictional.
RESUMES = [
    ("pdf", [
        "Candidate: Ananya Demo", "Role: Junior Data Analyst",
        "Experience: 2 years of experience.",
        "Skills: Python, SQL, Excel, Power BI.",
        "Education: BSc Statistics, Example University, 2022.",
        "Strengths: Built sales dashboards; automated monthly reports.",
        "Development area: Cloud deployment.",
        "Work: At Fictional Metrics Lab, prepared daily SQL queries, validated data and maintained Power BI dashboards.",
        "Project: Created a Python script to flag missing values and prepared weekly Excel summaries.",
        "Achievement: Documented dashboard refresh steps for teammates.",
    ]),
    ("txt", [
        "Candidate: Bala Demo", "Role: Backend Developer",
        "Experience: 4 years of experience.",
        "Skills: Python, FastAPI, PostgreSQL, Docker.",
        "Education: BE Computer Science, Example Institute, 2019.",
        "Strengths: Designed REST APIs; wrote automated tests.",
        "Development area: Kubernetes.",
        "Work: At Imaginary API Works, implemented FastAPI endpoints, reviewed pull requests and maintained PostgreSQL migrations.",
        "Project: Containerized a service with Docker and added health checks.",
        "Achievement: Wrote an onboarding guide for new developers.",
    ]),
    ("pdf", [
        "Candidate: Charu Demo", "Role: Graduate Machine Learning Applicant",
        "Skills: Python, scikit-learn, pandas.",
        "Education: BTech Information Technology, Sample College, 2025.",
        "Strengths: Built a classification project; documented evaluation metrics.",
        "Development area: Production model monitoring.",
        "Project: Trained a scikit-learn classifier on a synthetic dataset using pandas for preparation.",
        "Project: Compared precision and recall and included a reproducible notebook.",
        "Activities: Presented a project poster at a fictional student showcase.",
        "Note: Total professional experience is not stated.",
    ]),
    ("txt", [
        "Candidate: Dinesh Demo", "Role: ETL Test Engineer",
        "Experience: 3 years of experience.",
        "Skills: SQL, Python, pytest, Oracle.",
        "Education: BCA, Example University, 2020.",
        "Strengths: Verified source-to-target data; investigated reconciliation failures.",
        "Development area: Streaming pipelines.",
        "Work: At Placeholder Data Services, created Oracle validation queries and maintained pytest checks.",
        "Project: Used Python to compare synthetic sales records across staging and target tables.",
    ]),
    ("pdf", [
        "Candidate: Esha Demo", "Role: UI Developer",
        "Experience: 1.5 years of experience.",
        "Skills: JavaScript, React, CSS, HTML.",
        "Education: BSc Computer Science, Sample College, 2023.",
        "Strengths: Built responsive forms; improved keyboard navigation.",
        "Development area: Automated accessibility testing.",
        "Work: At Fictional Web Studio, implemented React components and maintained CSS utilities.",
        "Project: Created an HTML dashboard with clear labels and responsive layouts.",
        "Project: Wrote a JavaScript input-validation utility.",
    ]),
    ("txt", [
        "Candidate: Farhan Demo", "Role: Cloud Support Associate",
        "Experience: 2.5 years of experience.",
        "Skills: Linux, Bash, AWS, Git.",
        "Education: Diploma Information Technology, Example Polytechnic, 2021.",
        "Strengths: Investigated service alerts; maintained runbooks.",
        "Development area: Infrastructure as code.",
        "Work: At Imaginary Cloud Desk, checked Linux logs, used Bash scripts to collect diagnostics and tracked changes in Git.",
        "Project: Configured an AWS learning environment using dummy workloads.",
    ]),
    ("pdf", [
        "Candidate: Gita Demo", "Role: Business Intelligence Associate",
        "Experience: 5 years of experience.",
        "Skills: SQL, Tableau, Excel, data modelling.",
        "Education: MBA Business Analytics, Example University, 2020.",
        "Strengths: Documented business metrics; created stakeholder dashboards.",
        "Development area: Python.",
        "Work: At Sample Insight Group, built Tableau dashboards and used SQL queries to validate synthetic source data.",
        "Project: Maintained Excel reconciliation worksheets and documented data modelling decisions.",
        "Achievement: Wrote a shared glossary for reporting definitions.",
    ]),
    ("txt", [
        "Candidate: Hari Demo", "Role: IT Support Trainee",
        "Experience: 0 years of professional experience.",
        "Skills: Windows, Networking, PowerShell.",
        "Strengths: Documented troubleshooting steps; practiced ticket triage.",
        "Development area: Enterprise system administration.",
        "Project: Created a Windows home lab and used PowerShell to list processes.",
        "Project: Practiced basic Networking checks using a fictional support ticket.",
        "Note: Education details are not provided.",
    ]),
]


def make_page(document, lines, page_number, page_total):
    page = document.new_page()
    page.insert_text((48, 45), "RESUME", fontsize=15)
    y = 85
    for line in lines:
        # Wrap only at whitespace; preserve logical text when short enough.
        import textwrap
        for part in textwrap.wrap(line, width=100):
            page.insert_text((48, y), part, fontsize=10)
            y += 17
        y += 5
    page.insert_text((48, 810), f"Page {page_number} of {page_total}", fontsize=10)


def main():
    samples = ROOT / "samples"
    fixtures = ROOT / "fixtures"
    samples.mkdir(exist_ok=True)
    fixtures.mkdir(exist_ok=True)
    for i, (extension, lines) in enumerate(RESUMES, 1):
        path = samples / f"resume_{i:02d}.{extension}"
        if extension == "txt":
            path.write_text("RESUME\n\n" + "\n\n".join(lines) + "\nPage 1 of 1\n", encoding="utf-8")
        else:
            with fitz.open() as doc:
                if i == 7:
                    make_page(doc, lines[:6], 1, 2)
                    make_page(doc, lines[6:], 2, 2)
                else:
                    make_page(doc, lines, 1, 1)
                if path.exists():
                    path.unlink()
                doc.save(path)
    # A real image-only PDF fixture (not one of the eight usable resumes).
    with fitz.open() as src:
        page = src.new_page()
        page.insert_text((72, 72), "Fictional scanned resume", fontsize=14)
        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))
        with fitz.open() as dst:
            dst.new_page().insert_image(page.rect, pixmap=pix)
            path = fixtures / "scanned.pdf"
            if path.exists():
                path.unlink()
            dst.save(path)
    with fitz.open() as doc:
        doc.new_page()
        path = fixtures / "empty.pdf"
        if path.exists():
            path.unlink()
        doc.save(path)
    (fixtures / "empty.txt").write_text("  \n\t", encoding="utf-8")


if __name__ == "__main__":
    main()
