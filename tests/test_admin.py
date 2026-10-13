import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from uuid import uuid4

import pytest

from app import main
from test_accounts import env, login, paper
from test_storage import upload, buy, add_output


def paid(db, uid, amount=10000, credits=100, day='2026-01-15 12:00:00'):
    order, _ = db.new_order(uid, str(uuid4()), amount, credits)
    db.settle_order(order['id'], amount, 'verified-link')
    with db.connect() as c:
        c.execute('UPDATE orders SET created_at=?,paid_at=? WHERE id=?', (day, day, order['id']))
        c.execute('UPDATE credit_ledger SET created_at=? WHERE reference=?', (day, f'order:{order["id"]}'))
    return order


def test_admin_reports_authorization_validation_and_no_secret_fields(env):
    client, db, _ = env
    paths = ['/api/admin/dashboard', '/api/admin/users', '/api/admin/users/1', '/api/admin/settings',
             *[f'/api/admin/reports/{kind}' for kind in ('orders','credits','activity','audit','papers')]]
    for path in paths:
        assert client.get(path).status_code == 401
    user = login(client, db)
    for path in paths:
        assert client.get(path).status_code == 403
    login(client, db, 'admin', admin=True)
    db.update_user(user['id'], gemini_key='private-secret', bio='<script>private profile</script>')
    for path in paths:
        result = client.get(path)
        assert result.status_code == 200, (path, result.text)
        assert 'private-secret' not in result.text and 'token_hash' not in result.text and 'google_sub' not in result.text
    for query in ('start=2026-02-01&end=2026-01-01', 'start=2026-01-01', 'start=2020-01-01&end=2026-01-01', 'start=bad&end=bad'):
        assert client.get('/api/admin/dashboard?' + query).status_code == 422
    assert client.get('/api/admin/users?page=0').status_code == 422
    assert client.get('/api/admin/users?limit=1000').status_code == 422
    assert client.get('/api/admin/users/999999').status_code == 404
    assert client.get('/api/admin/reports/arbitrary').status_code == 422


def test_revenue_uses_paid_dates_credit_uses_ledger_and_current_balance(env):
    client, db, _ = env
    user = login(client, db, admin=True)
    first = paid(db, user['id'])
    paid(db, user['id'], 20000, 200, '2026-01-31T23:59:59Z')
    paid(db, user['id'], 30000, 300, '2026-02-01 00:00:00')
    db.new_order(user['id'], str(uuid4()), 90000, 900)  # unpaid must not count
    with db.connect() as c:
        for delta, kind, stamp in [(-10,'review','2026-01-15 14:00:00'),(10,'refund','2026-01-16 14:00:00'),(-20,'storage','2026-01-20 14:00:00')]:
            c.execute('INSERT INTO credit_ledger(user_id,delta,kind,reference,created_at) VALUES(?,?,?,?,?)', (user['id'], delta, kind, str(uuid4()), stamp))
            c.execute('UPDATE users SET credits=credits+? WHERE id=?', (delta, user['id']))
    data = client.get('/api/admin/dashboard?start=2026-01-01&end=2026-01-31').json()
    assert data['financial'] == {'paid_orders':2,'revenue_vnd':30000,'paid_credits':300,'topup_credits':300,
        'refunded_credits':10,'review_credits':10,'format_credits':0,'storage_credits':20,'spent_credits':30,'net_spent_credits':20}
    assert data['current']['outstanding_credits'] == 580
    assert len(data['daily']) == 31
    assert sum(d['revenue_vnd'] for d in data['daily']) == 30000
    assert data['daily'][0]['revenue_vnd'] == 0 and data['daily'][-1]['revenue_vnd'] == 20000
    profile = client.get(f'/api/admin/users/{user["id"]}').json()
    assert profile['financial']['revenue_vnd'] == 60000
    # Replaying payment cannot inflate either the reports or the activity log.
    assert not db.settle_order(first['id'], first['amount'], 'verified-link')
    assert client.get('/api/admin/dashboard?start=2026-01-01&end=2026-01-31').json()['financial'] == data['financial']


def test_user_search_pagination_and_resources_survive_paper_deletion(env):
    client, db, _ = env
    alice = login(client, db, credits=100)
    pid = upload(client).json()['id']
    job, output = add_output(db, alice, pid, b'private-output')
    paid(db, alice['id'])
    buy(db, alice['id'], 1)
    for n in range(205):
        db.google_user(f'user-{n}', f'u{n}@example.com', f'User {n}')
    admin = login(client, db, 'admin', admin=True)
    first = client.get('/api/admin/users?limit=100').json()
    third = client.get('/api/admin/users?limit=100&page=3').json()
    assert first['total'] == 207 and len(third['items']) == 7
    assert not {u['id'] for u in first['items']} & {u['id'] for u in third['items']}
    result = client.get('/api/admin/users?q=alice').json()
    assert [u['id'] for u in result['items']] == [alice['id']]
    detail = client.get(f'/api/admin/users/{alice["id"]}').json()
    assert detail['storage']['artifact_bytes'] == len(b'private-output')
    assert detail['storage']['pdf_bytes'] > 0 and detail['subscription']['units'] == 1
    papers = client.get(f'/api/admin/reports/papers?user_id={alice["id"]}').json()
    assert papers['total'] == 1 and 'file_path' not in papers['items'][0]
    main.storage.delete_paper(pid, alice['id'])
    logs = client.get(f'/api/admin/reports/activity?user_id={alice["id"]}&limit=100').json()
    assert {'paper_uploaded','paper_deleted','review_created','review_status','credit'} <= {r['action'] for r in logs['items']}
    assert all(r['user_id'] == alice['id'] for r in logs['items'])
    assert not output.exists() and db.get_paper(pid) is None
    assert db.admin_user_detail(alice['id'])['financial']['storage_credits'] == 10
    assert 'private-output' not in json.dumps(logs)
    before = logs['total']; db.initialize()
    assert db.admin_records('activity', alice['id'])['total'] == before


def test_access_changes_revoke_sessions_record_actor_and_require_fresh_login(env):
    client, db, _ = env
    alice = login(client, db)
    token, _ = db.new_session(alice['id'])
    admin = login(client, db, 'admin', admin=True)
    path = f'/api/admin/users/{alice["id"]}'
    assert client.patch(path, json={'role':'user','disabled':True}).status_code == 200
    assert client.patch(path, json={'role':'user','disabled':True}).status_code == 200
    assert db.session(token) is None
    with pytest.raises(ValueError):
        db.new_session(alice['id'])  # A login racing with deactivation cannot leave a revivable token.
    assert client.get('/api/admin/users?status=inactive').json()['total'] == 1
    assert client.patch(path, json={'role':'user','disabled':False}).status_code == 200
    assert db.session(token) is None
    fresh, _ = db.new_session(alice['id']); assert db.session(fresh)
    events = db.admin_records('activity', alice['id'])['items']
    changes = [r for r in events if r['action'] == 'access_changed']
    assert len(changes) == 2 and all(r['actor_id'] == admin['id'] for r in changes)
    assert client.patch(f'/api/admin/users/{admin["id"]}', json={'role':'admin','disabled':True}).status_code == 422
    assert client.patch(path, json={'role':'user','disabled':False,'credits':999}).status_code == 422


def test_two_admins_cannot_disable_each_other_concurrently(env):
    client, db, _ = env
    a = login(client, db, 'a', admin=True)
    b = db.google_user('b', 'b@example.com', 'B', True)
    def disable(pair):
        try: db.admin_user(pair[0], pair[1], 'admin', True); return True
        except ValueError: return False
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(disable, [(a['id'],b['id']), (b['id'],a['id'])])) == 1
    assert sum(not db.user(uid)['disabled'] for uid in (a['id'], b['id'])) == 1


def test_settings_sections_do_not_overwrite_other_sections_or_leak_secrets(env):
    client, db, security = env
    admin = login(client, db, 'admin', admin=True)
    s = security.settings()
    assert client.patch('/api/admin/settings/ai', json={'gemini_model':'example-model','gemini_api_key':'secret-admin-ai','system_reviews_enabled':True}).status_code == 200
    assert client.patch('/api/admin/settings/billing', json={'credit_price_vnd':200,'minimum_topup_vnd':10000,'payos_client_id':s['payos_client_id']}).status_code == 200
    assert security.settings()['gemini_model'] == 'example-model'
    assert security.decrypt(db.settings_values()['gemini_api_key']) == 'secret-admin-ai'
    assert 'secret-admin-ai' not in client.get('/api/admin/settings').text
    assert client.patch('/api/admin/settings/ai', json={'gemini_model':'other','system_reviews_enabled':True,'credit_price_vnd':1}).status_code == 422
    policy = db.storage_policy()
    limits = {k:v for k,v in policy.items() if k.startswith(('requests_', 'uploads_', 'ai_', 'format_'))}
    limits['ai_per_day'] = 7
    assert client.patch('/api/admin/storage/settings/limits', json=limits).status_code == 200
    assert db.storage_policy()['ai_per_day'] == 7 and db.storage_policy()['storage_price_credits'] == policy['storage_price_credits']
    assert client.patch('/api/admin/storage/settings/limits', json={**limits,'storage_price_credits':1}).status_code == 422


def test_admin_browser_navigation_details_access_and_responsive(env, monkeypatch, tmp_path):
    if os.getenv('PAPERSCOPE_BROWSER_TEST') != '1':
        pytest.skip('Optional Chromium verification')
    from urllib.parse import urlsplit
    from playwright.sync_api import sync_playwright, expect
    client, db, _ = env
    monkeypatch.setenv('APP_BASE_URL', 'http://localhost:8000')
    alice = login(client, db, credits=100)
    upload(client)
    admin = login(client, db, 'admin', admin=True)
    paid(db, alice['id'], day=date.today().isoformat() + ' 12:00:00')
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width':1440,'height':1000}, reduced_motion='reduce')
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('dialog', lambda dialog: dialog.accept())
        def proxy(route):
            url = urlsplit(route.request.url)
            if url.hostname != 'localhost': route.abort(); return
            response = client.request(route.request.method, url.path + ('?' + url.query if url.query else ''),
                content=route.request.post_data_buffer, headers={k:v for k,v in route.request.headers.items() if k not in {'host','content-length','cookie'}})
            route.fulfill(status=response.status_code, body=response.content,
                headers={k:v for k,v in response.headers.items() if k not in {'content-length','content-encoding','set-cookie'}})
        page.route('**/*', proxy)
        page.goto('http://localhost:8000/')
        expect(page.locator('#metric-total')).to_have_text('0')
        page.locator('[data-view="admin-dashboard"]').click()
        expect(page.locator('#admin-statistics')).to_contain_text('Tổng số dư credit')
        page.locator('[data-view="admin-users"]').click()
        page.locator('#admin-user-filter input').fill('alice')
        page.locator('#admin-user-filter button').click()
        expect(page.locator('[data-admin-user]')).to_have_count(1)
        page.locator('[data-admin-user]').click()
        expect(page.locator('#admin-user-access')).to_be_visible()
        page.locator('#admin-user-access select[name=disabled]').select_option('true')
        page.locator('#admin-user-access button').click()
        expect(page.locator('#admin-user-access select[name=disabled]')).to_have_value('true')
        page.locator('[data-user-report=activity]').click()
        expect(page.locator('#admin-user-records')).to_contain_text('Thay đổi quyền/trạng thái')
        page.locator('#admin-user-access select[name=disabled]').select_option('false')
        page.locator('#admin-user-access button').click()
        expect(page.locator('#admin-user-access select[name=disabled]')).to_have_value('false')
        for kind in ('orders','credits','papers'):
            page.locator(f'[data-user-report={kind}]').click()
            expect(page.locator('#admin-user-records table')).to_be_visible()
        assert not db.user(alice['id'])['disabled']
        for view in ('admin-dashboard','admin-payments','admin-credits','admin-activity','admin-billing','admin-ai','admin-auth','admin-review-types','admin-formats','admin-storage','admin-limits','admin-email'):
            page.set_viewport_size({'width':1440,'height':1000})
            page.locator(f'[data-view="{view}"]').click()
            expect(page.locator('#page-title')).not_to_be_empty()
            expect(page.locator('.view.active .admin-help')).to_be_visible()
            expect(page.locator('#admin-loading')).to_have_count(0)
            if view == 'admin-limits':
                page.locator('#storage-settings-form input[name=ai_per_day]').fill('8')
                page.locator('#storage-settings-form button').click()
                expect(page.locator('.toast-region')).to_contain_text('Đã lưu hạn mức')
                assert db.storage_policy()['ai_per_day'] == 8
            if view == 'admin-ai':
                page.locator('#settings-form input[name=gemini_model]').fill('test-admin-model')
                page.locator('#settings-form button').click()
                expect(page.locator('.toast-region')).to_contain_text('Đã lưu cấu hình.')
                assert main.security.settings()['gemini_model'] == 'test-admin-model'
            for width in (320,390,768):
                page.set_viewport_size({'width':width,'height':1000})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (view,width)
            if os.getenv('PAPERSCOPE_SCREENSHOT_DIR') and view in ('admin-dashboard','admin-users','admin-email'):
                page.screenshot(path=str(Path(os.environ['PAPERSCOPE_SCREENSHOT_DIR']) / (view + '.png')), full_page=True)
        page.set_viewport_size({'width':390,'height':844})
        page.locator('#mobile-menu').click()
        page.locator('[data-view="admin-users"]').click()
        expect(page.locator('#admin-user-access')).to_be_visible()
        assert not errors, errors
        browser.close()
