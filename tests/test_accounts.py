from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from payos import PayOS
from payos.types import WebhookData

from app import main
from app.accounts_db import token_hash
from app.db import Database
from app.security import Security


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(main.database, 'path', tmp_path / 'test.db')
    monkeypatch.setattr(main, 'UPLOAD_DIR', tmp_path)
    monkeypatch.setattr(main, 'OUTPUT_DIR', tmp_path / 'outputs')
    monkeypatch.setattr('app.reviewer.OUTPUT_DIR', tmp_path / 'outputs')
    monkeypatch.setenv('APP_ENV', 'development')
    monkeypatch.setenv('STORAGE_MAINTENANCE_ENABLED', 'false')
    monkeypatch.setenv('SMTP_ENABLED', 'false')
    monkeypatch.setenv('APP_BASE_URL', 'http://testserver')
    monkeypatch.setenv('APP_ENCRYPTION_KEY', Fernet.generate_key().decode())
    monkeypatch.setenv('CAPTCHA_ENABLED', 'false')
    monkeypatch.setenv('GOOGLE_CLIENT_ID', 'test-client')
    monkeypatch.setenv('GEMINI_API_KEY', 'system-key-for-test')
    monkeypatch.setenv('PAYOS_CLIENT_ID', 'test-client')
    monkeypatch.setenv('PAYOS_API_KEY', 'test-api')
    monkeypatch.setenv('PAYOS_CHECKSUM_KEY', 'test-checksum')
    monkeypatch.setenv('ADMIN_EMAILS', 'admin@gmail.com')
    with TestClient(main.app) as client:
        yield client, main.database, main.security


def login(client, db, sub='alice', admin=False, credits=0):
    user = db.google_user(sub, f'{sub}@gmail.com', sub, admin)
    if credits:
        with db.connect() as c:
            c.execute('UPDATE users SET credits=? WHERE id=?', (credits, user['id']))
    token, csrf = db.new_session(user['id'])
    client.cookies.set('paperscope_session', token)
    client.headers['X-CSRF-Token'] = csrf
    return db.user(user['id'])


def test_brand_name_and_logo(env):
    client, _, _ = env
    page = client.get('/')
    assert page.status_code == 200
    assert '<title>Liêm Research Paper</title>' in page.text
    assert page.text.count('/static/LRP.png') == 3
    logo = client.get('/static/LRP.png')
    assert logo.status_code == 200
    assert logo.headers['content-type'] == 'image/png'
    assert client.get('/openapi.json').json()['info']['title'] == 'Liêm Research Paper'


def paper(db, tmp_path, user_id, name='paper.pdf'):
    path = tmp_path / name
    path.write_bytes(b'%PDF-test')
    return db.upsert_paper({'title': name, 'filename': name, 'file_path': str(path), 'owner_id': user_id})


def test_all_private_routes_require_login(env):
    client, _, _ = env
    for path in ['/api/papers', '/api/papers/1', '/api/papers/1/file', '/api/reviews/1', '/api/dashboard',
                 '/api/wallet', '/api/wallet/orders/1', '/api/admin', '/api/auth/me']:
        assert client.get(path).status_code == 401, path
    assert client.post('/api/papers/1/review').status_code == 401
    assert client.get('/').status_code == 200


def test_tenant_isolation_including_statistics(env, tmp_path):
    client, db, _ = env
    alice = login(client, db)
    aid = paper(db, tmp_path, alice['id'])
    ar = db.create_review(aid, 'balanced', 'test')
    db.complete_review(ar, aid, {'scientific_quality': 5, 'overall_recommendation': 'Accept', 'journal_publication': 'No'}, '# Alice', '')
    bob = login(client, db, 'bob', admin=True)
    bid = paper(db, tmp_path, bob['id'], 'bob.pdf')
    legacy = paper(db, tmp_path, None, 'legacy.pdf')
    assert [p['id'] for p in client.get('/api/papers').json()] == [bid]
    dashboard = client.get('/api/dashboard').json()
    assert dashboard['counts']['total'] == 1
    assert dashboard['counts']['reviewed'] == 0
    assert dashboard['recommendations'] == []
    assert dashboard['average_scores']['scientific_quality'] == 0
    for path in [f'/api/papers/{aid}', f'/api/papers/{aid}/file', f'/api/reviews/{ar}', f'/api/papers/{legacy}']:
        assert client.get(path).status_code == 404
    assert client.post(f'/api/papers/{aid}/review').status_code == 404
    own = client.get(f'/api/papers/{bid}').json()
    assert 'file_path' not in own and 'owner_id' not in own


def test_csrf_origin_and_logout(env):
    client, db, _ = env
    login(client, db)
    csrf = client.headers.pop('X-CSRF-Token')
    assert client.patch('/api/profile', json={'name': 'New'}).status_code == 403
    client.headers['X-CSRF-Token'] = csrf
    assert client.patch('/api/profile', json={'name': 'New'}, headers={'Origin': 'https://attacker.invalid'}).status_code == 403
    assert client.patch('/api/profile', json={'name': 'New', 'role': 'admin'}).status_code == 422
    assert client.patch('/api/profile', json={'name': 'New', 'bio': 'Researcher'}).status_code == 200
    assert client.get('/api/auth/me').json()['user']['name'] == 'New'
    assert client.post('/api/auth/logout').status_code == 200
    assert client.get('/api/auth/me').status_code == 401


def test_key_encryption_and_secret_redaction(env):
    client, db, security = env
    user = login(client, db)
    key = 'personal-super-secret-key-12345'
    assert client.put('/api/profile/gemini-key', json={'key': key}).status_code == 200
    stored = db.user(user['id'])['gemini_key']
    assert stored != key and security.decrypt(stored) == key
    assert key not in client.get('/api/auth/me').text
    assert 'system-key-for-test' not in client.get('/api/config').text
    assert client.delete('/api/profile/gemini-key').status_code == 200
    assert db.user(user['id'])['gemini_key'] == ''


def test_invalid_encryption_key_has_actionable_error_without_secret(env, monkeypatch):
    _, _, security = env
    invalid = 'invalid-sensitive-key'
    monkeypatch.setenv('APP_ENCRYPTION_KEY', invalid)
    with pytest.raises(RuntimeError, match='APP_ENCRYPTION_KEY không hợp lệ') as error:
        security.cipher()
    assert invalid not in str(error.value)
    assert 'Fernet.generate_key()' in str(error.value)


def test_encryption_key_whitespace_and_existing_local_key(env, monkeypatch, tmp_path):
    _, _, security = env
    import app.security as module
    key = Fernet.generate_key()
    token = Fernet(key).encrypt(b'existing secret')
    monkeypatch.setenv('APP_ENCRYPTION_KEY', '  ' + key.decode() + '  ')
    assert security.cipher().decrypt(token) == b'existing secret'
    monkeypatch.setenv('APP_ENCRYPTION_KEY', '')
    monkeypatch.setattr(module, 'DATA_DIR', tmp_path)
    path = tmp_path / '.encryption-key'
    path.write_bytes(key + b'\n')
    assert security.cipher().decrypt(token) == b'existing secret'
    assert path.read_bytes() == key + b'\n'


@pytest.mark.parametrize('value', [None, '', 'false', ' FALSE '])
def test_disabled_captcha_needs_no_keys_decryption_or_network(env, monkeypatch, value):
    client, db, security = env
    import app.security as module
    if value is None:
        monkeypatch.delenv('CAPTCHA_ENABLED', raising=False)
    else:
        monkeypatch.setenv('CAPTCHA_ENABLED', value)
    monkeypatch.delenv('TURNSTILE_SITE_KEY', raising=False)
    monkeypatch.delenv('TURNSTILE_SECRET_KEY', raising=False)
    admin = db.google_user('test-admin', 'test@gmail.com', 'Admin', True)
    db.save_settings({'turnstile_secret_key': 'unreadable-unused-secret'}, admin['id'])
    def unexpected(*args, **kwargs):
        pytest.fail('Disabled CAPTCHA must not decrypt secrets or call Turnstile')
    monkeypatch.setattr(security, 'decrypt', unexpected)
    monkeypatch.setattr(module.httpx, 'post', unexpected)
    assert client.get('/api/config').json()['captcha_enabled'] is False
    for action in ['login', 'upload', 'review', 'topup']:
        security.captcha('', action)


def test_credit_reservation_duplicate_concurrent_and_refund(env, tmp_path):
    client, db, _ = env
    user = login(client, db, credits=10)
    pid = paper(db, tmp_path, user['id'])
    def reserve(_):
        return db.reserve_review(pid, user['id'], 'balanced', 'test', 'system')
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(reserve, range(6)))
    assert sum(created for _, created in results) == 1
    assert len({job['id'] for job, _ in results}) == 1
    assert db.user(user['id'])['credits'] == 0
    review = results[0][0]['id']
    db.fail_review(review, pid, 'failure')
    db.fail_review(review, pid, 'failure')
    assert db.user(user['id'])['credits'] == 10
    assert [r['delta'] for r in db.wallet(user['id'])['ledger']] == [10, -10]


def test_last_credit_cannot_fund_two_papers(env, tmp_path):
    client, db, _ = env
    user = login(client, db, credits=10)
    pids = [paper(db, tmp_path, user['id'], f'p{i}.pdf') for i in range(2)]
    def reserve(pid):
        try:
            db.reserve_review(pid, user['id'], 'balanced', 'test', 'system')
            return True
        except ValueError:
            return False
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(reserve, pids)) == 1
    assert db.user(user['id'])['credits'] == 0


@pytest.mark.parametrize('admin', [False, True])
def test_review_personal_key_and_failure_refund(env, tmp_path, monkeypatch, admin):
    client, db, security = env
    user = login(client, db, admin=admin, credits=0 if admin else 10)
    costs = {'system': 0, 'personal': 0} if admin else {'system': 10, 'personal': 3}
    assert client.get('/api/auth/me').json()['user']['review_costs'] == costs
    pid = paper(db, tmp_path, user['id'])
    personal_key = 'personal-secret-not-system-key'
    db.update_user(user['id'], gemini_key=security.encrypt(personal_key))
    used = []
    class FailingProvider:
        def __init__(self, model, api_key, review_type=None):
            used.append(api_key)
        def review(self, path, strictness):
            raise RuntimeError(personal_key)
    monkeypatch.setattr(main, 'GeminiReviewProvider', FailingProvider)
    for mode, expected_key in [('personal', personal_key), ('system', 'system-key-for-test')]:
        result = client.post(f'/api/papers/{pid}/review', data={'billing_mode': mode})
        assert result.status_code == 202
        review = client.get('/api/reviews/' + str(result.json()['review_id']))
        job = review.json()
        assert job['status'] == 'failed' and job['credit_cost'] == costs[mode]
        assert bool(job['refunded']) == (not admin)
        if admin:
            assert 'credit' not in job['error']
        assert personal_key not in review.text
        assert used[-1] == expected_key
        assert db.user(user['id'])['credits'] == user['credits']
    if admin:
        assert db.wallet(user['id'])['ledger'] == []


def test_review_success_charged_once_and_restart_refund(env, tmp_path, monkeypatch):
    client, db, _ = env
    user = login(client, db, credits=20)
    pid = paper(db, tmp_path, user['id'])
    class Provider:
        def __init__(self, **kwargs): pass
        def review(self, *args): return {'profile': {'title': 'Done'}}
    monkeypatch.setattr(main, 'GeminiReviewProvider', Provider)
    monkeypatch.setattr(main, 'write_artifacts', lambda *args: ({'overall_recommendation': 'Accept', 'journal_publication': 'No'}, '# Done', tmp_path / 'outputs' / 'mock'))
    result = client.post(f'/api/papers/{pid}/review')
    assert result.status_code == 202
    assert db.get_review(result.json()['review_id'])['status'] == 'completed'
    assert db.user(user['id'])['credits'] == 10
    job, _ = db.reserve_review(pid, user['id'], 'balanced', 'test', 'system')
    assert db.user(user['id'])['credits'] == 0
    db.recover_reviews(); db.recover_reviews()
    assert db.user(user['id'])['credits'] == 10
    assert db.get_review(job['id'])['status'] == 'failed'


def test_review_preconditions_do_not_debit(env, tmp_path):
    client, db, _ = env
    user = login(client, db)
    pid = paper(db, tmp_path, user['id'])
    assert client.post(f'/api/papers/{pid}/review', data={'role': 'admin', 'credit_cost': 0}).status_code == 409
    assert client.post(f'/api/papers/{pid}/review', data={'billing_mode': 'personal'}).status_code == 422
    assert client.post(f'/api/papers/{pid}/review', data={'billing_mode': 'free'}).status_code == 422
    assert db.wallet(user['id'])['ledger'] == []
    assert db.get_paper(pid)['reviews'] == []


def test_review_checks_active_owner_role_at_reservation(env, tmp_path):
    client, db, _ = env
    other = login(client, db)
    pid = paper(db, tmp_path, other['id'])
    admin = login(client, db, 'admin', admin=True)
    assert client.post(f'/api/papers/{pid}/review').status_code == 404
    own = paper(db, tmp_path, admin['id'], 'own.pdf')
    assert client.post(f'/api/papers/{own}/review', data={'billing_mode': 'personal'}).status_code == 422
    with db.connect() as c:
        c.execute("UPDATE users SET role='user' WHERE id=?", (admin['id'],))
    with pytest.raises(ValueError, match='Không đủ credit'):
        db.reserve_review(own, admin['id'], 'balanced', 'test', 'system')
    with db.connect() as c:
        c.execute("UPDATE users SET role='admin', disabled=1 WHERE id=?", (admin['id'],))
    with pytest.raises(LookupError):
        db.reserve_review(own, admin['id'], 'balanced', 'test', 'system')
    assert db.get_paper(own)['reviews'] == []


def signed_webhook(order, **changes):
    data = dict(order_code=order['id'], amount=order['amount'], description='PAPERSCOP', account_number='123',
                reference='transaction-1', transaction_date_time='2026-09-06 12:00:00', currency='VND',
                payment_link_id='payment-link', code='00', desc='Success')
    data.update(changes)
    payload = WebhookData(**data).model_dump_camel_case()
    sdk = PayOS(client_id='test', api_key='test', checksum_key='test-checksum')
    return {'code': '00', 'desc': 'success', 'success': True, 'data': payload,
            'signature': sdk.crypto.create_signature_from_object(payload, 'test-checksum')}


def test_signed_payos_webhook_mismatch_replay_and_unknown_order(env):
    client, db, _ = env
    user = login(client, db)
    order, _ = db.new_order(user['id'], 'request-1', 50000, 10)
    endpoint = '/api/payments/payos/webhook'
    payload = signed_webhook(order)
    assert client.post(endpoint, json={**payload, 'signature': 'forged'}).status_code == 400
    assert client.post(endpoint, json=signed_webhook(order, amount=5000)).status_code == 400
    assert client.post(endpoint, json=signed_webhook(order, currency='USD')).status_code == 200
    assert db.user(user['id'])['credits'] == 0
    assert client.post(endpoint, json=payload).status_code == 200
    assert client.post(endpoint, json=payload).status_code == 200
    assert db.user(user['id'])['credits'] == 10
    assert len(db.wallet(user['id'])['ledger']) == 1
    assert client.post(endpoint, json=signed_webhook({**order, 'id': 123})).status_code == 200
    assert db.user(user['id'])['credits'] == 10


def test_topup_minimum_integer_idempotency_and_snapshot(env, monkeypatch):
    client, db, security = env
    user = login(client, db)
    calls = []
    def create(body):
        calls.append(body)
        return SimpleNamespace(order_code=body.order_code, amount=body.amount, payment_link_id='payment-link',
                               checkout_url='https://pay.payos.vn/web/payment-link')
    monkeypatch.setattr(security, 'payos', lambda: SimpleNamespace(payment_requests=SimpleNamespace(create=create)))
    base = {'amount': 50000, 'request_id': '11111111-1111-4111-8111-111111111111'}
    for amount in [5000, 50001, 50000.1, True]:
        assert client.post('/api/wallet/topup', json={**base, 'amount': amount}).status_code == 422
    result = client.post('/api/wallet/topup', json=base)
    assert result.status_code == 201
    with db.connect() as c: c.execute('DELETE FROM rate_limits')
    assert client.post('/api/wallet/topup', json=base).json()['id'] == result.json()['id']
    assert len(calls) == 1
    assert db.user(user['id'])['credits'] == 0
    assert client.post('/api/wallet/topup', json={**base, 'amount': 100000}).status_code == 409
    db.save_settings({'credit_price_vnd': 10000}, user['id'])
    db.settle_order(result.json()['id'], 50000, 'payment-link')
    assert db.user(user['id'])['credits'] == 500


def test_payment_return_does_not_grant_credit_and_sync_is_scoped(env, monkeypatch):
    client, db, security = env
    alice = login(client, db)
    order, _ = db.new_order(alice['id'], 'request-1', 50000, 10)
    assert client.get(f'/?payment={order["id"]}&status=PAID').status_code == 200
    assert db.user(alice['id'])['credits'] == 0
    login(client, db, 'bob')
    assert client.get(f'/api/wallet/orders/{order["id"]}').status_code == 404
    assert client.post(f'/api/wallet/orders/{order["id"]}/sync').status_code == 404
    login(client, db)
    remote = SimpleNamespace(order_code=order['id'], amount=50000, amount_paid=50000, amount_remaining=0, id='payment-link', status='PAID')
    monkeypatch.setattr(security, 'payos', lambda: SimpleNamespace(payment_requests=SimpleNamespace(get=lambda _: remote)))
    assert client.post(f'/api/wallet/orders/{order["id"]}/sync').status_code == 200
    assert client.post(f'/api/wallet/orders/{order["id"]}/sync').status_code == 200
    assert db.user(alice['id'])['credits'] == 10


def test_admin_authorization_secret_settings_and_disable(env):
    client, db, security = env
    alice = login(client, db)
    assert client.get('/api/admin').status_code == 403
    admin = login(client, db, 'admin', admin=True)
    config = security.settings()
    config = {k: v for k, v in config.items() if not k.endswith('_configured')}
    config['gemini_api_key'] = 'changed-secret-key'
    result = client.put('/api/admin/settings', json=config)
    assert result.status_code == 200, result.text
    assert 'changed-secret-key' not in result.text
    assert 'changed-secret-key' not in client.get('/api/admin').text
    assert security.settings(reveal=True)['gemini_api_key'] == 'changed-secret-key'
    assert client.patch(f'/api/admin/users/{admin["id"]}', json={'role': 'user', 'disabled': False}).status_code == 422
    token, _ = db.new_session(alice['id'])
    assert client.patch(f'/api/admin/users/{alice["id"]}', json={'role': 'user', 'disabled': True}).status_code == 200
    client.cookies.set('paperscope_session', token)
    assert client.get('/api/auth/me').status_code == 401


def test_google_nonce_verification_cookie_and_replay(env, monkeypatch):
    client, db, _ = env
    from app.security import id_token
    nonce = client.get('/api/auth/challenge').json()['nonce']
    def verify(credential, request, audience):
        assert credential == 'valid-google-token' and audience == 'test-client'
        return {'sub': 'google-sub', 'email': 'admin@gmail.com', 'name': 'Admin', 'email_verified': True,
                'iss': 'https://accounts.google.com', 'aud': audience, 'nonce': nonce}
    monkeypatch.setattr(id_token, 'verify_oauth2_token', verify)
    body = {'credential': 'valid-google-token'}
    assert client.post('/api/auth/google', json=body).status_code == 403
    result = client.post('/api/auth/google', json=body, headers={'X-Login-Nonce': nonce})
    assert result.status_code == 200, result.text
    assert result.json()['user']['role'] == 'admin'
    assert 'HttpOnly' in result.headers['set-cookie'] and 'SameSite=lax' in result.headers['set-cookie']
    session_cookie = client.cookies.get('paperscope_session')
    with db.connect() as c:
        assert c.execute('SELECT token_hash FROM sessions').fetchone()[0] == token_hash(session_cookie)
    client.cookies.set('paperscope_login', nonce)
    assert client.post('/api/auth/google', json=body, headers={'X-Login-Nonce': nonce}).status_code == 401


@pytest.mark.parametrize('invalid', [{'email_verified': False}, {'nonce': 'bad'}, {'iss': 'https://evil'}, {'aud': 'other'}])
def test_google_rejects_invalid_claims(env, monkeypatch, invalid):
    client, db, _ = env
    from app.security import id_token
    nonce = client.get('/api/auth/challenge').json()['nonce']
    claims = {'sub': 'sub', 'email': 'x@gmail.com', 'email_verified': True, 'nonce': nonce,
              'iss': 'https://accounts.google.com', 'aud': 'test-client', **invalid}
    monkeypatch.setattr(id_token, 'verify_oauth2_token', lambda *args: claims)
    assert client.post('/api/auth/google', json={'credential': 'bad'}, headers={'X-Login-Nonce': nonce}).status_code == 401
    assert db.admin_overview()['users'] == []


def test_captcha_failure_hostname_action_and_rate_limit(env, monkeypatch):
    client, db, security = env
    login(client, db)
    monkeypatch.setenv('CAPTCHA_ENABLED', 'true')
    monkeypatch.setenv('TURNSTILE_SITE_KEY', 'site')
    monkeypatch.setenv('TURNSTILE_SECRET_KEY', 'secret')
    result = {'success': False}
    import app.security as module
    monkeypatch.setattr(module.httpx, 'post', lambda *args, **kwargs: SimpleNamespace(raise_for_status=lambda: None, json=lambda: result))
    with pytest.raises(Exception): security.captcha('token', 'review')
    result.update(success=True, action='login', hostname='testserver')
    with pytest.raises(Exception): security.captcha('token', 'review')
    result.update(action='review', hostname='evil')
    with pytest.raises(Exception): security.captcha('token', 'review')
    result['hostname'] = 'testserver'
    security.captcha('token', 'review')
    assert db.rate_limit('test', 1)
    assert not db.rate_limit('test', 1)


def test_legacy_migration_is_idempotent_and_private(tmp_path):
    import sqlite3
    from app.db import SCHEMA
    path = tmp_path / 'legacy.db'
    with sqlite3.connect(path) as c:
        c.executescript(SCHEMA)
        c.execute("INSERT INTO papers(title,filename,file_path,uploaded_at,updated_at) VALUES('Old','old.pdf','old.pdf','now','now')")
    db = Database(path)
    db.initialize(); db.initialize()
    assert db.get_paper(1)['owner_id'] is None
    user = db.google_user('admin', 'admin@gmail.com', 'Admin', True)
    assert db.list_papers(owner_id=user['id']) == []
    assert db.claim_legacy(user['id']) == 1
    assert db.claim_legacy(user['id']) == 0
    assert len(db.list_papers(owner_id=user['id'])) == 1


def test_review_request_replay_after_completion(env, tmp_path):
    client, db, _ = env
    user = login(client, db, credits=20)
    pid = paper(db, tmp_path, user['id'])
    job, created = db.reserve_review(pid, user['id'], 'balanced', 'test', 'system', 'stable-id')
    assert created
    db.complete_review(job['id'], pid, {'overall_recommendation': 'Accept', 'journal_publication': 'No'}, '# Review', '')
    replay, created = db.reserve_review(pid, user['id'], 'balanced', 'test', 'system', 'stable-id')
    assert not created and replay['id'] == job['id'] and replay['status'] == 'completed'
    assert db.user(user['id'])['credits'] == 10
    with pytest.raises(ValueError):
        db.reserve_review(pid, user['id'], 'strict', 'test', 'system', 'stable-id')


def test_request_body_bounds_and_unauthenticated_upload(env):
    client, db, _ = env
    assert client.post('/api/papers', content=b'unparsed', headers={'Content-Type': 'multipart/form-data'}).status_code == 401
    login(client, db)
    assert client.patch('/api/profile', content=b'x' * 65537, headers={'Content-Type': 'application/json'}).status_code == 413
    response = client.patch('/api/profile', content=iter([b'x' * 33000, b'x' * 33000]), headers={'Content-Type': 'application/json'})
    assert response.status_code == 413


def test_upload_ownership_and_invalid_pdf(env, monkeypatch, tmp_path):
    client, db, _ = env
    user = login(client, db)
    def extract(path):
        return {'title': 'PDF', 'filename': path.name, 'file_path': str(path)}, 'Text'
    monkeypatch.setattr(main, 'extract_pdf', extract)
    response = client.post('/api/papers', files={'file': ('paper.pdf', b'%PDF-data', 'application/pdf')})
    assert response.status_code == 201
    assert db.get_paper(response.json()['id'])['owner_id'] == user['id']
    assert 'file_path' not in response.json()
    assert client.post('/api/papers', files={'file': ('bad.doc', b'data', 'text/plain')}).status_code == 415
    def invalid(path): raise ValueError('bad')
    monkeypatch.setattr(main, 'extract_pdf', invalid)
    before = set(tmp_path.glob('*.pdf'))
    assert client.post('/api/papers', files={'file': ('invalid.pdf', b'invalid', 'application/pdf')}).status_code == 422
    assert set(tmp_path.glob('*.pdf')) == before


def test_server_lock_prevents_second_worker(tmp_path):
    from app.server_lock import server_lock
    path = tmp_path / 'server.db'
    with server_lock(path):
        with pytest.raises(RuntimeError):
            with server_lock(path):
                pass
    with server_lock(path):
        pass


def test_browser_account_workflows(env, monkeypatch, tmp_path):
    import os
    if os.getenv('PAPERSCOPE_BROWSER_TEST') != '1':
        pytest.skip('Set PAPERSCOPE_BROWSER_TEST=1 and install Playwright Chromium for browser verification')
    from urllib.parse import urlsplit
    from playwright.sync_api import sync_playwright, expect
    client, db, security = env
    monkeypatch.setenv('APP_BASE_URL', 'http://localhost:8000')
    monkeypatch.setenv('GOOGLE_CLIENT_ID', '')
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000})
        page.add_init_script("""window.loginWasVisible = false; setInterval(() => {
            const login = document.querySelector('#login-screen');
            if (login && getComputedStyle(login).display !== 'none') window.loginWasVisible = true;
        }, 10);""")
        page.on('pageerror', lambda error: errors.append(str(error)))
        def proxy(route):
            import time
            url = urlsplit(route.request.url)
            if url.hostname != 'localhost':
                route.abort(); return
            if url.path == '/api/auth/me':
                time.sleep(0.15)  # Observe the first paint while session verification is pending.
            response = client.request(route.request.method, url.path + ('?' + url.query if url.query else ''),
                                      content=route.request.post_data_buffer,
                                      headers={k: v for k, v in route.request.headers.items() if k not in {'host', 'content-length', 'cookie'}})
            route.fulfill(status=response.status_code, body=response.content,
                          headers={k: v for k, v in response.headers.items() if k not in {'content-length', 'content-encoding', 'set-cookie'}})
        page.route('**/*', proxy)
        page.goto('http://localhost:8000/')
        expect(page.locator('#login-screen')).to_be_visible()
        expect(page.locator('#login-status')).to_contain_text('GOOGLE_CLIENT_ID')
        monkeypatch.setenv('GOOGLE_CLIENT_ID', 'test-client')
        user = login(client, db, 'admin', admin=True, credits=10)
        paper(db, tmp_path, user['id'])
        page.reload()
        expect(page.locator('#metric-total')).to_have_text('1')
        assert page.evaluate('window.loginWasVisible') is False
        page.locator('[data-view="profile"]').click()
        expect(page.locator('#profile-view')).to_contain_text('key cá nhân dùng 0 credit')
        page.locator('#profile-form input[name="name"]').fill('Researcher Updated')
        page.locator('#profile-form button').click()
        expect(page.locator('#account-name')).to_have_text('Researcher Updated')
        page.locator('#key-form input').fill('personal-browser-test-secret')
        page.locator('#key-form button').click()
        expect(page.locator('#remove-key')).to_be_visible()
        assert security.decrypt(db.user(user['id'])['gemini_key']) == 'personal-browser-test-secret'
        page.locator('[data-view="wallet"]').click()
        expect(page.locator('#wallet-balance')).to_have_text('10')
        expect(page.locator('.wallet-hero')).to_contain_text('Key hệ thống: 0 credit')
        expect(page.locator('.wallet-hero')).to_contain_text('Key cá nhân: 0 credit')
        expect(page.locator('#credit-estimate')).to_have_text('Nhận 100 credit')
        page.locator('[data-amount="20000"]').click()
        expect(page.locator('#credit-estimate')).to_have_text('Nhận 200 credit')
        page.reload()
        expect(page.locator('#wallet-view')).to_be_visible()
        expect(page.locator('#wallet-balance')).to_have_text('10')
        assert page.evaluate('window.loginWasVisible') is False
        order, _ = db.new_order(user['id'], 'browser-return', 10000, 100)
        remote = SimpleNamespace(order_code=order['id'], amount=10000, amount_paid=10000, amount_remaining=0, id='return-link', status='PAID')
        monkeypatch.setattr(security, 'payos', lambda: SimpleNamespace(payment_requests=SimpleNamespace(get=lambda _: remote)))
        page.goto(f'http://localhost:8000/?payment={order["id"]}')
        expect(page.locator('#wallet-balance')).to_have_text('110')
        assert page.evaluate('window.loginWasVisible') is False
        assert 'payment=' not in page.url
        toast_box = page.locator('#toast-region').bounding_box()
        assert toast_box['y'] < 50 and toast_box['x'] > 800
        page.locator('[data-view="admin-review-types"]').click()
        expect(page.locator('#review-type-form')).to_be_visible()
        md = '# Journal rubric\nEvaluate the methods. Return a Markdown table and a list.'
        page.locator('#review-type-file').set_input_files({'name': 'Journal.md', 'mimeType': 'text/markdown', 'buffer': md.encode()})
        expect(page.locator('#review-type-form textarea')).to_have_value(md)
        page.locator('#review-type-form [type="submit"]').click()
        expect(page.locator('.review-type-card')).to_have_count(2)
        custom_id = db.list_review_types()[-1]['id']
        page.locator('[data-view="papers"]').click()
        page.locator('#paper-list [data-paper-id]').first.click()
        expect(page.locator('#review-type-1 option')).to_have_count(2)
        expect(page.locator('#billing-1 option')).to_have_text(['Hệ thống · 0 credit', 'Key cá nhân · 0 credit'])
        expect(page.locator('#drawer-body')).to_contain_text('Không giới hạn lượt review')
        page.locator('.review-options summary').click()
        page.locator('#venue_constraints-1').fill('Computer science')
        page.locator('#style_preferences-1').fill('Concise prose')
        page.locator('#review-type-1').select_option(str(custom_id))
        page.locator('#billing-1').select_option('personal')
        monkeypatch.setattr(main, 'run_review_job', lambda *args: None)
        page.locator('#start-review').click()
        expect(page.locator('.review-history')).to_contain_text('0 credit')
        job = db.get_paper(1)['reviews'][0]
        assert job['review_type_id'] == custom_id and job['billing_mode'] == 'personal'
        assert job['credit_cost'] == 0 and db.user(user['id'])['credits'] == 110
        report = '# Custom report\n\n| Item | Finding |\n| --- | --- |\n| Method | Good |\n\n- Evidence\n\n```text\n<script>window.injected=true</script>\n```'
        db.complete_review(job['id'], 1, {}, report, '')
        page.locator(f'[data-view-review="{job["id"]}"]').click(timeout=15000)
        expect(page.locator('#report-slot table')).to_be_visible()
        expect(page.locator('#report-slot ul li')).to_have_text('Evidence')
        assert page.locator('#report-slot .language-tabs').count() == 0
        assert page.evaluate('window.injected === undefined')
        page.locator('#close-drawer').click()
        page.locator('[data-view="admin-billing"]').click()
        expect(page.locator('#settings-form')).to_be_visible()
        page.locator('input[name="credit_price_vnd"]').fill('200')
        page.locator('#settings-form > button').click()
        expect(page.locator('.toast-region')).to_contain_text('Đã lưu cấu hình.')
        assert security.settings()['credit_price_vnd'] == 200
        page.set_viewport_size({'width': 390, 'height': 844})
        page.locator('#mobile-menu').click()
        page.locator('[data-view="wallet"]').click()
        expect(page.locator('#credit-estimate')).to_have_text('Nhận 50 credit')
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
        page.locator('#mobile-menu').click()
        page.locator('#logout').click()
        expect(page.locator('#login-screen')).to_be_visible()
        assert not errors, errors
        browser.close()


def test_review_type_admin_import_edit_disable_and_validation(env):
    client, db, _ = env
    login(client, db)
    types = client.get('/api/review-types').json()
    assert types[0]['id'] == 1 and types[0]['output_format'] == 'conference'
    assert 'instructions' not in types[0]
    assert client.get('/api/admin/review-types').status_code == 403
    assert client.post('/api/admin/review-types', json={'name': 'Bad', 'instructions': '# Test'}).status_code == 403
    login(client, db, 'admin', admin=True)
    markdown = '# Review tạp chí\nĐánh giá phương pháp và khuyến nghị chỉnh sửa.'
    result = client.post('/api/admin/review-types/import', data={'name': 'Tạp chí'},
                         files={'file': ('journal.md', markdown.encode('utf-8'), 'text/markdown')})
    assert result.status_code == 201, result.text
    template = result.json()
    assert template['instructions'] == markdown and template['output_format'] == 'markdown'
    assert client.get(f'/api/admin/review-types/{template["id"]}/file').text == markdown
    result = client.put(f'/api/admin/review-types/{template["id"]}', json={'name': 'Tạp chí v2', 'instructions': '# Changed', 'active': False})
    assert result.status_code == 200 and result.json()['revision'] == 2
    assert len(client.get('/api/review-types').json()) == 1
    for filename, content, expected in [('bad.txt', b'text', 415), ('empty.md', b' ', 422), ('invalid.md', b'\xff', 422), ('big.md', b'x' * 131073, 413)]:
        assert client.post('/api/admin/review-types/import', data={'name': 'Test'},
                           files={'file': (filename, content, 'text/markdown')}).status_code == expected
    for instructions in [' ', '\x00text']:
        assert client.post('/api/admin/review-types', json={'name': 'Test', 'instructions': instructions}).status_code == 422


def test_custom_review_uses_snapshot_without_conference_schema(env, tmp_path, monkeypatch):
    import json
    import app.reviewer as reviewer
    client, db, _ = env
    admin = login(client, db, 'admin', admin=True)
    user = login(client, db, credits=20)
    pid = paper(db, tmp_path, user['id'], 'paper.md')
    (tmp_path / 'paper.md').write_text('# Intro\n# Methods\nFull methods', encoding='utf-8')
    template = db.save_review_type(admin['id'], 'Method review', '', '# Original rubric: evaluate methods only')
    job, _ = db.reserve_review(pid, user['id'], 'balanced', 'test-model', 'personal', 'snapshot', template['id'])
    assert db.user(user['id'])['credits'] == 17
    snapshot = db.get_review(job['id'])
    assert snapshot['credit_cost'] == 3
    db.save_review_type(admin['id'], 'Changed name', '', '# Changed rubric', False, template['id'])
    request = {}
    def create(**kwargs):
        if 'evidence_supported' in kwargs['response_format']['schema']['properties']:
            return SimpleNamespace(output_text=json.dumps(dict(
                evidence_supported=True, coverage_complete=True, decision_consistent=True,
                corrections_actionable=True, translation_equivalent=True, corrections=[])))
        request.update(kwargs)
        return SimpleNamespace(output_text=json.dumps({'profile': {'title': 'Methods', 'authors': 'Author', 'paper_type': 'Methods'},
                                                       'visual_review': [], 'issues': [], 'evidence_ids': ['S2-C1'],
                                                       'coverage': [dict(topic='Methods', status='assessed', assessment='Clear',
                                                                         evidence_ids=['S2-C1'])],
                                                       'report_markdown': '# Methods assessment\nEvidence: [S2-C1].'}))
    monkeypatch.setattr(reviewer.genai, 'Client', lambda **kwargs: SimpleNamespace(
        interactions=SimpleNamespace(create=create), close=lambda: None))
    monkeypatch.setattr(reviewer, 'OUTPUT_DIR', tmp_path / 'outputs')
    main.run_review_job(job['id'], pid, tmp_path / 'paper.md', 'balanced', 'personal-test', 'test-model')
    completed = db.get_review(job['id'])
    assert completed['status'] == 'completed'
    assert completed['scores'] == {} and completed['recommendation'] is None
    assert completed['review_type_name'] == 'Method review'
    assert 'Original rubric' in request['system_instruction'] and 'Changed rubric' not in request['system_instruction']
    assert 'CANONICAL SPECIFICATION' not in request['system_instruction']
    assert 'Full methods' in request['input']
    assert request['response_format']['schema'] == reviewer.CUSTOM_REVIEW_SCHEMA
    folder = Path(completed['output_dir'])
    assert (folder / 'final_review.md').read_text(encoding='utf-8') == completed['report_markdown']
    assert (folder / 'review_template.md').read_text(encoding='utf-8') == template['instructions']
    assert not (folder / 'final_review_bilingual.md').exists()
    assert 'review_instructions' not in client.get(f'/api/reviews/{job["id"]}').json()
    assert db.dashboard(user['id'])['recommendations'] == []
    assert db.user(user['id'])['credits'] == 17
    with pytest.raises(ValueError):
        db.reserve_review(pid, user['id'], 'balanced', 'test', 'system', 'new-request', template['id'])
    assert db.user(user['id'])['credits'] == 17


def test_personal_key_requires_three_credits_and_refunds_three(env, tmp_path):
    client, db, security = env
    user = login(client, db, credits=2)
    db.update_user(user['id'], gemini_key=security.encrypt('personal-test-key'))
    pid = paper(db, tmp_path, user['id'])
    assert client.post(f'/api/papers/{pid}/review', data={'billing_mode': 'personal'}).status_code == 409
    assert db.user(user['id'])['credits'] == 2
    with db.connect() as c:
        c.execute('UPDATE users SET credits=3 WHERE id=?', (user['id'],))
    job, _ = db.reserve_review(pid, user['id'], 'balanced', 'test', 'personal')
    assert db.user(user['id'])['credits'] == 0
    db.fail_review(job['id'], pid, 'Provider failure')
    db.refund_review(job['id'])
    assert db.user(user['id'])['credits'] == 3
    assert [row['delta'] for row in db.wallet(user['id'])['ledger']] == [3, -3]


def test_new_topup_rate_and_minimum(env, monkeypatch):
    client, db, security = env
    user = login(client, db)
    def create(body):
        return SimpleNamespace(order_code=body.order_code, amount=body.amount, payment_link_id='payment-link',
                               checkout_url='https://pay.payos.vn/web/payment-link')
    monkeypatch.setattr(security, 'payos', lambda: SimpleNamespace(payment_requests=SimpleNamespace(create=create)))
    payload = {'amount': 10000, 'request_id': '22222222-2222-4222-8222-222222222222'}
    assert client.post('/api/wallet/topup', json={**payload, 'amount': 9900}).status_code == 422
    response = client.post('/api/wallet/topup', json=payload)
    assert response.status_code == 201 and response.json()['credits'] == 100
    db.settle_order(response.json()['id'], 10000, 'payment-link')
    assert db.user(user['id'])['credits'] == 100
    config = client.get('/api/config').json()
    assert (config['credit_price_vnd'], config['system_review_cost'], config['personal_review_cost'], config['minimum_topup_vnd']) == (100, 10, 3, 10000)


def test_credit_denomination_migration_once_with_pending_orders_and_refunds(env, tmp_path):
    client, db, _ = env
    user = login(client, db, credits=9)
    pid = paper(db, tmp_path, user['id'])
    review_id = db.create_review(pid, 'balanced', 'legacy')
    order, _ = db.new_order(user['id'], 'old-order', 50000, 10)
    with db.connect() as c:
        c.execute("DELETE FROM app_migrations WHERE name='credit_unit_v2'")
        c.execute("UPDATE settings SET value='5000' WHERE key='credit_price_vnd'")
        c.execute("UPDATE reviews SET credit_cost=1,billing_user_id=?,billing_mode='system' WHERE id=?", (user['id'], review_id))
        c.execute("INSERT INTO credit_ledger(user_id,delta,kind,reference) VALUES(?,10,'topup','old-topup')", (user['id'],))
        c.execute("INSERT INTO credit_ledger(user_id,delta,kind,reference) VALUES(?,-1,'review',?)", (user['id'], f'review:{review_id}'))
    db.migrate_credit_pricing(); db.migrate_credit_pricing()
    assert db.user(user['id'])['credits'] == 450
    assert db.order(order['id'])['credits'] == 500
    assert db.get_review(review_id)['credit_cost'] == 50
    assert sum(row['delta'] for row in db.wallet(user['id'])['ledger']) == 450
    db.recover_reviews()
    assert db.user(user['id'])['credits'] == 500
    db.settle_order(order['id'], 50000, 'payment-link')
    assert db.user(user['id'])['credits'] == 1000


def test_canonical_origin_preserves_payos_return_parameters(env):
    client, _, _ = env
    response = client.get('http://127.0.0.1:8000/?payment=123&cancelled=1', follow_redirects=False)
    assert response.status_code == 307
    assert response.headers['location'] == 'http://testserver/?payment=123&cancelled=1'
