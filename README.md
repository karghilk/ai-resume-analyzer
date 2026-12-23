# AI Resume Analyzer

An LLM-powered resume analysis API that extracts candidate
skills, compares them with job requirements, and generates
structured skill-matching results.

Developed as part of Week 4 LLM Fundamentals training.

## Features

- PDF, TXT and direct text input
- Structured JSON extraction
- Local Qwen inference
- Optional hosted LLM configuration
- Deterministic skill-matching score
- Matched and missing skills
- Token usage and estimated API cost
- Input validation and request IDs
- Retry and timeout handling
- Batch analysis of up to five resumes
- Automated tests and golden-set evaluation

## Architecture

```mermaid
flowchart TD
    A[Resume and Job Description] --> B[FastAPI]
    B --> C[Input Validation]
    C --> D[Text Extraction]
    D --> E[LLM Extraction]
    E --> F[JSON Validation]
    F --> G[Skill Matching]
    G --> H[Structured API Response]
    F -->|Invalid response| I[Retry]
    I --> E
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| API | FastAPI |
| Server | Uvicorn |
| Local model | Qwen2.5-0.5B-Instruct |
| Inference | llama-cpp-python |
| Validation | Pydantic |
| PDF extraction | PyMuPDF |
| Token counting | tiktoken |
| Testing | Pytest, TestClient |
| Coverage | pytest-cov |
| Version control | Git and GitHub |

## Installation

Clone the repository:

```powershell
git clone https://github.com/karghilk/ai-resume-analyzer.git
cd ai-resume-analyzer
```

Create a Python environment:

```powershell
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"

& $python -m pip install -r requirements.txt
& $python -m pip install -r requirements-task2.txt
& $python -m pip install -r requirements-api.txt
& $python -m pip install pytest-cov
```

Install llama-cpp-python using a compatible CPU wheel
if it is not already installed:

```powershell
& $python -m pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu
```

A compatible Qwen2.5-0.5B-Instruct GGUF model is required
for local inference. The model is not bundled.

## Environment Configuration

```powershell
Copy-Item .env.example .env
notepad .env
```

Configure the actual model path:

```env
LLM_PROVIDER=local
MODEL_PATH="C:/models/qwen2.5-0.5b-instruct-q4_k_m.gguf"
LLM_TIMEOUT=120
```

Hosted inference can optionally be configured with
LLM_PROVIDER, LLM_API_KEY and LLM_MODEL.

Never commit the actual .env file or API credentials.

## Run the API

```powershell
& $python -m uvicorn task5_api.main:app --host 127.0.0.1 --port 8000
```

Open Swagger UI:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Service health |
| GET | /docs | Interactive API documentation |
| POST | /analyze | Analyze one resume |
| POST | /analyze-batch | Analyze multiple resumes |

## Example Requests

Health check:

```powershell
curl.exe http://127.0.0.1:8000/health
```

Direct resume text:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/analyze" -F "resume_text=Arun Kumar. Skills: Python, SQL." -F "job_description=Required skills: Python, SQL, Docker"
```

PDF upload:

```powershell
curl.exe -X POST "http://127.0.0.1:8000/analyze" -F "file=@samples/resume_01.pdf" -F "job_description=Required skills: Python, SQL, Excel"
```

## Example Response

Illustrative response fields; actual extraction and scores
depend on model output.

```json
{
  "candidate_name": "Arun Kumar",
  "score": 67,
  "matched_skills": ["Python", "SQL"],
  "missing_skills": ["Docker"],
  "reasoning": "2 of 3 extracted required skills match.",
  "estimated_cost_usd": 0.0
}
```

Actual responses contain token usage and a request ID in the response header.

## Scoring

Score = round(100 * matched skills / extracted required skills)

Matching uses case-insensitive skill names.

The score represents extracted skill overlap only.
It is not a measure of employability or candidate quality.

## Error Handling

| HTTP Status | Meaning |
|---|---|
| 413 | File or token limit exceeded |
| 415 | Unsupported file type |
| 422 | Invalid or empty input |
| 502 | Invalid upstream response |
| 503 | Temporary upstream failure |

The application allows one retry after a failed attempt.

## Evaluation Results

Eight synthetic resumes were evaluated twice with each
prompt, producing 32 real local inference attempts.

| Metric | Baseline | Improved |
|---|---:|---:|
| Precision | 88.46% | 89.66% |
| Recall | 76.67% | 86.67% |
| F1 score | 82.14% | 88.14% |
| Exact extraction accuracy | 50% | 75% |
| Average score difference | 5.000 | 3.125 |
| Valid structured responses | 16/16 | 16/16 |

## Automated Testing

```powershell
& $python -m pytest tests_day5 -v --cov=task5_api --cov-report=term-missing
```

Verified results:

- Seven tests passed
- Zero failures
- API statement coverage: 68%

The evaluation script uses the currently installed prompt.
The baseline and improved evidence is preserved under
task5_evaluation/results. Reproduction requires the
corresponding prompt version and a fresh output directory.

## Project Structure

- task5_api/ - FastAPI application
- task5_evaluation/ - Evaluation scripts and results
- tests_day5/ - Mocked API tests
- task3_validation/ - Validation and retry experiments
- task4_matching/ - Skill-matching implementation
- samples/ - Synthetic resumes
- reference/ - Human-authored expected answers
- prompts/ - Versioned extraction prompts
- schema/ - JSON schemas

## Security

- Credentials are loaded from environment variables.
- Actual .env files must remain outside Git.
- Maximum file size: 5 MB.
- Resume token limit: 1500.
- Job description token limit: 500.
- Request IDs support troubleshooting.
- API error responses avoid exposing credentials.

## Limitations and Fairness

The model can omit skills, copy job requirements into
candidate skills, and produce inconsistent extractions.

Substring validation may accept incorrect partial matches.
Scanned PDFs requiring OCR are not supported.

The evaluation uses a small synthetic dataset, which was
also used to identify prompt weaknesses. Results do not
establish performance on unseen real-world resumes.

Hosted inference has not been tested. Upstream timeout
and rate-limit failures were simulated. Local inference
may continue after a request timeout.

The score excludes demographic characteristics from its
explicit matching formula, but model extraction may still
introduce bias. Fairness across demographic groups has
not been established.

This project is an educational prototype, not an automated
hiring or rejection system. Human review is required.

## Training Documentation

- [Day 4 Task 1](README-Task1.md)
- [Day 4 Task 2](README_DAY4_TASK2.md)
- [Day 4 Validation](task3_validation/README.md)
- [Day 4 Matching](task4_matching/README.md)
- [Day 5 API and Error Handling](README_DAY5.md)
- [Day 5 Tests and Evaluation](README_DAY5_TASK3.md)

## Author

Karghil K

Generative AI and Machine Learning Engineering

