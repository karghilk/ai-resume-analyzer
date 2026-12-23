import argparse
import json
import os
from pathlib import Path

from .validation import extract_with_retry

ROOT = Path(__file__).resolve().parent

class DemoLLM:
    """Scripted test double, never actual inference."""
    def __init__(self, always_fail=False):
        self.calls = 0
        self.always_fail = always_fail

    def create_chat_completion(self, **kwargs):
        self.calls += 1
        record = {"candidate_name": "Maya Demo", "skills": ["Python", "SQL", "Git"],
                  "years_of_experience": 75 if self.calls == 1 or self.always_fail else 5,
                  "education": ["BSc Computing, Fictional College, 2021"],
                  "strengths": ["Wrote automated tests", "maintained SQL reports"], "gaps": ["Docker"]}
        return {"choices": [{"message": {"content": json.dumps(record)}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 180, "completion_tokens": 100, "total_tokens": 280}}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path)
    parser.add_argument("--demo", action="store_true", help="scripted tests, not model inference")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--threads", type=int, default=min(4, os.cpu_count() or 1))
    args = parser.parse_args()
    if args.demo == bool(args.model):
        parser.error("choose exactly one: --model PATH or --demo")
    mode = "test_double" if args.demo else "real_llm"
    output = args.output or Path("outputs") / ("task3-demo" if args.demo else "task3-live")
    if output.exists():
        parser.error("output exists; choose a new --output to preserve earlier runs")
    if args.demo:
        llm, metadata = DemoLLM(), {"mode": mode, "model": None}
    else:
        if not args.model.is_file():
            parser.error("model file not found")
        from llama_cpp import Llama, __version__
        llm = Llama(model_path=str(args.model), chat_format="chatml", n_ctx=4096,
                    n_gpu_layers=0, n_threads=args.threads, verbose=False, seed=42)
        metadata = {"mode": mode, "model": args.model.name, "llama_cpp_python": __version__}
    output.mkdir(parents=True, exist_ok=False)
    logs = []
    def log(row):
        logs.append(row)
        with (output / "attempts.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(f"{row['case_id']} | Attempt {row['attempt']}: {row['status']}"
              + (f" ({row['error']})" if row["error"] else "")
              + f" | tokens: {row['usage']['total_tokens']}", flush=True)
    cases = []
    for name in ("messy_resume.txt", "empty_resume.txt"):
        text = (ROOT / "fixtures" / name).read_text(encoding="utf-8")
        result = extract_with_retry(llm, text, case_id=name, on_attempt=log, mode=mode)
        cases.append(result)
    if args.demo:
        cases.append(extract_with_retry(DemoLLM(always_fail=True),
                    (ROOT / "fixtures/messy_resume.txt").read_text(encoding="utf-8"),
                    case_id="forced_three_failures_TEST_ONLY", on_attempt=log, mode=mode))
    summary = {**metadata, "temperature": 0.0, "max_attempts": 3,
               "result_cases": cases, "model_calls": sum(r["attempt"] > 0 for r in logs),
               "reported_total_tokens": sum(r["usage"]["total_tokens"] or 0 for r in logs),
               "calls_with_missing_total_tokens": sum(r["attempt"] > 0 and r["usage"]["total_tokens"] is None for r in logs)}
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Mode: {mode} | Report: {output / 'summary.json'}")

if __name__ == "__main__":
    main()
