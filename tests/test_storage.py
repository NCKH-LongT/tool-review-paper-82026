import hashlib
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app import main
from app.storage import Drive
from app.storage_db import MB
from test_accounts import env, login, paper
from test_formats import pdf_bytes


def setting(db, user, **values):
    db.save_settings(values, user['id'])


def upload(client, name='paper.pdf', content=None):
    return client.post('/api/papers', files={'file': (name, content or pdf_bytes(), 'application/pdf')})


def buy(db, user_id, units):
    quote = db.storage_quote(user_id, 'add', units)
    return db.buy_storage(user_id, quote['id'], str(uuid4()))


def test_upload_quota_releases_reservation_and_shows_owned_files(env, tmp_path):
    client, db, _ = env
    user = login(client, db, admin=True)
    setting(db, user, storage_base_mb=1, upload_max_mb=2)
    content = pdf_bytes() + b' ' * (600 * 1024)
    first = upload(client, content=content)
    assert first.status_code == 201
    second = upload(client, content=content)
    assert second.status_code == 413
    assert second.json()['detail']['code'] == 'storage_quota_exceeded'
    summary = client.get('/api/storage').json()
    assert summary['used_bytes'] == len(content) and summary['reserved_bytes'] == 0
    assert summary['papers'][0]['filename'] == 'paper.pdf'
    assert len(list(tmp_path.glob('*_paper.pdf'))) == 1
    assert upload(client, content=b'broken').status_code == 422
    assert client.get('/api/storage').json()['reserved_bytes'] == 0
    assert len(list(tmp_path.glob('*_paper.pdf'))) == 1


def test_simultaneous_uploads_cannot_overbook(env):
    client, db, _ = env
    user = login(client, db)
    setting(db, user, storage_base_mb=1)
    def reserve(_):
        try:
            return db.reserve_upload(user['id'], 700 * 1024)
        except HTTPException as error:
            return error.status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(reserve, range(2)))
    assert len([r for r in results if isinstance(r, str)]) == 1
    assert results.count(413) == 1
    assert db.storage_usage(user['id'])['reserved_bytes'] == 700 * 1024


def test_expiry_during_parse_rechecks_capacity_and_cleans_file(env, monkeypatch, tmp_path):
    client, db, _ = env
    user = login(client, db, credits=100)
    setting(db, user, storage_base_mb=1)
    buy(db, user['id'], 1)
    extract = main.extract_pdf
    def expire(path):
        with db.connect() as c:
            c.execute('UPDATE storage_subscriptions SET expires_at=1 WHERE user_id=?', (user['id'],))
        return extract(path)
    monkeypatch.setattr(main, 'extract_pdf', expire)
    result = upload(client, content=pdf_bytes() + b' ' * MB)
    assert result.status_code == 413
    assert db.storage_usage(user['id'])['reserved_bytes'] == 0
    assert db.list_papers(owner_id=user['id']) == []
    assert not list(tmp_path.glob('*_paper.pdf'))


def test_purchases_atomic_price_snapshot_shared_expiry(env, monkeypatch):
    client, db, _ = env
    user = login(client, db, credits=200)
    # Mock only the storage module's clock, not the sessions' clock.
    monkeypatch.setattr('app.storage_db.time', type('Clock', (), {'time': staticmethod(lambda: 2000000000)})())
    monkeypatch.setattr('app.storage_subscription.time', type('Clock', (), {'time': staticmethod(lambda: 2000000000)})())
    request_id = str(uuid4())
    quote = db.storage_quote(user['id'], 'add', 2)
    with ThreadPoolExecutor(max_workers=6) as pool:
        purchases = list(pool.map(lambda _: db.buy_storage(user['id'], quote['id'], request_id), range(6)))
    assert len({p['id'] for p in purchases}) == 1
    assert db.user(user['id'])['credits'] == 180
    first = purchases[0]
    old_quote = db.storage_quote(user['id'], 'add', 1)
    setting(db, user, storage_price_credits=15)
    assert db.buy_storage(user['id'], quote['id'], request_id) == first
    with pytest.raises(HTTPException) as error:
        db.buy_storage(user['id'], old_quote['id'], str(uuid4()))
    assert error.value.status_code == 409
    monkeypatch.setattr('app.storage_db.time', type('Clock', (), {'time': staticmethod(lambda: 2000000000 + 10 * 86400)})())
    monkeypatch.setattr('app.storage_subscription.time', type('Clock', (), {'time': staticmethod(lambda: 2000000000 + 10 * 86400)})())
    second = buy(db, user['id'], 1)
    assert second['expires_at'] == first['expires_at']
    assert db.storage_usage(user['id'])['extra_bytes'] == 300 * MB
    monkeypatch.setattr('app.storage_db.time', type('Clock', (), {'time': staticmethod(lambda: first['expires_at'])})())
    monkeypatch.setattr('app.storage_subscription.time', type('Clock', (), {'time': staticmethod(lambda: first['expires_at'])})())
    assert db.storage_usage(user['id'])['extra_bytes'] == 0
    assert db.user(user['id'])['credits'] == 165
    assert len([r for r in db.wallet(user['id'])['ledger'] if r['kind'] == 'storage']) == 2


def test_concurrent_purchase_cannot_overspend(env):
    client, db, _ = env
    user = login(client, db, credits=10)
    def attempt(_):
        try:
            return buy(db, user['id'], 1)
        except HTTPException as error:
            return error.status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, range(2)))
    assert sum(isinstance(r, dict) for r in results) == 1 and results.count(409) == 1
    assert db.user(user['id'])['credits'] == 0


def add_output(db, user, paper_id, content=b'report bytes'):
    job, _ = db.reserve_review(paper_id, user['id'], 'balanced', 'mock', 'system', str(uuid4()))
    directory = main.OUTPUT_DIR / 'manuscript' / f"review_{job['id']}_balanced"
    directory.mkdir(parents=True)
    (directory / 'final_review_bilingual.md').write_bytes(content)
    main.storage.register_outputs(paper_id, job['id'], directory)
    db.complete_review(job['id'], paper_id, {}, content.decode(), str(directory))
    return job, directory


def test_hard_delete_ownership_cascade_outputs_and_ledger(env, tmp_path):
    client, db, _ = env
    alice = login(client, db, credits=100)
    result = upload(client).json()
    pid = result['id']
    original = Path(db.get_paper(pid)['file_path'])
    job, directory = add_output(db, alice, pid)
    check, _ = db.reserve_format_check(pid, alice['id'], 1, str(uuid4()))
    db.update_format_check(check, 'completed', {'result': 'pass'})
    assert db.storage_usage(alice['id'])['used_bytes'] == original.stat().st_size + len(b'report bytes')
    login(client, db, 'bob', admin=True)
    assert client.delete(f'/api/papers/{pid}').status_code == 404
    assert client.get('/api/storage').json()['papers'] == []
    assert original.exists() and directory.exists()
    login(client, db, 'alice')
    assert client.delete(f'/api/papers/{pid}').status_code == 200
    assert not original.exists() and not directory.exists()
    assert db.get_paper(pid) is None and db.get_review(job['id']) is None and db.format_check(check) is None
    assert db.storage_usage(alice['id'])['used_bytes'] == 0
    assert len(db.wallet(alice['id'])['ledger']) == 1
    with db.connect() as c:
        assert not c.execute('SELECT * FROM stored_files').fetchall()


@pytest.mark.parametrize('job_type', ['ai', 'format'])
def test_cannot_delete_running_paper(env, job_type):
    client, db, _ = env
    user = login(client, db, credits=100)
    pid = upload(client).json()['id']
    if job_type == 'ai':
        db.reserve_review(pid, user['id'], 'balanced', 'mock', 'system')
    else:
        db.reserve_format_check(pid, user['id'], 1, str(uuid4()))
    assert client.delete(f'/api/papers/{pid}').status_code == 409
    assert not db.get_paper(pid)['deletion_pending']
    assert Path(db.get_paper(pid)['file_path']).exists()


def test_deletion_refuses_symlinks_and_keeps_database(env, tmp_path):
    client, db, _ = env
    user = login(client, db)
    pid = upload(client).json()['id']
    path = Path(db.get_paper(pid)['file_path'])
    protected = tmp_path / 'protected.txt'
    protected.write_text('KEEP')
    path.unlink()
    path.symlink_to(protected)
    assert client.delete(f'/api/papers/{pid}').status_code == 503
    assert protected.read_text() == 'KEEP'
    assert db.get_paper(pid)['deletion_pending'] == 1
    with pytest.raises(HTTPException):
        db.reserve_review(pid, user['id'], 'balanced', 'mock', 'system')


class FakeDrive:
    files = {}
    uploads = []
    fail_delete = False
    uncertain_upload = False

    def close(self): pass
    def allocate_id(self): return uuid4().hex
    def folder(self, folder_id): return {'name': 'System folder'}
    def upload(self, path, file_id, folder_id, checksum):
        self.uploads.append(file_id)
        self.files[file_id] = path.read_bytes()
        if self.uncertain_upload:
            raise OSError('timeout after provider accepted upload')
    def download(self, file_id, destination, size, checksum):
        content = self.files[file_id]
        assert len(content) == size and hashlib.sha256(content).hexdigest() == checksum
        destination.write_bytes(content)
    def delete(self, file_id):
        if self.fail_delete:
            raise OSError('provider outage')
        self.files.pop(file_id, None)


@pytest.fixture
def drive(monkeypatch):
    FakeDrive.files, FakeDrive.uploads = {}, []
    FakeDrive.fail_delete = FakeDrive.uncertain_upload = False
    monkeypatch.setattr('app.storage.Drive', FakeDrive)
    monkeypatch.setattr('app.storage_routes.Drive', FakeDrive)
    return FakeDrive


def test_drive_pdf_download_format_review_outputs_and_delete(env, monkeypatch, drive):
    client, db, _ = env
    user = login(client, db, credits=100)
    setting(db, user, storage_backend='drive', drive_folder_id='shared-folder')
    pid = upload(client).json()['id']
    assert not Path(db.get_paper(pid)['file_path']).exists()
    assert main.storage.files(pid)[0]['backend'] == 'drive'
    assert client.get(f'/api/papers/{pid}/file').content == pdf_bytes()
    check = client.post(f'/api/papers/{pid}/format-checks', json={'profile_id': 1, 'request_id': str(uuid4())}).json()
    assert db.format_check(check['check_id'])['status'] == 'completed'
    class Provider:
        def __init__(self, **kwargs): pass
        def review(self, path, strictness):
            assert path.read_bytes() == pdf_bytes()
            return {'profile': {'title': 'Review over Drive'}, 'report_markdown': '# Good', '_review_type': {'output_format': 'markdown', 'review_instructions': '# Rubric'}}
    monkeypatch.setattr(main, 'GeminiReviewProvider', Provider)
    result = client.post(f'/api/papers/{pid}/review')
    job = db.get_review(result.json()['review_id'])
    assert job['status'] == 'completed' and job['report_markdown'] == '# Good'
    assert len(drive.files) > 1
    assert all(r['backend'] == 'drive' for r in main.storage.files(pid))
    assert db.storage_usage(user['id'])['artifact_bytes'] > 0
    assert client.delete(f'/api/papers/{pid}').status_code == 200
    assert not drive.files and not Path(job['output_dir']).exists()


def test_ambiguous_drive_upload_reuses_id_and_delete_outage_is_retryable(env, drive):
    client, db, _ = env
    user = login(client, db)
    setting(db, user, storage_backend='drive', drive_folder_id='shared-folder')
    drive.uncertain_upload = True
    response = upload(client)
    assert response.status_code == 201
    pid = response.json()['id']
    record = main.storage.files(pid)[0]
    assert record['drive_id'] and record['backend'] == 'local'
    assert Path(record['local_path']).exists()
    drive.uncertain_upload = False
    assert client.post(f'/api/papers/{pid}/storage/drive').status_code == 202
    assert len(set(drive.uploads)) == 1
    assert not Path(record['local_path']).exists()
    drive.fail_delete = True
    assert client.delete(f'/api/papers/{pid}').status_code == 503
    assert db.storage_usage(user['id'])['used_bytes'] > 0
    assert db.get_paper(pid)['deletion_pending'] == 1
    drive.fail_delete = False
    assert client.delete(f'/api/papers/{pid}').status_code == 200
    assert db.storage_usage(user['id'])['used_bytes'] == 0 and not drive.files


def test_expired_plan_locks_library_but_allows_cleanup(env):
    client, db, _ = env
    user = login(client, db, credits=100)
    setting(db, user, storage_base_mb=1)
    buy(db, user['id'], 1)
    pid = upload(client, content=pdf_bytes() + b' ' * MB).json()['id']
    with db.connect() as c:
        c.execute('UPDATE storage_subscriptions SET expires_at=1')
    assert client.get('/api/storage').json()['over_quota']
    assert client.get(f'/api/papers/{pid}/file').status_code == 423
    assert client.post(f'/api/papers/{pid}/review').status_code == 413
    assert db.user(user['id'])['credits'] == 90
    assert client.delete(f'/api/papers/{pid}').status_code == 200


def test_ai_budget_survives_delete_failure_restart_and_is_per_user(env, tmp_path):
    client, db, _ = env
    user = login(client, db, credits=100)
    setting(db, user, ai_per_day=1)
    pid = upload(client).json()['id']
    job, _ = db.reserve_review(pid, user['id'], 'balanced', 'mock', 'personal', 'retry-me')
    assert db.reserve_review(pid, user['id'], 'balanced', 'mock', 'personal', 'retry-me')[1] is False
    db.recover_reviews()
    assert db.user(user['id'])['credits'] == 100
    assert client.delete(f'/api/papers/{pid}').status_code == 200
    pid = upload(client).json()['id']
    with pytest.raises(HTTPException) as error:
        db.reserve_review(pid, user['id'], 'balanced', 'mock', 'system')
    assert error.value.status_code == 429 and int(error.value.headers['Retry-After']) > 0
    assert db.user(user['id'])['credits'] == 100
    bob = login(client, db, 'bob', credits=100)
    bob_pid = paper(db, tmp_path, bob['id'], 'bob.pdf')
    assert db.reserve_review(bob_pid, bob['id'], 'balanced', 'mock', 'system')[1]


def test_admin_reviews_skip_ai_limits_without_taking_user_slots(env, tmp_path, monkeypatch):
    client, db, security = env
    admin = login(client, db, 'admin', admin=True)
    setting(db, admin, ai_per_minute=1, ai_per_day=1, ai_concurrent=1, ai_global_concurrent=1)
    limits = client.get('/api/storage').json()['limits']
    assert all(limits[key] is None for key in ('ai_per_minute', 'ai_per_day', 'ai_concurrent'))
    db.update_user(admin['id'], gemini_key=security.encrypt('personal-key'))
    submitted = []
    monkeypatch.setattr(main, 'run_review_job', lambda job_id, *args: submitted.append(job_id))
    first, second = [paper(db, tmp_path, admin['id'], name) for name in ('a.pdf', 'b.pdf')]
    url = f'/api/papers/{first}/review'
    request = {'request_id': str(uuid4())}
    job = client.post(url, data=request).json()['review_id']
    assert client.post(url).json()['review_id'] == job
    queued = client.post(f'/api/papers/{second}/review', data={'billing_mode': 'personal'})
    assert queued.status_code == 202
    assert submitted == [job, queued.json()['review_id']]
    db.complete_review(job, first, {}, 'Done', '')
    assert client.post(url, data=request).json() == {'review_id': job, 'status': 'completed'}
    assert client.post(url).status_code == 202
    assert len(submitted) == 3
    assert all(db.get_review(j)['credit_cost'] == 0 for j in submitted)
    with db.connect() as c:
        assert not c.execute('SELECT 1 FROM usage_budgets WHERE user_id=?', (admin['id'],)).fetchone()
        assert not c.execute("SELECT 1 FROM rate_limits WHERE bucket LIKE 'review:%'").fetchone()

    user = login(client, db, credits=20)
    assert client.get('/api/storage').json()['limits']['ai_per_day'] == 1
    pid = paper(db, tmp_path, user['id'], 'user.pdf')
    assert client.post(f'/api/papers/{pid}/review').status_code == 202
    assert db.user(user['id'])['credits'] == 10
    assert client.post(f'/api/papers/{pid}/review').status_code == 429
    db.recover_reviews()
    assert db.user(user['id'])['credits'] == 20
    assert db.wallet(admin['id'])['ledger'] == []
    assert db.user(admin['id'])['credits'] == 0
    assert 'credit' not in db.get_review(queued.json()['review_id'])['error'].lower()


def test_global_ai_limit_atomic_and_rejected_work_not_charged(env, tmp_path):
    client, db, _ = env
    alice = login(client, db, credits=100)
    bob = login(client, db, 'bob', credits=100)
    setting(db, alice, ai_global_concurrent=1)
    pids = [paper(db, tmp_path, u['id'], u['name'] + '.pdf') for u in (alice, bob)]
    def reserve(pair):
        u, pid = pair
        try:
            return db.reserve_review(pid, u['id'], 'balanced', 'mock', 'system')
        except HTTPException as error:
            return error.status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(reserve, zip((alice, bob), pids)))
    assert results.count(429) == 1
    assert sum(db.user(u['id'])['credits'] for u in (alice, bob)) == 190


def test_admin_settings_and_request_limit(env):
    client, db, _ = env
    login(client, db)
    assert client.get('/api/admin/storage/settings').status_code == 403
    admin = login(client, db, 'admin', admin=True)
    policy = client.get('/api/admin/storage/settings').json()['settings']
    policy.update(storage_base_mb=75, upload_max_mb=100, storage_price_credits=21, requests_per_minute=30)
    assert client.put('/api/admin/storage/settings', json=policy).status_code == 200
    assert client.get('/api/config').json()['upload_max_mb'] == 100
    assert client.get('/api/storage').json()['quota_bytes'] == 75 * MB
    assert client.put('/api/admin/storage/settings', json={**policy, 'storage_base_mb': -1}).status_code == 422
    for _ in range(40):
        response = client.get('/api/storage')
        if response.status_code == 429:
            break
    assert response.status_code == 429 and response.headers['Retry-After'] == '60'
    assert client.get('/api/health').status_code == 200


def test_drive_download_detects_corruption_and_uses_authenticated_media(tmp_path):
    class Response:
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
        def iter_content(self, *args): return [b'bad']
    calls = []
    class Session:
        def get(self, url, **kwargs):
            calls.append((url, kwargs))
            return Response()
    drive = object.__new__(Drive)
    drive.session = Session()
    with pytest.raises(RuntimeError):
        drive.download('remote-id', tmp_path / 'pdf', 3, hashlib.sha256(b'pdf').hexdigest())
    assert calls[0][1]['params'] == {'alt': 'media', 'supportsAllDrives': 'true'}


def test_restart_cleans_only_reserved_staging_files(env, tmp_path):
    client, db, _ = env
    user = login(client, db)
    kept = upload(client).json()['id']
    staging = tmp_path / 'unfinished.pdf'
    db.reserve_upload(user['id'], 100, staging)
    staging.write_bytes(b'partial')
    unrelated = tmp_path / 'do-not-delete.txt'
    unrelated.write_text('keep')
    main.storage.reconcile()
    assert not staging.exists() and unrelated.exists()
    assert Path(db.get_paper(kept)['file_path']).exists()
    assert db.storage_usage(user['id'])['reserved_bytes'] == 0


def test_partial_local_deletion_is_retryable_without_releasing_quota(env, monkeypatch):
    client, db, _ = env
    user = login(client, db, credits=100)
    pid = upload(client).json()['id']
    _, directory = add_output(db, user, pid)
    original = Path(db.get_paper(pid)['file_path'])
    old_usage = db.storage_usage(user['id'])['used_bytes']
    unlink = Path.unlink
    def denied(self, *args, **kwargs):
        if self.name == 'final_review_bilingual.md':
            raise PermissionError('locked report')
        return unlink(self, *args, **kwargs)
    monkeypatch.setattr(Path, 'unlink', denied)
    assert client.delete(f'/api/papers/{pid}').status_code == 503
    assert not original.exists() and directory.exists()
    assert db.storage_usage(user['id'])['used_bytes'] == old_usage
    monkeypatch.setattr(Path, 'unlink', unlink)
    assert client.delete(f'/api/papers/{pid}').status_code == 200
    assert db.storage_usage(user['id'])['used_bytes'] == 0


def test_storage_browser_workflow(env, monkeypatch, tmp_path):
    import os
    if os.getenv('PAPERSCOPE_BROWSER_TEST') != '1':
        pytest.skip('Optional Chromium verification')
    from urllib.parse import urlsplit
    from playwright.sync_api import sync_playwright, expect
    client, db, _ = env
    monkeypatch.setenv('APP_BASE_URL', 'http://localhost:8000')
    user = login(client, db, 'admin', admin=True, credits=100)
    setting(db, user, storage_base_mb=1)
    content = pdf_bytes() + b' ' * (600 * 1024)
    first = upload(client, 'old.pdf', content).json()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1440, 'height': 1000}, reduced_motion='reduce')
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.on('dialog', lambda dialog: dialog.accept())
        def proxy(route):
            url = urlsplit(route.request.url)
            if url.hostname != 'localhost':
                route.abort(); return
            response = client.request(route.request.method, url.path + ('?' + url.query if url.query else ''),
                content=route.request.post_data_buffer,
                headers={k: v for k, v in route.request.headers.items() if k not in {'host', 'content-length', 'cookie'}})
            route.fulfill(status=response.status_code, body=response.content,
                headers={k: v for k, v in response.headers.items() if k not in {'content-length', 'content-encoding', 'set-cookie'}})
        page.route('**/*', proxy)
        page.goto('http://localhost:8000/')
        expect(page.locator('#metric-total')).to_have_text('1')
        page.locator('#open-upload').click()
        page.locator('#pdf-file').set_input_files({'name': 'new.pdf', 'mimeType': 'application/pdf', 'buffer': content})
        page.locator('#upload-submit').click()
        expect(page.locator('#storage-quota-dialog')).to_be_visible()
        page.locator('#quota-cleanup').click()
        expect(page.locator('.storage-paper')).to_have_count(1)
        expect(page.locator('#storage-view')).to_contain_text('Admin được review không giới hạn lượt')
        page.locator('[data-select-paper]').check()
        page.locator('#storage-delete-selected').click()
        expect(page.locator('.storage-paper')).to_have_count(0)
        assert db.get_paper(first['id']) is None
        page.locator('#storage-buy-form button').click()
        expect(page.locator('.storage-plan')).to_have_count(1)
        expect(page.locator('#account-credit')).to_have_text('90 credit')
        page.reload()
        expect(page.locator('#storage-view')).to_have_class('view active')
        expect(page.locator('.storage-plan')).to_have_count(1)
        page.locator('#storage-buy-form input[name="units"]').fill('2')
        page.locator('#storage-buy-form button').click()
        expect(page.locator('#storage-total-paid')).to_have_text('300 MB mua thêm')
        expect(page.locator('.storage-plan')).to_have_count(1)
        expect(page.locator('#account-credit')).to_have_text('70 credit')
        pid = upload(client, 'retained.pdf', pdf_bytes() + b' ' * 1048576).json()['id']
        with db.connect() as c:
            c.execute('UPDATE storage_subscriptions SET expires_at=? WHERE user_id=?', (int(time.time()) - 1, user['id']))
        page.reload()
        expect(page.locator('#storage-view .storage-error')).to_contain_text('Thư viện đang bị khóa xem')
        expect(page.locator('[data-storage-open]')).to_be_disabled()
        expect(page.locator('.storage-plan')).to_contain_text('30 credit / 30 ngày')
        for width in (320, 390, 768, 1440):
            page.set_viewport_size({'width': width, 'height': 1000})
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), width
            if width == 390 and os.getenv('PAPERSCOPE_SCREENSHOT_DIR'):
                page.screenshot(path=str(Path(os.environ['PAPERSCOPE_SCREENSHOT_DIR']) / 'storage-mobile.png'), full_page=True)
        page.locator('#storage-renew').click()
        expect(page.locator('#account-credit')).to_have_text('40 credit')
        expect(page.locator('[data-storage-open]')).to_be_enabled()
        assert client.get(f'/api/papers/{pid}/file').status_code == 200
        page.locator('[data-view="admin-storage"]').click()
        expect(page.locator('#storage-settings-form')).to_be_visible()
        expect(page.locator('#storage-email-form')).to_have_count(0)
        page.locator('#storage-settings-form input[name="storage_price_credits"]').fill('25')
        page.locator('#storage-settings-form button').first.click()
        expect(page.locator('.toast-region')).to_contain_text('Đã lưu hạn mức')
        assert db.storage_policy()['storage_price_credits'] == 25
        page.locator('[data-view="admin-email"]').click()
        expect(page.locator('#storage-email-form')).to_be_visible()
        for width in (320, 390, 768):
            page.set_viewport_size({'width': width, 'height': 1000})
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), width
        assert errors == []
        browser.close()


@pytest.mark.parametrize('extra,expected', [
    ({'driveId': 'team', 'capabilities': {'canAddChildren': True, 'canDeleteChildren': True}}, True),
    ({'driveId': 'team', 'capabilities': {'canAddChildren': True, 'canDeleteChildren': False}}, False),
    ({'ownedByMe': True, 'capabilities': {'canAddChildren': True}}, True),
    ({'ownedByMe': False, 'capabilities': {'canAddChildren': True}}, False),
])
def test_drive_folder_shared_drive_and_my_drive_capabilities(extra, expected):
    class Response:
        def raise_for_status(self): pass
        def json(self): return {'id': 'folder', 'name': 'System', 'mimeType': 'application/vnd.google-apps.folder', **extra}
    class Session:
        def get(self, url, **kwargs): return Response()
    drive = object.__new__(Drive)
    drive.session = Session()
    if expected:
        assert drive.folder('folder')['id'] == 'folder'
    else:
        with pytest.raises(RuntimeError):
            drive.folder('folder')


def test_refund_and_failure_commit_together_before_delete(env, monkeypatch):
    import threading
    client, db, _ = env
    user = login(client, db, credits=100)
    pid = upload(client).json()['id']
    job, _ = db.reserve_review(pid, user['id'], 'balanced', 'mock', 'system')
    entered, proceed = threading.Event(), threading.Event()
    refund = db._refund_review
    def pause_refund(c, review_id):
        entered.set()
        assert proceed.wait(5)
        refund(c, review_id)
    monkeypatch.setattr(db, '_refund_review', pause_refund)
    with ThreadPoolExecutor(max_workers=2) as pool:
        failing = pool.submit(db.fail_review, job['id'], pid, 'Provider failure')
        assert entered.wait(5)
        # WAL readers must still see an active job until both failed state and refund commit.
        assert db.get_review(job['id'])['status'] == 'queued'
        deleting = pool.submit(main.storage.delete_paper, pid, user['id'])
        proceed.set()
        failing.result()
        assert deleting.result()['deleted']
    assert db.user(user['id'])['credits'] == 100
    assert len([r for r in db.wallet(user['id'])['ledger'] if r['kind'] == 'refund']) == 1
