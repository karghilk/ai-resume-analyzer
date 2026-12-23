import tempfile
import unittest
from pathlib import Path

from resume_input import ResumeInputError, clean_text, read_resume, token_count

ROOT = Path(__file__).resolve().parents[1]


class TestResumeInput(unittest.TestCase):
    def test_all_eight_valid(self):
        files = sorted((ROOT / "samples").glob("resume_*"))
        self.assertEqual(len(files), 8)
        self.assertEqual(sum(p.suffix == ".pdf" for p in files), 4)
        for path in files:
            with self.subTest(path=path):
                self.assertIn("Candidate:", read_resume(path))

    def test_pdf_text(self):
        self.assertIn("Ananya Demo", read_resume(ROOT / "samples/resume_01.pdf"))

    def test_text(self):
        self.assertIn("Bala Demo", read_resume(ROOT / "samples/resume_02.txt"))

    def test_multipage(self):
        text = read_resume(ROOT / "samples/resume_07.pdf")
        self.assertIn("Gita Demo", text)
        self.assertIn("shared glossary", text)
        self.assertNotIn("Page 1 of 2", text)

    def test_cleaning(self):
        self.assertEqual(clean_text("RESUME\n\nA   B\n Page 1 of 2\nExperience: 2 years"), "A B\nExperience: 2 years")

    def test_scanned(self):
        with self.assertRaisesRegex(ResumeInputError, "scanned"):
            read_resume(ROOT / "fixtures/scanned.pdf")

    def test_empty_pdf(self):
        with self.assertRaisesRegex(ResumeInputError, "no text"):
            read_resume(ROOT / "fixtures/empty.pdf")

    def test_empty_text(self):
        with self.assertRaisesRegex(ResumeInputError, "empty"):
            read_resume(ROOT / "fixtures/empty.txt")

    def test_missing(self):
        with self.assertRaisesRegex(ResumeInputError, "not found"):
            read_resume(ROOT / "absent.pdf")

    def test_bad_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.docx"
            path.write_text("test")
            with self.assertRaisesRegex(ResumeInputError, "unsupported"):
                read_resume(path)

    def test_token_count(self):
        self.assertEqual(token_count("Hello world"), 2)

    def test_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.txt"
            path.write_text("Name: Test", encoding="utf-8-sig")
            self.assertEqual(read_resume(path), "Name: Test")

    def test_corrupt_pdf(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.pdf"
            path.write_text("not a pdf")
            with self.assertRaises(ResumeInputError):
                read_resume(path)


if __name__ == "__main__":
    unittest.main()
