# Week 4 – Day 4 | Task 2: Extraction Prompt and Schema

This package is independent and contains all Task 1 inputs/code as well as Task 2 source. All eight resumes are fictional; there are no actual applicants or identifying details.

## Task 2 files

- `schema/resume_schema_v1.json` — JSON Schema with the six required fields plus skill evidence.
- `prompts/resume_extraction_v1.0.0.txt` — versioned system prompt with Role, Task, Output Format and Constraints.
- `extraction.py` — llama-cpp JSON Schema mode, temperature 0, schema validation and exact supporting-quote validation.
- `run_task2.py` — eight-resume batch runner; preserves raw results and errors.
- `manual_review.py` — interactive manual review of three resumes.
- `reference/expected_answers.json` — human-authored reference answers for the fictional inputs (not predictions).
- `reference/manual_review_rubric.md` — field-level error-count method.
- `reports/manual_review_template.csv` — blank review sheet, not actual scores.
- `reports/task2_test_results.txt` — executed unit tests, including test-double pipeline tests.
- `reports/task2_execution_status.txt` — what was performed, and what still requires the local model.
- `repository.bundle` — complete Git history on feature/resume-analyzer including the Task 1 and Task 2 commits.

## Run on Windows with your previous Qwen setup

Open PowerShell in the extracted folder. The following uses Python 3.12, matching the earlier Qwen lab. First check whether the existing global Python environment can load llama-cpp:

```powershell
py -3.12 -c "import llama_cpp; print(llama_cpp.__version__)"
py -3.12 -m pip install -r requirements-task2.txt
```

If the import fails, use the Python executable from the previous environment where llama-cpp-python was installed, or create a separate venv and install the CPU library. The exact Windows wheel availability varies by Python version.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-task2.txt
.\.venv\Scripts\python.exe -m pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

If using the venv, replace `py -3.12` in the following commands with `.\.venv\Scripts\python.exe`.

### Locate the previously downloaded Qwen model

```powershell
Get-ChildItem -Path 'D:\pykar\LLM' -Filter '*.gguf' -File -Recurse | Select-Object FullName
```

Copy the exact Qwen2.5-0.5B-Instruct GGUF path shown. Assign it with quotes, then use the batch runner:

```powershell
$model = 'PASTE_THE_FULL_GGUF_PATH_HERE'
py -3.12 run_task2.py --model "$model"
```

The runner uses JSON Schema mode with temperature zero, seed 42, CPU inference and a 4096 context. It records the model SHA-256, version, individual raw response, parsed JSON and any validation error. An invalid response remains visible and is not replaced with an invented result. A small model can still get facts wrong even when the JSON matches the schema. For a repeated run, specify a fresh output folder with `--output outputs/task2-rerun`.

### Manually check three model outputs

```powershell
py -3.12 manual_review.py
```

The reviewer displays each original resume, authored reference and actual model output side by side in the terminal. Enter 0 for a correct field or 1 for a field-level error. Enter a reason for each error. Core fields have 18 possible error points across three resumes, with 3 additional evidence checks. Equivalent supported wording is acceptable. Do not count an unknown experience as 0 years.

### Test the code

```powershell
py -3.12 -m unittest discover -s tests -v
```

## Submission checklist (after real inference and review)

- JSON schema and versioned system prompt.
- `outputs/task2-real/manifest.json` and individual `resume_*.json` model outputs for all eight inputs.
- `outputs/task2-real/manual_review.csv` and `manual_review_summary.json` for the three reviewed resumes.
- Optional: unit test evidence and bonus skill-evidence quotes.

No live model outputs or completed manual error scores are included in the initial ZIP because no GGUF model/runtime was available during packaging. Unit tests use a clearly labeled test double, not a real model. The reference answers are not a substitute for running and manually checking the model.

## Git history

Restore both task commits on the requested branch:

```powershell
git clone -b feature/resume-analyzer .\repository.bundle ..\AI-Resume-Analyzer-Task2-Git
cd ..\AI-Resume-Analyzer-Task2-Git
git branch --show-current
git log --oneline
```

Run the same commands above from the cloned folder if you want to commit your results in the restored repo. After actual inference and review, optionally commit the real evidence (only dummy resumes):

```powershell
git add -f outputs/task2-real
git commit -m "Record eight JSON-mode resume extractions and three manual reviews"
```

The source and versioned prompt are already committed in the bundle. If your employer requires a specific training repository, copy the source to its feature branch and commit there instead; the bundle does not modify an existing repository.
