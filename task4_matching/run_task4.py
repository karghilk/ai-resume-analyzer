import argparse
import os
from pathlib import Path

from .matching import load_candidates, load_jobs, run_batch

def main():
    parser = argparse.ArgumentParser(description="Synthetic-only skills matching lab")
    parser.add_argument("--manifest", type=Path, default=Path("outputs/task2-v12/manifest.json"))
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("outputs/task4-live"))
    parser.add_argument("--threads", type=int, default=min(4, os.cpu_count() or 1))
    args = parser.parse_args()
    if not args.model.is_file():
        parser.error("GGUF model file not found")
    if not args.manifest.is_file():
        parser.error("Part 1 output manifest not found; use --manifest with the actual v1.2.0 manifest")
    if args.output.exists():
        parser.error("output folder exists; provide a fresh --output")
    candidates = load_candidates(args.manifest)
    jobs = load_jobs()
    from llama_cpp import Llama, __version__
    llm = Llama(model_path=str(args.model), chat_format="chatml", n_ctx=4096,
                n_gpu_layers=0, n_threads=args.threads, verbose=False, seed=42)
    run_batch(llm, candidates, jobs, args.output,
              metadata={"model": args.model.name, "llama_cpp_python": __version__, "source_manifest": str(args.manifest)})

if __name__ == "__main__":
    main()
