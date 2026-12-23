"""Resume text extraction and input validation."""
import re
from pathlib import Path

import fitz
import tiktoken


class ResumeInputError(ValueError):
    """A readable error that can be reported for an individual file."""


PAGE_NUMBER = re.compile(r"^(?:page\s+\d+(?:\s*(?:of|/)\s*\d+)?|\d+\s*/\s*\d+|[-–]\s*\d+\s*[-–])$", re.I)
TITLE_HEADER = re.compile(r"^(?:resume|curriculum vitae|cv)$", re.I)


def clean_text(text: str) -> str:
    """Clean horizontal spacing and obvious page artifacts; preserve content lines."""
    output = []
    for raw_line in text.splitlines():
        line = re.sub(r"[ \t\u00a0]+", " ", raw_line).strip()
        if not line or PAGE_NUMBER.fullmatch(line) or TITLE_HEADER.fullmatch(line):
            continue
        output.append(line)
    return "\n".join(output)


def _read_pdf(path: Path) -> str:
    try:
        with fitz.open(path) as document:
            if document.needs_pass:
                raise ResumeInputError("password-protected PDF")
            pages = [clean_text(page.get_text("text", sort=True)).splitlines()
                     for page in document]
            has_images = any(page.get_images() for page in document)
    except ResumeInputError:
        raise
    except (RuntimeError, OSError, ValueError) as exc:
        raise ResumeInputError(f"cannot open PDF: {exc}") from exc

    # Suppress repeated boundary lines on later pages only, preserving the
    # first occurrence (a header could contain the candidate's name).
    seen_first, seen_last = set(), set()
    combined = []
    for lines in pages:
        if not lines:
            continue
        first, last = lines[0], lines[-1]
        for i, line in enumerate(lines):
            if i == 0 and line in seen_first:
                continue
            if i == len(lines) - 1 and line in seen_last:
                continue
            combined.append(line)
        seen_first.add(first)
        seen_last.add(last)
    if not combined:
        if has_images:
            raise ResumeInputError("no text found (scanned file; OCR required)")
        raise ResumeInputError("no text found (empty or non-text PDF)")
    return "\n".join(combined)


def read_resume(path: str | Path) -> str:
    """Read PDF or UTF-8 TXT, return clean text or raise ResumeInputError."""
    path = Path(path)
    if not path.is_file():
        raise ResumeInputError("file not found")
    extension = path.suffix.lower()
    if extension == ".pdf":
        text = _read_pdf(path)
    elif extension == ".txt":
        try:
            text = clean_text(path.read_text(encoding="utf-8-sig"))
        except UnicodeError as exc:
            raise ResumeInputError("text must be UTF-8 encoded") from exc
        except OSError as exc:
            raise ResumeInputError(f"cannot read text file: {exc}") from exc
    else:
        raise ResumeInputError("unsupported format (use PDF or TXT)")
    if not text.strip():
        raise ResumeInputError("no text found (empty file)")
    return text


def token_count(text: str) -> int:
    """Exact cl100k_base token count; not a Qwen model token count."""
    return len(tiktoken.get_encoding("cl100k_base").encode(text, disallowed_special=()))
