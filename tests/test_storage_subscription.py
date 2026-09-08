import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app import main
from app.storage_maintenance import StorageMaintenance
from app.storage_subscription import PERIOD, GRACE
from test_accounts import env, login
from test_formats import pdf_bytes
from test_storage import buy, upload, setting, add_output, drive


@pytest.fixture
def clock(monkeypatch):
    class Clock:
        now = int(time.time())
        def time(self): return self.now
    clock = Clock()
    for module in ('app.storage_subscription', 'app.storage_db', 'app.storage_maintenance', 'app.storage'):
        monkeypatch.setattr(module + '.time', clock)
    return clock


@pytest.fixture
def notices(env, monkeypatch):
    _, _, _ = env
    sent = []
    monkeypatch.setattr(main.storage_mail, 'send', lambda *args: sent.append(args))
    return sent


def setup_expiring(client, db, clock, units=1):
    user = login(client, db, credits=500)
    setting(db, user, storage_base_mb=1)
    purchased = buy(db, user['id'], units)
    papers = []
    for index in range(3):
        clock.now += 1
        result = upload(client, f'{index}.pdf', pdf_bytes() + b' ' * (400 * 1024))
        assert result.status_code == 201
        papers.append(result.json()['id'])
    clock.now = purchased['expires_at']
    return user, papers, purchased['expires_at']


def test_common_renewal_charges_total_and_preserves_paid_time(env, clock):
    client, db, _ = env
    user = login(client, db, credits=100)
    first = buy(db, user['id'], 1)
    clock.now += 20 * 86400
    second = buy(db, user['id'], 2)
    assert second['cost'] == 20 and first['expires_at'] == second['expires_at']
    assert db.subscription(user['id'])['units'] == 3
    quote = db.storage_quote(user['id'], 'renew')
    assert quote['cost'] == 30 and quote['total_units'] == 3
    renewed = db.buy_storage(user['id'], quote['id'], str(uuid4()))
    assert renewed['expires_at'] == first['expires_at'] + PERIOD
    assert db.user(user['id'])['credits'] == 40
    assert len(db.storage_dashboard(user['id'])['purchases']) == 3
    prepaid = db.storage_quote(user['id'], 'renew')
    with pytest.raises(HTTPException) as error:
        db.buy_storage(user['id'], prepaid['id'], str(uuid4()))
    assert error.value.status_code == 409
    assert db.user(user['id'])['credits'] == 40
    assert db.subscription(user['id'])['expires_at'] == renewed['expires_at']


def test_expired_addition_renews_entire_old_and_new_balance(env, clock):
    client, db, _ = env
    user = login(client, db, credits=100)
    first = buy(db, user['id'], 2)
    clock.now = first['expires_at'] + 5 * 86400
    quote = db.storage_quote(user['id'], 'add', 1)
    assert quote['renews_expired_balance'] and quote['cost'] == 30
    purchased = db.buy_storage(user['id'], quote['id'], str(uuid4()))
    assert purchased['expires_at'] == clock.now + PERIOD
    assert db.subscription(user['id'])['units'] == 3 and db.user(user['id'])['credits'] == 50


def test_stale_quotes_and_concurrent_renewals_do_not_double_charge(env, clock):
    client, db, _ = env
    user = login(client, db, credits=100)
    buy(db, user['id'], 1)
    first = db.storage_quote(user['id'], 'renew')
    second = db.storage_quote(user['id'], 'renew')
    def attempt(quote):
        try: return db.buy_storage(user['id'], quote['id'], str(uuid4()))
        except HTTPException as error: return error.status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, [first, second]))
    assert results.count(409) == 1 and db.user(user['id'])['credits'] == 80
    stale = db.storage_quote(user['id'], 'add', 1)
    clock.now += 601
    assert attempt(stale) == 409 and db.user(user['id'])['credits'] == 80


def test_price_change_quotes_and_tenant_isolation(env):
    client, db, _ = env
    alice = login(client, db, credits=100)
    quote = db.storage_quote(alice['id'], 'add', 1)
    bob = login(client, db, 'bob', credits=100)
    assert client.post('/api/storage/purchases', json={'quote_id': quote['id'], 'request_id': str(uuid4())}).status_code == 409
    login(client, db, 'alice')
    setting(db, alice, storage_price_credits=20)
    assert client.post('/api/storage/purchases', json={'quote_id': quote['id'], 'request_id': str(uuid4())}).status_code == 409
    assert db.user(alice['id'])['credits'] == 100 and db.user(bob['id'])['credits'] == 100


def test_add_quote_crossing_expiry_during_checkout_cannot_reactivate_old_capacity(env, clock, monkeypatch):
    client, db, _ = env
    user = login(client, db, credits=100)
    first = buy(db, user['id'], 2)
    clock.now = first['expires_at'] - 1
    quote = db.storage_quote(user['id'], 'add', 1)
    snapshot = db.subscription
    def crossing(*args, **kwargs):
        result = snapshot(*args, **kwargs)
        clock.now = first['expires_at']
        return result
    monkeypatch.setattr(db, 'subscription', crossing)
    with pytest.raises(HTTPException) as error:
        db.buy_storage(user['id'], quote['id'], str(uuid4()))
    assert error.value.status_code == 409
    assert db.user(user['id'])['credits'] == 80
    assert db.subscription(user['id'])['units'] == 2


def test_expired_library_blocks_all_content_routes_until_renewal(env, clock):
    client, db, _ = env
    user = login(client, db, credits=100)
    setting(db, user, storage_base_mb=1)
    purchase = buy(db, user['id'], 1)
    pid = upload(client, content=pdf_bytes() + b' ' * 1048576).json()['id']
    job, _ = add_output(db, user, pid, b'PRIVATE REPORT')
    check, _ = db.reserve_format_check(pid, user['id'], 1, str(uuid4()))
    db.update_format_check(check, 'completed', {'private': 'PRIVATE RESULT'})
    clock.now = purchase['expires_at']
    for path in ('/api/papers', '/api/dashboard', f'/api/papers/{pid}', f'/api/papers/{pid}/file',
                 f'/api/reviews/{job["id"]}', f'/api/papers/{pid}/format-checks', f'/api/format-checks/{check}',
                 f'/api/format-checks/{check}/report?kind=json'):
        response = client.get(path)
        assert response.status_code == 423, (path, response.text)
        assert response.json()['detail']['code'] == 'storage_expired'
    overview = client.get('/api/storage')
    assert overview.status_code == 200 and overview.json()['library_locked']
    assert 'PRIVATE REPORT' not in overview.text and 'PRIVATE RESULT' not in overview.text
    quote = client.post('/api/storage/quotes', json={'action': 'renew'}).json()
    assert client.post('/api/storage/purchases', json={'quote_id': quote['id'], 'request_id': str(uuid4())}).status_code == 200
    assert client.get(f'/api/reviews/{job["id"]}').json()['report_markdown'] == 'PRIVATE REPORT'
    assert client.get(f'/api/papers/{pid}/file').status_code == 200


def test_within_free_quota_stays_accessible_after_expiry(env, clock, notices):
    client, db, _ = env
    user = login(client, db, credits=100)
    first = buy(db, user['id'], 1)
    pid = upload(client).json()['id']
    clock.now = first['expires_at'] + GRACE + 1
    main.storage_maintenance.run_once()
    assert client.get(f'/api/papers/{pid}/file').status_code == 200
    assert not client.get('/api/storage').json()['library_locked']


def test_email_content_amount_and_no_duplicate_cycles(env, clock, notices):
    client, db, _ = env
    user = login(client, db, credits=100)
    first = buy(db, user['id'], 3)
    with db.connect() as c:
        c.execute('UPDATE users SET credits=5 WHERE id=?', (user['id'],))
    clock.now = first['expires_at'] - 3 * 86400
    main.storage_maintenance.run_once()
    main.storage_maintenance.run_once()
    assert len(notices) == 1
    recipient, subject, body, _ = notices[0]
    assert recipient == user['email'] and 'nhắc gia hạn' in subject
    assert '300 MB' in body and '30 credit' in body and '25 credit' in body and '?view=storage' in body
    assert db.subscription(user['id'])['warning_sent_at'] == clock.now
    clock.now = first['expires_at']
    main.storage_maintenance.run_once()
    assert len(notices) == 2 and 'đã hết hạn' in notices[1][1]


def test_automatic_cleanup_waits_seven_days_and_deletes_only_oldest_excess(env, clock, notices):
    client, db, _ = env
    user, pids, expiry = setup_expiring(client, db, clock)
    paths = [Path(db.get_paper(pid)['file_path']) for pid in pids]
    main.storage_maintenance.run_once()
    assert len(notices) == 1
    clock.now = expiry + GRACE - 1
    main.storage_maintenance.run_once()
    assert all(path.exists() for path in paths)
    clock.now += 1
    main.storage_maintenance.run_once()
    assert not paths[0].exists() and all(path.exists() for path in paths[1:])
    assert db.get_paper(pids[0]) is None and not db.storage_dashboard(user['id'])['library_locked']
    assert client.get(f'/api/papers/{pids[1]}/file').status_code == 200
    main.storage_maintenance.run_once()
    assert any('đã dọn dữ liệu' in notice[1] for notice in notices)
    with db.connect() as c:
        assert c.execute('SELECT COUNT(*) FROM storage_cleanup_log').fetchone()[0] == 1


def test_smtp_outage_delays_deletion_and_gives_late_notice_full_grace(env, clock, monkeypatch, notices):
    client, db, _ = env
    user, pids, expiry = setup_expiring(client, db, clock)
    def offline(*args): raise OSError('SMTP is down')
    sender = main.storage_mail.send
    monkeypatch.setattr(main.storage_mail, 'send', offline)
    clock.now = expiry + 20 * 86400
    main.storage_maintenance.run_once()
    assert all(db.get_paper(pid) for pid in pids)
    assert not db.subscription(user['id'])['warning_sent_at']
    monkeypatch.setattr(main.storage_mail, 'send', sender)
    clock.now += 61
    main.storage_maintenance.run_once()
    notice_time = clock.now
    assert db.subscription(user['id'])['delete_after'] == notice_time + GRACE
    clock.now += GRACE - 1
    main.storage_maintenance.run_once()
    assert all(db.get_paper(pid) for pid in pids)
    clock.now += 1
    main.storage_maintenance.run_once()
    assert db.get_paper(pids[0]) is None


def test_renewal_cancels_pending_expiry_and_no_auto_delete(env, clock, notices):
    client, db, _ = env
    user, pids, expiry = setup_expiring(client, db, clock)
    main.storage_maintenance.run_once()
    clock.now += 6 * 86400
    quote = db.storage_quote(user['id'], 'renew')
    db.buy_storage(user['id'], quote['id'], str(uuid4()))
    clock.now = expiry + GRACE + 1
    main.storage_maintenance.run_once()
    assert all(db.get_paper(pid) for pid in pids)
    assert db.subscription(user['id'])['warning_sent_at'] is None


def test_busy_oldest_paper_never_causes_newer_papers_to_be_deleted(env, clock, notices):
    client, db, _ = env
    user, pids, expiry = setup_expiring(client, db, clock)
    # Simulate a job accepted before expiry; the scheduler must wait for it.
    job = db.create_review(pids[0], 'balanced', 'test')
    main.storage_maintenance.run_once()
    clock.now = expiry + GRACE
    main.storage_maintenance.run_once()
    assert all(db.get_paper(pid) for pid in pids)
    db.fail_review(job, pids[0], 'interrupted')
    main.storage_maintenance.run_once()
    assert db.get_paper(pids[0]) is None and db.get_paper(pids[1])


def test_manual_cleanup_unlocks_and_stops_automatic_deletion(env, clock, notices):
    client, db, _ = env
    user, pids, expiry = setup_expiring(client, db, clock)
    main.storage_maintenance.run_once()
    assert client.delete(f'/api/papers/{pids[2]}').status_code == 200
    assert not db.storage_dashboard(user['id'])['library_locked']
    clock.now = expiry + GRACE
    main.storage_maintenance.run_once()
    assert db.get_paper(pids[0]) and db.get_paper(pids[1])


def test_cleanup_and_renewal_race_rejects_charge_during_physical_delete(env, clock, notices, monkeypatch):
    client, db, _ = env
    user, pids, expiry = setup_expiring(client, db, clock)
    main.storage_maintenance.run_once()
    clock.now = expiry + GRACE
    quote = db.storage_quote(user['id'], 'renew')
    path = Path(db.get_paper(pids[0])['file_path'])
    entered, proceed = threading.Event(), threading.Event()
    unlink = Path.unlink
    def paused(self, *args, **kwargs):
        if self == path:
            entered.set()
            assert proceed.wait(5)
        return unlink(self, *args, **kwargs)
    monkeypatch.setattr(Path, 'unlink', paused)
    credit = db.user(user['id'])['credits']
    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(main.storage_maintenance.cleanup_user, user['id'])
        assert entered.wait(5)
        try:
            with pytest.raises(HTTPException) as manual:
                main.storage.delete_paper(pids[2], user['id'])
            assert manual.value.status_code == 409
            with pytest.raises(HTTPException) as error:
                db.buy_storage(user['id'], quote['id'], str(uuid4()))
            assert error.value.status_code == 409 and db.user(user['id'])['credits'] == credit
        finally:
            proceed.set()
        task.result()


def test_manual_delete_claim_prevents_automatic_over_deletion(env, clock, notices, monkeypatch):
    client, db, _ = env
    user, pids, expiry = setup_expiring(client, db, clock)
    main.storage_maintenance.run_once()
    clock.now = expiry + GRACE
    path = Path(db.get_paper(pids[2])['file_path'])
    entered, proceed = threading.Event(), threading.Event()
    unlink = Path.unlink
    def paused(self, *args, **kwargs):
        if self == path:
            entered.set()
            assert proceed.wait(5)
        return unlink(self, *args, **kwargs)
    monkeypatch.setattr(Path, 'unlink', paused)
    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(main.storage.delete_paper, pids[2], user['id'])
        assert entered.wait(5)
        try:
            main.storage_maintenance.cleanup_user(user['id'])
            assert all(db.get_paper(pid) for pid in pids)
        finally:
            proceed.set()
        task.result()
    main.storage_maintenance.cleanup_user(user['id'])
    assert db.get_paper(pids[0]) and db.get_paper(pids[1])


def test_restart_recovers_outbox_without_resetting_notice_grace(env, clock, notices):
    client, db, security = env
    user, pids, expiry = setup_expiring(client, db, clock)
    main.storage_maintenance.run_once()
    with db.connect() as c:
        c.execute('UPDATE storage_subscriptions SET cleanup_busy=1')
        c.execute("INSERT INTO storage_email_outbox(user_id,cycle,kind,status) VALUES(?,?,'last_call','sending')", (user['id'], expiry))
    restarted = StorageMaintenance(db, main.storage, main.storage_mail)
    restarted.start()
    assert db.subscription(user['id'])['warning_sent_at'] == expiry
    assert not db.subscription(user['id'])['cleanup_busy']
    assert len(notices) == 1
    # The user frees space before the recovered last-call message is sent.
    main.storage.delete_paper(pids[2], user['id'])
    restarted.run_once()
    assert len(notices) == 1
    with db.connect() as c:
        assert c.execute("SELECT status FROM storage_email_outbox WHERE kind='last_call'").fetchone()[0] == 'suppressed'
    restarted.stop()


def test_drive_cleanup_failure_is_retried_and_renewal_cannot_revive_partial_deletion(env, clock, notices, drive):
    client, db, _ = env
    # Set the storage mode before fixture uploads.
    with db.connect() as c:
        c.execute("INSERT OR REPLACE INTO settings VALUES('storage_backend','\"drive\"')")
        c.execute("INSERT OR REPLACE INTO settings VALUES('drive_folder_id','\"folder\"')")
    user, pids, expiry = setup_expiring(client, db, clock)
    assert len(drive.files) == 3
    main.storage_maintenance.run_once()
    clock.now = expiry + GRACE
    drive.fail_delete = True
    main.storage_maintenance.run_once()
    assert db.get_paper(pids[0])['deletion_pending']
    quote = db.storage_quote(user['id'], 'renew')
    with pytest.raises(HTTPException):
        db.buy_storage(user['id'], quote['id'], str(uuid4()))
    drive.fail_delete = False
    main.storage_maintenance.run_once()
    assert len(drive.files) == 2 and db.get_paper(pids[0]) is None


def test_legacy_migration_merges_active_units_without_shortening_or_charging(env, clock):
    client, db, _ = env
    user = login(client, db, credits=100)
    with db.connect() as c:
        c.execute("DELETE FROM app_migrations WHERE name='storage_shared_plan_v1'")
        for units, expiry in [(1, clock.now + 86400), (2, clock.now + 10 * 86400), (5, clock.now - 86400)]:
            c.execute('INSERT INTO storage_purchases(user_id,request_id,units,unit_bytes,unit_price,cost,starts_at,expires_at) VALUES(?,?,?,?,?,?,?,?)',
                      (user['id'], str(uuid4()), units, 100 * 1048576, 10, units * 10, clock.now - PERIOD, expiry))
    db.initialize_subscriptions(); db.initialize_subscriptions()
    sub = db.subscription(user['id'])
    assert sub['units'] == 3 and sub['expires_at'] == clock.now + 10 * 86400
    assert sub['warning_sent_at'] is None and db.user(user['id'])['credits'] == 100
    assert len(db.storage_dashboard(user['id'])['purchases']) == 3


def test_smtp_admin_config_encrypts_password_and_test_recipient_is_fixed(env, notices):
    client, db, security = env
    login(client, db)
    assert client.put('/api/admin/storage/email', json={}).status_code == 403
    admin = login(client, db, 'admin', admin=True)
    body = {'smtp_enabled': True, 'smtp_host': 'smtp.example.com', 'smtp_port': 587, 'smtp_username': 'system',
            'smtp_from': 'research@example.com', 'smtp_security': 'starttls', 'smtp_password': 'private-mail-password'}
    assert client.put('/api/admin/storage/email', json=body).status_code == 200
    assert security.decrypt(db.settings_values()['smtp_password']) == body['smtp_password']
    response = client.get('/api/admin/storage/settings')
    assert 'private-mail-password' not in response.text and response.json()['mail']['smtp_password_configured']
    assert client.post('/api/admin/storage/email/test').json()['recipient'] == admin['email']
    assert notices[-1][0] == admin['email']
    assert client.put('/api/admin/storage/email', json={**body, 'smtp_from': 'x@example.com\r\nBcc: someone@example.com'}).status_code == 422


def test_smtp_transport_uses_tls_and_stable_message_id(env, monkeypatch):
    client, db, _ = env
    user = login(client, db, admin=True)
    setting(db, user, smtp_enabled=True, smtp_host='mail.example.com', smtp_port=587,
            smtp_username='', smtp_from='system@example.com', smtp_security='starttls')
    calls, messages = [], []
    class SMTP:
        def __init__(self, *args, **kwargs): calls.append('connect')
        def ehlo(self): calls.append('ehlo')
        def starttls(self, context): calls.append('tls'); assert context.check_hostname
        def send_message(self, message): messages.append(message); return {}
        def close(self): calls.append('close')
    monkeypatch.setattr('app.storage_mail.smtplib.SMTP', SMTP)
    main.storage_mail.send(user['email'], 'Thông báo', 'Gia hạn 30 credit', 'same-message')
    main.storage_mail.send(user['email'], 'Thông báo', 'Gia hạn 30 credit', 'same-message')
    assert calls[:4] == ['connect', 'ehlo', 'tls', 'ehlo']
    assert messages[0]['Message-ID'] == messages[1]['Message-ID']
    assert messages[0]['To'] == user['email'] and '30 credit' in messages[0].get_content()
