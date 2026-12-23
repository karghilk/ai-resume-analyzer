"""Run one JSON-mode inference on each of the eight dummy resumes."""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

import extraction
from extraction import extract_resume, validate_result
from resume_input import read_resume

ROOT = Path(__file__).resolve().parent


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_batch(llm, input_dir, output_dir, model_metadata, *, mode="real_llm"):
    """Save the raw model output even if JSON/schema/evidence checks fail."""
    files = sorted(p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in {".pdf", ".txt"})
    if len(files) != 8 or len({p.stem for p in files}) != 8:
        raise ValueError("expected exactly eight resumes with unique filename stems")
    output_dir.mkdir(parents=True, exist_ok=False)
    print(f"Execution mode: {mode}", flush=True)
    results = []
    for path in files:
        row = {"file": path.name, "status": "ERROR", "result": None, "error": None, "finish_reason": None}
        raw = None
        try:
            resume = read_resume(path)
            raw, finish_reason = extract_resume(llm, resume)
            row["finish_reason"] = finish_reason
            if not isinstance(raw, str):
                raise ValueError("model returned no text")
            (output_dir / (path.stem + ".raw.txt")).write_text(raw, encoding="utf-8")
            row["result"] = json.loads(raw)
            if finish_reason == "length":
                raise ValueError("output truncated at max_tokens")
            validate_result(row["result"], resume)
            row["status"] = "OK"
        except Exception as exc:
            row["error"] = str(exc)
        write_json(output_dir / (path.stem + ".json"), row)
        results.append(row)
        print(f"{path.name}: {row['status']}" + (f" - {row['error']}" if row["error"] else ""), flush=True)
    manifest = {
        "mode": mode, "model": model_metadata,
        "prompt_version": extraction.PROMPT_VERSION, "schema_version": extraction.SCHEMA_VERSION,
        "temperature": 0.0, "seed": 42, "response_format": "json_schema",
        "attempted": len(results),
        "valid": sum(r["status"] == "OK" for r in results),
        "invalid": sum(r["status"] != "OK" for r in results),
        "results": results,
    }
    write_json(output_dir / "manifest.json", manifest)
    print(f"Completed: {manifest['attempted']} | Valid: {manifest['valid']} | Invalid: {manifest['invalid']}")
    print(f"Outputs: {output_dir}")
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, type=Path, help="existing Qwen2.5 Instruct GGUF file")
    parser.add_argument("--input", type=Path, default=ROOT / "samples")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs" / "task2-real")
    parser.add_argument("--threads", type=int, default=min(4, os.cpu_count() or 1))
    parser.add_argument("--version", choices=["1.0.0", "1.1.0"], default="1.0.0")
    args = parser.parse_args()
    extraction.configure_version(args.version)
    if not args.model.is_file():
        parser.error("GGUF model file not found; supply the full path to your local model")
    if args.output.exists():
        parser.error("output directory already exists; use --output with a fresh name to preserve prior results")
    try:
        from llama_cpp import Llama, __version__
    except ImportError:
        parser.error("llama-cpp-python is missing; use your earlier Qwen environment or install the CPU package")
    model_info = {"filename": args.model.name, "sha256": sha256_file(args.model), "llama_cpp_python": __version__}
    llm = Llama(model_path=str(args.model), chat_format="chatml", n_ctx=4096,
                n_threads=args.threads, n_gpu_layers=0, verbose=False, seed=42)
    summary = run_batch(llm, args.input, args.output, model_info)
    return 0 if summary["invalid"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
