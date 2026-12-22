import json
import os
import sys
from pathlib import Path

from llama_cpp import Llama, __version__
from task4_matching.matching import load_candidates, load_jobs, run_batch

model = Path(sys.argv[1])
checkpoint = Path(sys.argv[2])
output = Path(sys.argv[3])
manifest = Path("outputs/task2-v12/manifest.json")

candidates = load_candidates(manifest)
jobs = load_jobs()
prior = {}

expected = {
    (c["candidate_id"], j["job_id"], n)
    for c in candidates for j in jobs for n in (1, 2)
}

for line in (checkpoint / "attempts.jsonl").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    row = json.loads(line)
    key = (row["candidate_id"], row["job_id"], row["repeat"])

    if key not in expected or key in prior:
        raise ValueError("Unexpected or duplicate checkpoint record")

    if row["mode"] != "real_llm" or row["temperature"] != 0 or row["seed"] != 42:
        raise ValueError("Checkpoint settings do not match")

    prior[key] = row

print(f"Recovered: {len(prior)}")
print(f"Remaining: {32 - len(prior)}")

llm = Llama(
    model_path=str(model),
    chat_format="chatml",
    n_ctx=4096,
    n_gpu_layers=0,
    n_threads=min(4, os.cpu_count() or 1),
    verbose=False,
    seed=42
)

run_batch(
    llm, candidates, jobs, output,
    metadata={
        "model": model.name,
        "llama_cpp_python": __version__,
        "source_manifest": str(manifest),
        "resumed_from": str(checkpoint)
    },
    prior_attempts=prior
)
