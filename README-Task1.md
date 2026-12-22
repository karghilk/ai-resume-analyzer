# Week 4 – Day 4 | Task 1: Resume Input Handling

All eight resumes in `samples/` are synthetic (four PDFs and four TXT files). No real applicant data is used. The three failure fixtures, including an image-only scanned PDF, are deliberately excluded from the eight valid inputs.

## Windows PowerShell

Extract the ZIP and open the folder containing this README:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_task1.py --fixtures
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The first use of the cl100k_base tokenizer may require internet access to download the encoding. Counts are exact for cl100k_base, not necessarily the count for the Qwen tokenizer. Character counts include newline separators in the cleaned text.

## What to submit

- `resume_input.py`: extraction, cleaning, input validation using PyMuPDF.
- `samples/`: eight dummy PDF/TXT resumes.
- `reports/resume_input_report.csv`: character/token count and error report.
- `reports/task1_console.txt` and `reports/task1_test_results.txt`: verified console and unit test output.

The clean text retains line breaks and content, removes excess spaces, title headers, page markers, and repeated page-boundary lines on subsequent PDF pages. Password-protected, corrupt, empty and scanned PDFs get clear errors. Scans are not OCR'd in this project. TXT files must be UTF-8.

## Git branch

The ZIP contains a Git bundle, with a main starting commit and a Task 1 commit on `feature/resume-analyzer`. To restore that history from inside the extracted folder:

```powershell
git clone -b feature/resume-analyzer .\repository.bundle ..\AI-Resume-Analyzer-Task1-Git
cd ..\AI-Resume-Analyzer-Task1-Git
git branch --show-current
git log --oneline
```

If you must use your own existing training repository instead, copy the source files into it on the `feature/resume-analyzer` branch and commit there. Do not overwrite existing work.
