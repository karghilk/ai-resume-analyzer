import json
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from task5_api.main import app

client = TestClient(app)
job = 'Required skills: Python, SQL, Docker'
resume = 'Arun Demo\nSkills: Python, SQL'

def response(content):
    return {'choices': [{'message': {'content': content}, 'finish_reason': 'stop'}],
            'usage': {'prompt_tokens': 10, 'completion_tokens': 5, 'total_tokens': 15}}

def valid():
    return response(json.dumps({'candidate_name': 'Arun Demo', 'skills': ['Python', 'SQL'], 'required_skills': ['Python', 'SQL', 'Docker']}))

def test_success():
    with patch('task5_api.main.call_model', AsyncMock(return_value=valid())) as mock:
        r = client.post('/analyze', data={'job_description': job}, files={'file': ('resume.txt', resume.encode(), 'text/plain')})
    assert r.status_code == 200
    assert r.json()['score'] == 67
    assert r.json()['matched_skills'] == ['Python', 'SQL']
    assert r.json()['missing_skills'] == ['Docker']
    assert r.json()['request_id'] == r.headers['x-request-id']
    assert mock.await_count == 1

def test_invalid_json_then_success():
    with patch('task5_api.main.call_model', AsyncMock(side_effect=[response('invalid'), valid()])) as mock:
        r = client.post('/analyze', data={'job_description': job, 'resume_text': resume})
    assert r.status_code == 200
    assert r.json()['token_usage']['total_tokens'] == 30
    assert mock.await_count == 2

def test_empty_file():
    with patch('task5_api.main.call_model', AsyncMock()) as mock:
        r = client.post('/analyze', data={'job_description': job}, files={'file': ('empty.txt', b'', 'text/plain')})
    assert r.status_code == 422
    assert mock.await_count == 0

def test_wrong_type():
    with patch('task5_api.main.call_model', AsyncMock()) as mock:
        r = client.post('/analyze', data={'job_description': job}, files={'file': ('bad.exe', b'abc', 'application/octet-stream')})
    assert r.status_code == 415
    assert mock.await_count == 0
