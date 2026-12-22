# Week 4 – Day 4, Part 2 | Task 3: Validation and Retry

Extract this ZIP so that the folder `task3_validation` sits inside your existing `AI-Resume-Analyzer-Final` repository. The add-on does not overwrite Part 1. All data is fictional.

## Run from the repository root in PowerShell

Reuse the already working CPU environment, not the global incompatible wheel:

```powershell
$python = (Resolve-Path "..\Task2-Extraction-Prompt-and-Schema\.venv-cpu\Scripts\python.exe").Path
$model = "D:\pykar\LLM\week 4\Day 1\task 3\Capabilities-Lab\qwen2.5-0.5b-instruct-q4_k_m.gguf"
& $python -m pip install -r task3_validation/requirements.txt
& $python -m unittest discover -s task3_validation/tests -v
& $python -m task3_validation.run_task3 --model "$model"
```

A separate optional demonstration uses scripted responses (not actual inference):

```powershell
& $python -m task3_validation.run_task3 --demo
```

## Design

- Pydantic v2 `ResumeData` checks strict types, nonblank/nonempty unique skills, extra keys, and years between 0 and 50 inclusive. Null represents unknown explicitly stated total experience; 0 represents a stated zero.
- `model_validate_json` checks each model response. Validation errors are given to the model as feedback on the next call.
- At most **three total attempts**, not one plus three retries. After three failures return a structured RETRY_EXHAUSTED object.
- Messy text is passed to the model. Empty text is rejected before inference with EMPTY_RESUME, zero tokens, and a log entry.
- All attempts are recorded in JSONL, including the raw response, validation error, feedback, status and reported token usage. Missing usage is null rather than invented. The demo's token counts are explicitly simulated.
- Valid JSON and types are not proof of factual correctness.

## Submission after your local run
- `outputs/task3-live/attempts.jsonl`
- `outputs/task3-live/summary.json`
- `task3_validation/validation.py`
- `task3_validation/tests/`

Real inference may succeed on attempt 1, need retries, or fail after 3. The verified scripted retry test demonstrates the desired validation error then success, and separately demonstrates exhaustion. No live model result is claimed in this package. Use a fresh --output path for reruns.
