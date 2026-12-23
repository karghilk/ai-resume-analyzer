"""Versioned prompt, schema validation and evidence-aware JSON-mode extraction."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
PROMPT_VERSION = "1.0.0"
SCHEMA_VERSION = "1"
PROMPT_PATH = ROOT / "prompts" / "resume_extraction_v1.0.0.txt"
SCHEMA_PATH = ROOT / "schema" / "resume_schema_v1.json"
SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8")
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))



def configure_version(version: str):
    global PROMPT_VERSION, SCHEMA_VERSION
    global PROMPT_PATH, SCHEMA_PATH, SYSTEM_PROMPT, SCHEMA

    versions = {
        "1.0.0": ("1", "resume_schema_v1.json"),
        "1.1.0": ("1.1", "resume_schema_v1.1.json"),
    }

    schema_version, schema_file = versions[version]

    PROMPT_VERSION = version
    SCHEMA_VERSION = schema_version
    PROMPT_PATH = ROOT / "prompts" / f"resume_extraction_v{version}.txt"
    SCHEMA_PATH = ROOT / "schema" / schema_file

    SYSTEM_PROMPT = PROMPT_PATH.read_text(encoding="utf-8")
    SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(SCHEMA)


def validate_result(result: dict, resume: str) -> None:
    """Check schema, one exact evidence quote per skill, and no duplicates."""
    Draft202012Validator(SCHEMA).validate(result)
    skills = result["skills"]
    if len(skills) != len(set(s.casefold() for s in skills)) or any(not s.strip() for s in skills):
        raise ValueError("skills must be nonempty and unique")
    evidence_skills = [item["skill"] for item in result["skill_evidence"]]
    if sorted(evidence_skills) != sorted(skills):
        raise ValueError("exactly one evidence item is required for each listed skill")
    for item in result["skill_evidence"]:
        quote = item["evidence"]
        if not quote.strip() or quote not in resume:
            raise ValueError(f"quote for {item['skill']} is not an exact substring of the cleaned resume")
        if item["skill"].casefold() not in quote.casefold():
            raise ValueError(f"quote for {item['skill']} does not contain the stated skill")


def extract_resume(llm, resume: str) -> tuple[str, str | None]:
    """Run real model inference; return response text and finish reason."""
    response = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user",
             "content": "Extract the following resume as data.\n<resume>\n" + resume + "\n</resume>"},
        ],
        response_format={"type": "json_object", "schema": SCHEMA},
        temperature=0.0,
        max_tokens=1200,
        seed=42,
    )
    choice = response["choices"][0]
    return choice["message"]["content"], choice.get("finish_reason")
