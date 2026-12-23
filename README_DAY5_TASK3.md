# Week 4 - Day 5 - Task 3
## Tests and Evaluation

### Environment
- Model: Qwen2.5-0.5B-Instruct
- Inference: Local CPU
- Dataset: 8 synthetic resumes (4 PDF, 4 TXT)
- Evaluation: 2 runs per resume per prompt
- Total inference attempts: 32

### Evaluation Results

| Metric | Baseline | Improved |
|---|---:|---:|
| Precision | 0.8846 | 0.8966 |
| Recall | 0.7667 | 0.8667 |
| F1 score | 0.8214 | 0.8814 |
| Exact extraction accuracy | 50% | 75% |
| Average score difference | 5.000 | 3.125 |
| True positives | 46 | 52 |
| False positives | 6 | 6 |
| False negatives | 14 | 8 |
| Valid responses | 16/16 | 16/16 |

### Biggest Weakness
The baseline prompt omitted explicitly listed resume skills
and sometimes copied skills from the job description.

### Prompt Improvement
The improved prompt requests complete skill names, separates
resume skills from job requirements, and excludes missing
skills and skill gaps.

### Observed Improvement
- Recall increased by 10 percentage points.
- Exact extraction accuracy increased by 25 percentage points.
- False negatives decreased from 14 to 8.
- Average score variation decreased by 37.5%.

### Automated Testing
- Total tests: 7
- Passed: 7
- Failed: 0
- Execution time: 6.20 seconds
- API statement coverage: 68%
- Covered statements: 93/137

### Limitations
- False positives remain unchanged.
- Substring validation can accept incorrect partial matches.
- Job requirement extraction remains inconsistent.
- Evaluation uses a small synthetic dataset.
- Prompt improvement was evaluated on the same dataset used
  to identify weaknesses, not an independent holdout dataset.
- Mocked tests do not establish live provider reliability.
- Scores represent skill overlap, not candidate suitability.
- Human review is required.

### Conclusion
Prompt engineering improved extraction recall, F1 score,
exact extraction accuracy and score consistency. Further
validation and independent evaluation are required.
