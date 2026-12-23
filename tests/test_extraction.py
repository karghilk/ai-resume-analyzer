import copy
import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError
from extraction import SCHEMA, SYSTEM_PROMPT, extract_resume, validate_result
from resume_input import read_resume
from run_task2 import run_batch

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = json.loads((ROOT / "reference/expected_answers.json").read_text(encoding="utf-8"))["records"]


class StubLLM:
    """Test double only. Never presented as live inference."""
    def __init__(self, invalid=False):
        self.calls = []
        self.invalid = invalid

    def create_chat_completion(self, **kwargs):
        self.calls.append(kwargs)
        n = len(self.calls)
        sample = sorted(REFERENCES)[n - 1]
        data = REFERENCES[sample]
        content = json.dumps(data)
        if self.invalid and n == 2:
            content = "not JSON"
        return {"choices": [{"message": {"content": content}, "finish_reason": "stop"}]}


class TestExtraction(unittest.TestCase):
    def setUp(self):
        self.resume = read_resume(ROOT / "samples/resume_01.pdf")
        self.record = copy.deepcopy(REFERENCES["resume_01.pdf"])

    def test_schema_is_valid(self):
        Draft202012Validator.check_schema(SCHEMA)

    def test_prompt_sections(self):
        for section in ("ROLE", "TASK", "OUTPUT FORMAT", "CONSTRAINTS"):
            self.assertIn(section, SYSTEM_PROMPT)

    def test_all_reference_records(self):
        for filename, record in REFERENCES.items():
            with self.subTest(filename=filename):
                validate_result(record, read_resume(ROOT / "samples" / filename))

    def test_missing_name_allowed(self):
        self.record["candidate_name"] = None
        validate_result(self.record, self.resume)

    def test_unknown_experience_null(self):
        self.assertIsNone(REFERENCES["resume_03.pdf"]["years_of_experience"])
        validate_result(REFERENCES["resume_03.pdf"], read_resume(ROOT / "samples/resume_03.pdf"))

    def test_zero_experience_not_null(self):
        self.assertEqual(REFERENCES["resume_08.txt"]["years_of_experience"], 0)

    def test_decimal_experience(self):
        self.assertEqual(REFERENCES["resume_05.pdf"]["years_of_experience"], 1.5)

    def test_missing_key_rejected(self):
        del self.record["education"]
        with self.assertRaises(ValidationError):
            validate_result(self.record, self.resume)

    def test_wrong_type_rejected(self):
        self.record["years_of_experience"] = "two years"
        with self.assertRaises(ValidationError):
            validate_result(self.record, self.resume)

    def test_negative_experience_rejected(self):
        self.record["years_of_experience"] = -1
        with self.assertRaises(ValidationError):
            validate_result(self.record, self.resume)

    def test_extra_key_rejected(self):
        self.record["recommendation"] = "hire"
        with self.assertRaises(ValidationError):
            validate_result(self.record, self.resume)

    def test_hallucinated_quote_rejected(self):
        self.record["skill_evidence"][0]["evidence"] = "Python expert in space exploration."
        with self.assertRaisesRegex(ValueError, "exact substring"):
            validate_result(self.record, self.resume)

    def test_irrelevant_quote_rejected(self):
        self.record["skill_evidence"][0]["evidence"] = "Candidate: Ananya Demo"
        with self.assertRaisesRegex(ValueError, "does not contain"):
            validate_result(self.record, self.resume)

    def test_missing_skill_evidence_rejected(self):
        self.record["skill_evidence"].pop()
        with self.assertRaisesRegex(ValueError, "one evidence"):
            validate_result(self.record, self.resume)

    def test_duplicate_skill_rejected(self):
        self.record["skills"].append("Python")
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_result(self.record, self.resume)

    def test_json_mode_temperature(self):
        stub = StubLLM()
        raw, reason = extract_resume(stub, self.resume)
        self.assertEqual(stub.calls[0]["temperature"], 0.0)
        self.assertEqual(stub.calls[0]["response_format"], {"type": "json_object", "schema": SCHEMA})
        self.assertEqual(stub.calls[0]["seed"], 42)
        self.assertEqual(reason, "stop")
        validate_result(json.loads(raw), self.resume)

    def test_batch_eight_inputs_with_test_double(self):
        with tempfile.TemporaryDirectory() as tmp:
            stub = StubLLM()
            out = Path(tmp) / "fixture-result"
            manifest = run_batch(stub, ROOT / "samples", out, {"filename": "TEST_DOUBLE"}, mode="test_double")
            self.assertEqual(manifest["mode"], "test_double")
            self.assertEqual(manifest["attempted"], 8)
            self.assertEqual(manifest["valid"], 8)
            self.assertEqual(len(stub.calls), 8)
            self.assertTrue((out / "manifest.json").is_file())

    def test_batch_keeps_raw_and_continues_on_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            stub = StubLLM(invalid=True)
            out = Path(tmp) / "fixture-result"
            manifest = run_batch(stub, ROOT / "samples", out, {"filename": "TEST_DOUBLE"}, mode="test_double")
            self.assertEqual(manifest["attempted"], 8)
            self.assertEqual(manifest["valid"], 7)
            self.assertEqual(manifest["invalid"], 1)
            self.assertEqual((out / "resume_02.raw.txt").read_text(), "not JSON")
            self.assertEqual(len(stub.calls), 8)


if __name__ == "__main__":
    unittest.main()
