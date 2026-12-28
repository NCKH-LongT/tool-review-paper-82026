import json
import logging
from types import SimpleNamespace

import pytest

import app.review_log as review_log
import app.reviewer as reviewer
from app.ai_errors import AIOutputError, AIRequestError, error_code, log_detail, user_message
from test_reviewer import result_fixture


class ApiError(Exception):
    def __init__(self, status, message='Request contains an invalid argument.'):
        super().__init__(message)
        self.status_code = status


class RequestTimeoutError(Exception):
    pass


def provider(monkeypatch, *answers):
    calls, answers = [], list(answers)

    def create(**kwargs):
        calls.append(kwargs)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return SimpleNamespace(usage=None, output_text=answer if isinstance(answer, str) else json.dumps(answer))

    monkeypatch.setattr(reviewer.genai, 'Client', lambda **_: SimpleNamespace(interactions=SimpleNamespace(create=create)))
    monkeypatch.setattr(reviewer, 'extract_pdf', lambda _: ({'filename': 'paper.pdf'}, '[[PAGE 1]]\nText'))
    return reviewer.GeminiReviewProvider(model='test', api_key='secret-key'), calls


def test_conference_schema_is_sent_without_max_items(monkeypatch, tmp_path):
    subject, calls = provider(monkeypatch, result_fixture())
    subject.review(tmp_path / 'paper.pdf', 'balanced')
    sent = json.dumps(calls[0]['response_format']['schema'])
    assert 'maxItems' not in sent and 'At most 5 items.' in sent
    assert 'maxItems' in json.dumps(reviewer.REVIEW_SCHEMA)


def test_long_lists_are_cut_to_the_limit(monkeypatch, tmp_path):
    answer = result_fixture()
    answer['remarks']['strengths_en'] = answer['remarks']['strengths_vi'] = [str(i) for i in range(9)]
    subject, _ = provider(monkeypatch, answer)
    result = subject.review(tmp_path / 'paper.pdf', 'balanced')
    assert len(result['remarks']['strengths_en']) == len(result['remarks']['strengths_vi']) == 5


def test_rejected_schema_is_retried_once_as_text(monkeypatch, tmp_path):
    subject, calls = provider(monkeypatch, ApiError(400), result_fixture())
    assert subject.review(tmp_path / 'paper.pdf', 'balanced')['profile']['title'] == 'Paper'
    assert len(calls) == 2 and 'schema' not in calls[1]['response_format']
    assert '"overall_recommendation"' in calls[1]['system_instruction']


@pytest.mark.parametrize('error,code,count', [
    (ApiError(400), 'request', 2),
    (ApiError(400, 'API key not valid. Please pass a valid API key.'), 'key', 1),
    (ApiError(403), 'key', 1), (ApiError(429), 'quota', 1), (ApiError(404), 'model', 1),
    (ApiError(503), 'service', 1), (RequestTimeoutError(), 'timeout', 1),
])
def test_provider_errors_are_named(monkeypatch, tmp_path, error, code, count):
    subject, calls = provider(monkeypatch, error, error)
    with pytest.raises(AIRequestError) as caught:
        subject.review(tmp_path / 'paper.pdf', 'balanced')
    assert error_code(caught.value) == code and len(calls) == count
    assert f'[{code}]' in user_message(caught.value)


@pytest.mark.parametrize('change', [
    lambda r: r.pop('claims'),
    lambda r: r['criteria']['originality'].update(score=6),
    lambda r: r['remarks']['changes_vi'].append('Thừa'),
    lambda r: r['overall_recommendation'].update(decision='Weak Accept'),
])
def test_unusable_answers_are_output_errors(monkeypatch, tmp_path, change):
    answer = result_fixture()
    change(answer)
    subject, _ = provider(monkeypatch, answer)
    with pytest.raises(AIOutputError) as caught:
        subject.review(tmp_path / 'paper.pdf', 'balanced')
    assert error_code(caught.value) == 'output'


def test_logs_and_user_messages_hide_secrets():
    google = 'AIza' + 'x' * 35
    error = AIRequestError('key', 400, f'bad key secret-key and {google}')
    detail = log_detail(error, 'secret-key')
    assert 'status=400' in detail and 'secret-key' not in detail and google not in detail
    private = RuntimeError('private text')
    assert 'private text' not in log_detail(private) and 'private text' not in user_message(private)
    assert error_code(private) == 'internal'


def test_every_step_is_logged_without_private_text(monkeypatch, tmp_path, caplog):
    subject, _ = provider(monkeypatch, ApiError(400), result_fixture())
    caplog.set_level('INFO', logger='app')
    token = review_log.current_review.set(42)
    try:
        subject.review(tmp_path / 'paper.pdf', 'balanced')
    finally:
        review_log.current_review.reset(token)
    lines = [r.getMessage() for r in caplog.records]
    assert all(line.startswith('review=42 ') for line in lines)
    log = '\n'.join(lines)
    assert 'step=read_pdf state=done' in log and 'step=check_answer state=done' in log
    assert 'step=gemini state=failed' in log and 'code=request http=400' in log
    assert 'step=gemini state=done' in log and 'retrying without a schema' in log
    assert 'secret-key' not in log and '[[PAGE' not in log and result_fixture()['profile']['title'] not in log


def test_answer_text_in_a_provider_exception_is_not_logged(monkeypatch, tmp_path):
    subject, _ = provider(monkeypatch, ApiError(200, 'could not parse: private answer'))
    with pytest.raises(AIRequestError) as caught:
        subject.review(tmp_path / 'paper.pdf', 'balanced')
    assert 'private answer' not in log_detail(caught.value)


def test_info_lines_reach_stdout(monkeypatch, capsys):
    logger = logging.getLogger('app')
    monkeypatch.setattr(logger, 'handlers', [])
    monkeypatch.setattr(logger, 'level', logger.level)
    review_log.configure_logging()
    review_log.configure_logging()
    review_log.event('job', state='start')
    assert capsys.readouterr().out.count('step=job state=start') == 1


def test_refused_requests_are_logged_with_the_reason(caplog):
    with pytest.raises(review_log.HTTPException):
        with review_log.log_rejection(paper=7, key='system'):
            raise review_log.HTTPException(409, 'Không đủ credit.')
    assert 'status=409 reason=Không đủ credit. paper=7' in caplog.text
