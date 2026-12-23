# Week 4 – Day 4, Part 2 | Task 4: Job Description Matching

**Synthetic education exercise only.** Do not use this code or rankings for real applicant decisions. Uses the eight actual, fictional Part 1 extraction records from your local hybrid output manifest, not the author reference answers. The matching model receives only the extracted skill list and job description; candidate names, education, experience and demographic attributes are excluded. Candidate IDs correspond to the source sample filenames.

Extract this ZIP so the folder `task4_matching` is inside `AI-Resume-Analyzer-Final`. It is a separate add-on and does not change existing Part 1 or Task 3 files.

## Windows PowerShell – from the repository root

```powershell
$python = (Resolve-Path "..\Task2-Extraction-Prompt-and-Schema\.venv-cpu\Scripts\python.exe").Path
$model = "D:\pykar\LLM\week 4\Day 1\task 3\Capabilities-Lab\qwen2.5-0.5b-instruct-q4_k_m.gguf"
& $python -m pip install -r task4_matching/requirements.txt
& $python -m unittest discover -s task4_matching/tests -v
& $python -m task4_matching.run_task4 --model "$model" --manifest outputs/task2-v12/manifest.json
```

This runs **8 resumes × 2 jobs × 2 independent calls = 32 real calls**, with temperature 0 and seed 42. The run could take several minutes or more on an older CPU. Use a fresh `--output outputs/task4-rerun` for reruns.

## Outputs to submit

- `outputs/task4-live/ranking_table.csv`: 16 candidate/job rows with both LLM scores, provisional mean ranking, consistency checks, deterministic score/rank and comparison.
- `outputs/task4-live/fairness_note.txt`: four requested lines.
- `outputs/task4-live/summary.json`: aggregate counts with denominator for score consistency.
- `outputs/task4-live/attempts.jsonl`: all 32 raw responses, validation errors, model reasoning, and reported usage.

## Method

The matching prompt uses equal weight for five listed required skills. The deterministic baseline performs case-insensitive exact-name matching; it does not assume synonyms or infer ability. Score = 100 × number of matched required skills / number of required skills. The LLM receives the same rubric. Compare model-proposed lists and scores to the deterministic result and flag disagreements. Reasoning is preserved but not automatically verified for all claims.

The two model responses are independent requests with identical settings; only two valid structured scores are averaged. Ties share a competition rank (1, 2, 2, 4). A malformed response is not converted into a zero score: the affected pair is unranked by LLM and still has a deterministic rank. A parseable score with incorrect skill evidence or rubric math is retained as a **provisional** lab observation labeled REVIEW_REQUIRED. Every pair is retained in the table. Consistency means identical scores for two valid calls, with invalid pairs reported separately. It does not imply correctness or fairness.

The package includes clearly labeled unit-test fixtures, not fabricated model rankings. The actual ranking table requires your working local Qwen model and your exact Part 1 hybrid manifest. Results cannot be guaranteed. The four-line fairness note is included. No names or protected traits are used; a human must review evidence, synonym limitations and unsupported claims. No production hiring use.
