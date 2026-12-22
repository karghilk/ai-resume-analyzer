import json
import unittest

from pydantic import ValidationError
from task3_validation.validation import ResumeData, extract_with_retry
from task3_validation.run_task3 import DemoLLM

GOOD = {"candidate_name": "Maya Demo", "skills": ["Python"], "years_of_experience": 5,
        "education": [], "strengths": [], "gaps": []}

class ValidationTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(ResumeData.model_validate_json(json.dumps(GOOD)).years_of_experience, 5)

    def test_range(self):
        for years in (-1, 51):
            with self.subTest(years=years), self.assertRaises(ValidationError):
                ResumeData.model_validate_json(json.dumps({**GOOD, "years_of_experience": years}))

    def test_boundaries_and_null(self):
        for years in (0, 50, None):
            self.assertEqual(ResumeData.model_validate_json(json.dumps({**GOOD, "years_of_experience": years})).years_of_experience, years)

    def test_nonempty_skills(self):
        for skills in ([], [" "], ["Python", "python"]):
            with self.subTest(skills=skills), self.assertRaises(ValidationError):
                ResumeData.model_validate_json(json.dumps({**GOOD, "skills": skills}))

    def test_reject_string_year(self):
        with self.assertRaises(ValidationError):
            ResumeData.model_validate_json(json.dumps({**GOOD, "years_of_experience": "5"}))

    def test_reject_invalid_json(self):
        with self.assertRaises(ValidationError):
            ResumeData.model_validate_json("not JSON")

    def test_extra_fields(self):
        with self.assertRaises(ValidationError):
            ResumeData.model_validate_json(json.dumps({**GOOD, "unexpected": True}))

    def test_retry_with_feedback_and_usage(self):
        class Capture(DemoLLM):
            def __init__(self):
                super().__init__()
                self.requests = []
            def create_chat_completion(self, **kwargs):
                self.requests.append(kwargs)
                return super().create_chat_completion(**kwargs)
        model = Capture()
        logs = []
        result = extract_with_retry(model, "Messy: Python, 5 years", case_id="demo", on_attempt=logs.append, mode="test_double")
        self.assertTrue(result["ok"])
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(len(logs), 2)
        self.assertIn("less than or equal to 50", model.requests[1]["messages"][1]["content"])
        self.assertEqual(logs[0]["usage"]["total_tokens"], 280)
        self.assertEqual(logs[0]["usage_source"], "simulated_test_usage")
        self.assertTrue(all(req["temperature"] == 0 for req in model.requests))

    def test_retry_exhaustion(self):
        model = DemoLLM(always_fail=True)
        logs = []
        result = extract_with_retry(model, "Python", case_id="demo", on_attempt=logs.append, mode="test_double")
        self.assertFalse(result["ok"])
        self.assertEqual(model.calls, 3)
        self.assertEqual(result["failure"]["code"], "RETRY_EXHAUSTED")

    def test_empty_no_model_call(self):
        model = DemoLLM()
        logs = []
        result = extract_with_retry(model, " \n ", case_id="empty", on_attempt=logs.append, mode="test_double")
        self.assertEqual(model.calls, 0)
        self.assertEqual(result["failure"]["code"], "EMPTY_RESUME")
        self.assertEqual(logs[0]["usage"]["total_tokens"], 0)

    def test_missing_usage_is_null(self):
        class NoUsage:
            def create_chat_completion(self, **kwargs):
                return {"choices": [{"message": {"content": json.dumps(GOOD)}, "finish_reason": "stop"}]}
        logs = []
        self.assertTrue(extract_with_retry(NoUsage(), "Python", case_id="demo", on_attempt=logs.append)["ok"])
        self.assertIsNone(logs[0]["usage"]["total_tokens"])

if __name__ == "__main__":
    unittest.main()
