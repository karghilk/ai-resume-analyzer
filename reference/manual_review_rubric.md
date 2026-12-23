# Manual verification — three resumes

Check these source files: resume_01.pdf, resume_02.txt, resume_03.pdf. The first two have explicit years; the third deliberately has no total experience, so the correct scalar is null.

For each resume, assign **0** when the field matches the source or is semantically equivalent and complete, or **1** when it is missing, incorrect, incomplete, or unsupported. For list fields, a missing or invented entry makes the field erroneous. A field with multiple problems still counts as one error; describe all issues in the note. Order and reasonable differences in punctuation are not errors. Evidence is a separate bonus field: check one exact source quote per skill and ensure each quote genuinely supports the skill. Do not treat a missing experience value as zero. Ignore hiring recommendations; this project extracts facts only.

The denominator is 3 resumes × 6 core fields = 18 checks (plus 3 evidence checks). Run the interactive reviewer after real model outputs have been produced. The reference file contains authored example answers, not LLM responses. A correct alternative to a reference answer is acceptable if the source supports it.
