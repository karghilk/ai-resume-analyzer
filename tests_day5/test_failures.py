import unittest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from task5_api.main import app


class RateLimitError(Exception):
    status_code = 429


class FailureTests(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.payload = {
            "resume_text": "Arun Kumar. Skills: Python, SQL.",
            "job_description": "Required skills: Python, SQL."
        }

    def verify_failure(self, name, mock, expected):
        with patch("task5_api.main.call_model", mock):
            response = self.client.post(
                "/analyze", data=self.payload
            )

        print(
            f"\n{name} | {response.status_code} | "
            f"{response.json().get('detail')} | "
            f"Attempts: {mock.await_count}"
        )

        self.assertEqual(response.status_code, expected)
        self.assertEqual(mock.await_count, 2)
        self.assertIn("x-request-id", response.headers)

    def test_timeout(self):
        mock = AsyncMock(side_effect=TimeoutError())
        self.verify_failure("LLM timeout", mock, 503)

    def test_rate_limit(self):
        mock = AsyncMock(side_effect=RateLimitError())
        self.verify_failure("LLM rate limit", mock, 503)

    def test_invalid_json(self):
        mock = AsyncMock(return_value={
            "choices": [{
                "message": {"content": "invalid JSON"},
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": 10,
                "completion_tokens": 5,
                "total_tokens": 15
            }
        })
        self.verify_failure("Invalid JSON", mock, 502)


if __name__ == "__main__":
    unittest.main(verbosity=2)
