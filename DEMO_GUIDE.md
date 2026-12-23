# AI Resume Analyzer - Demo Guide

## Five-Minute Demonstration

### 0:00-0:30 - Introduction
Explain the purpose of the AI Resume Analyzer.

### 0:30-1:00 - Architecture
Explain FastAPI, text extraction, Qwen inference,
JSON validation and deterministic skill matching.

### 1:00-2:30 - Live Demonstration
Open http://127.0.0.1:8000/docs.
Select POST /analyze.
Upload samples/resume_01.pdf.
Enter job requirements: Python, SQL, Excel, Docker, Git.
Execute the request.

### 2:30-3:15 - Explain the Response
Show candidate name, matched skills, missing skills,
score, reasoning, token usage and estimated cost.
Explain the actual returned score without assuming
that the model extracted every required skill.

### 3:15-4:00 - Failure Case
Upload an unsupported file type.
Show HTTP 415 and the friendly error response.

### 4:00-5:00 - Evaluation
Explain the eight-resume golden dataset.
Precision: 88.46% to 89.66%.
Recall: 76.67% to 86.67%.
Exact extraction accuracy: 50% to 75%.
Seven automated tests passed.
API statement coverage: 68%.

## Trainer Questions

### Can it be wrong?
Yes. Structured JSON does not guarantee factual accuracy.
The model can omit skills or extract incorrect skills.

### How do you stop bias?
The scoring formula uses extracted skills rather than
demographic characteristics. Extraction bias remains
possible. Human review and further fairness testing
are required.

### Why use a local model?
Local CPU inference avoids paid provider API calls
and keeps inference on the local machine.

### Is it production-ready?
No. It is an educational prototype requiring stronger
validation, independent evaluation and security testing.

## Bonus
Record the live demonstration using screen recording.
Use synthetic resumes only.
Do not display API credentials or the actual .env file.
