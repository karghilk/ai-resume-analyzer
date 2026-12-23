import argparse
import json
import os
from pathlib import Path
from statistics import mean
from task5_api import main as api
from resume_input import read_resume
from task4_matching.matching import keyword_match

ROOT = Path(__file__).resolve().parents[1]
JOB = 'Required skills: Python, SQL, Docker, Git, Excel'

def norm(items):
    return {s.strip().casefold() for s in items if s.strip()}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--label', required=True, choices=['baseline', 'improved'])
    args = parser.parse_args()
    if os.getenv('LLM_PROVIDER', 'local') != 'local':
        raise SystemExit('This experiment requires the local provider.')
    records = json.loads((ROOT/'reference/expected_answers.json').read_text(encoding='utf-8'))['records']
    assert len(records) == 8
    out = ROOT/'task5_evaluation/results'/args.label
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    for filename, expected in sorted(records.items()):
        resume = read_resume(ROOT/'samples'/filename)
        gold = norm(expected['skills'])
        for run in (1, 2):
            row = {'file': filename, 'run': run, 'expected': sorted(gold), 'status': 'ERROR'}
            try:
                raw = api.infer(resume, JOB)
                choice = raw['choices'][0]
                row['raw'] = choice['message']['content']
                row['usage'] = raw.get('usage')
                if choice.get('finish_reason') == 'length':
                    raise ValueError('truncated')
                data = api.Extracted.model_validate_json(row['raw'])
                skills = api.unique([s for s in data.skills if s.casefold() in resume.casefold()])
                required = api.unique([s for s in data.required_skills if s.casefold() in JOB.casefold()])
                pred = norm(skills)
                row.update(status='OK', predicted=sorted(pred), false_positive=sorted(pred-gold), false_negative=sorted(gold-pred), tp=len(pred&gold), fp=len(pred-gold), fn=len(gold-pred), exact=pred==gold, score=keyword_match(skills, required)['score'] if required else None, required=required)
            except Exception as exc:
                row.update(error=type(exc).__name__, predicted=[], tp=0, fp=0, fn=len(gold), exact=False, score=None, false_negative=sorted(gold), false_positive=[])
            rows.append(row)
            with (out/'attempts.jsonl').open('a', encoding='utf-8') as f:
                f.write(json.dumps(row)+'\n')
            print(filename, run, row['status'], 'FP:', row['false_positive'], 'FN:', row['false_negative'], 'score:', row['score'], flush=True)
    tp, fp, fn = (sum(r[k] for r in rows) for k in ('tp','fp','fn'))
    p = tp/(tp+fp) if tp+fp else 0
    r = tp/(tp+fn) if tp+fn else 0
    diffs = [abs(a['score']-b['score']) for a,b in zip(rows[::2], rows[1::2]) if a['score'] is not None and b['score'] is not None]
    summary = dict(label=args.label, attempts=len(rows), valid=sum(x['status']=='OK' for x in rows), tp=tp, fp=fp, fn=fn, precision=p, recall=r, f1=2*p*r/(p+r) if p+r else 0, exact_skill_set_accuracy=sum(x['exact'] for x in rows)/len(rows), valid_score_pairs=len(diffs), average_absolute_score_difference=mean(diffs) if diffs else None)
    (out/'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
