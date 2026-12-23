# Week 4 - Day 5
## AI Resume Analyzer - Part 3

Date: 23 December 2026

## Task 1 - Analyzer API

Implemented FastAPI endpoints:
- GET /health
- GET /docs
- POST /analyze
- POST /analyze-batch

Model: Qwen2.5-0.5B-Instruct
Runtime: llama-cpp-python
Environment: Python 3.12.10
Inference: Local CPU

### Successful Test Results

| Input | Candidate | Score | Tokens | HTTP Status |
|---|---|---:|---:|---:|
| Text | Arun Kumar | 80 | 166 | 200 |
| PDF | Ananya Demo | 40 | 273 | 200 |
| TXT | Arun Kumar | 80 | 184 | 200 |

Total individual analysis tokens: 623
Estimated provider API cost: USD 0.00

## Task 2 - Error Handling and Timeouts

| Failure case | Status code | Message |
|---|---:|---|
| Unsupported file type | 415 | Unsupported resume file type. |
| Empty resume | 422 | Provide exactly one resume file or resume text. |
| Token limit exceeded | 413 | Input exceeds maximum token limit. |
| Oversized file | 413 | File exceeds 5 MB. |
| LLM timeout | 503 | Analysis temporarily unavailable. Please try again. |
| LLM rate limit | 503 | Analysis temporarily unavailable. Please try again. |
| Invalid JSON | 502 | Unable to process the analysis response. |

Input validation tested using live HTTP requests.
Upstream failures tested using controlled mocks.

Retry attempts: 1 additional attempt
Total attempts per simulated failure: 2
Automated tests: 3 passed
Test duration: 1.863 seconds

## Bonus Challenge

POST /analyze-batch returned HTTP 200.

| Candidate | Score | Tokens | Status |
|---|---:|---:|---:|
| Ananya Demo | 40 | 276 | 200 |
| Arun Kumar | 80 | 184 | 200 |

Batch tokens: 460
Total successful inference tokens: 1083
Configured inference concurrency: 1

## Security and Configuration

- API keys loaded from environment variables.
- .env excluded from Git.
- Request IDs included in response headers.
- Friendly error responses.
- File size limit: 5 MB.
- Resume token limit: 1500 cl100k_base tokens.
- Job description token limit: 500 cl100k_base tokens.
- Configured default timeout: 120 seconds per wait.

## Limitations

- Hosted provider execution was not tested.
- Timeout and rate-limit errors were simulated.
- Actual timeout duration was not measured.
- Local inference can continue after an HTTP timeout.
- Concurrency limit is implemented but not stress-tested.
- Scores measure extracted skill overlap, not hiring suitability.
- Local API cost excludes hardware and electricity.
- Synthetic resumes used for testing.

## Conclusion

The local resume analyzer successfully processes text,
PDF and TXT inputs, returns structured skill matching
results, handles tested errors, and supports batch analysis.
