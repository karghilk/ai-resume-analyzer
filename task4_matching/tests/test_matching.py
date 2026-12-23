import csv
import json
import tempfile
import unittest
from pathlib import Path

from task4_matching.matching import ROOT, keyword_match, load_candidates, load_jobs, score_once, competition_rank, run_batch

class StubLLM:
    """Scripted test double; outputs are not model predictions."""
    def __init__(self, error=False):
        self.calls = []
        self.error = error

    def create_chat_completion(self, **kwargs):
        self.calls.append(kwargs)
        payload = json.loads(kwargs["messages"][1]["content"])
        record = keyword_match(payload["resume_data"]["skills"], payload["required_skills"])
        record["reasoning"] = "Scripted exact match for unit test only."
        content = "not JSON" if self.error else json.dumps(record)
        return {"choices": [{"message": {"content": content}, "finish_reason": "stop"}]}

class MatchingTests(unittest.TestCase):
    def setUp(self):
        self.jobs = load_jobs()
        self.candidates = load_candidates(ROOT / "fixtures/test_manifest.json", allow_fixture=True)

    def test_jobs_and_candidates(self):
        self.assertEqual(len(self.jobs), 2)
        self.assertEqual(len(self.candidates), 8)

    def test_reject_reference_in_live_runner(self):
        with self.assertRaises(ValueError):
            load_candidates(ROOT / "fixtures/test_manifest.json")

    def test_exact_match_case_insensitive(self):
        self.assertEqual(keyword_match([" python ", "SQL", "GitHub"], ["Python", "SQL", "Git"])["score"], 67)

    def test_zero_match(self):
        self.assertEqual(keyword_match(["CSS"], ["Python", "SQL"])["score"], 0)

    def test_all_match(self):
        self.assertEqual(keyword_match(["Python", "SQL"], ["Python", "SQL"])["score"], 100)

    def test_competition_rank(self):
        self.assertEqual(competition_rank(80, [100, 80, 80, None, 20]), 2)
        self.assertEqual(competition_rank(20, [100, 80, 80, None, 20]), 4)
        self.assertIsNone(competition_rank(None, [100, 80]))

    def test_score_request_no_identity(self):
        model = StubLLM()
        result = score_once(model, self.candidates[0], self.jobs[0], 1, mode="test_double")
        self.assertEqual(result["status"], "OK")
        self.assertTrue(result["evidence_ok"])
        request = model.calls[0]
        self.assertEqual(request["temperature"], 0.0)
        self.assertEqual(request["response_format"]["type"], "json_object")
        self.assertEqual(set(json.loads(request["messages"][1]["content"])["resume_data"]), {"skills"})

    def test_invalid_response_not_rankable(self):
        result = score_once(StubLLM(error=True), self.candidates[0], self.jobs[0], 1, mode="test_double")
        self.assertEqual(result["status"], "ERROR")
        self.assertIsNone(result["result"])

    def test_inconsistent_evidence_flagged(self):
        class Wrong(StubLLM):
            def create_chat_completion(self, **kwargs):
                return {"choices": [{"message": {"content": json.dumps({
                    "score": 100, "matched_skills": ["Docker", "Docker"], "missing_skills": [],
                    "reasoning": "Unsupported match"})}, "finish_reason": "stop"}]}
        row = score_once(Wrong(), self.candidates[0], self.jobs[0], 1, mode="test_double")
        self.assertEqual(row["status"], "OK")
        self.assertFalse(row["evidence_ok"])
        self.assertFalse(row["rubric_score_ok"])

    def test_batch_32_calls(self):
        model = StubLLM()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "results"
            summary = run_batch(model, self.candidates, self.jobs, out, metadata={}, mode="test_double")
            self.assertEqual(summary["attempted_calls"], 32)
            self.assertEqual(summary["consistent_score_pairs"], 16)
            self.assertEqual(len(model.calls), 32)
            with (out / "ranking_table.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 16)
            self.assertTrue(all(r["llm_minus_keyword"] == "0.0" for r in rows))

    def test_batch_invalid_scores_unranked_keyword_still_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "results"
            summary = run_batch(StubLLM(error=True), self.candidates, self.jobs, out, metadata={}, mode="test_double")
            self.assertEqual(summary["unranked_pairs"], 16)
            self.assertIsNone(summary["score_consistency_rate_among_valid_pairs"])
            with (out / "ranking_table.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertTrue(all(not r["llm_rank_provisional"] and r["keyword_rank"] for r in rows))

if __name__ == "__main__":
    unittest.main()
