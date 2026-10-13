import io
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from uuid import uuid4
from zipfile import ZipFile

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from pydantic import ValidationError
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject

from app import main
from app.format_checker import FormatRules, analyze_format, infer_template, measure_pdf


def pdf_bytes(width=595.276, height=841.89, size=10, pages=1, text=True):
    writer = PdfWriter()
    for _ in range(pages):
        page = writer.add_blank_page(width=width, height=height)
        if text:
            font = DictionaryObject({NameObject('/Type'): NameObject('/Font'), NameObject('/Subtype'): NameObject('/Type1'), NameObject('/BaseFont'): NameObject('/Times-Roman')})
            page[NameObject('/Resources')] = DictionaryObject({NameObject('/Font'): DictionaryObject({NameObject('/F1'): writer._add_object(font)})})
            stream = DecodedStreamObject()
            stream.set_data((f'BT /F1 {size} Tf 72 {height-80} Td 14 TL ' + '\n'.join('(Research evidence and reliable methods for manuscript format testing.) Tj T*' for _ in range(12)) + '\n(Abstract and References) Tj ET').encode())
            page[NameObject('/Contents')] = writer._add_object(stream)
    out = io.BytesIO(); writer.write(out)
    return out.getvalue()


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(main.database, 'path', tmp_path / 'test.db')
    monkeypatch.setenv('APP_ENV', 'development')
    monkeypatch.setenv('STORAGE_MAINTENANCE_ENABLED', 'false')
    monkeypatch.setenv('SMTP_ENABLED', 'false')
    monkeypatch.setenv('APP_BASE_URL', 'http://testserver')
    monkeypatch.setenv('APP_ENCRYPTION_KEY', Fernet.generate_key().decode())
    monkeypatch.setenv('CAPTCHA_ENABLED', 'false')
    with TestClient(main.app) as client:
        yield client, main.database


def login(client, db, sub='alice', admin=False, credits=0):
    user = db.google_user(sub, sub + '@gmail.com', sub, admin)
    if credits:
        with db.connect() as c:
            c.execute('UPDATE users SET credits=? WHERE id=?', (credits, user['id']))
    token, csrf = db.new_session(user['id'])
    client.cookies.set('paperscope_session', token)
    client.headers['X-CSRF-Token'] = csrf
    return user


def paper(db, tmp_path, user):
    path = tmp_path / f"{user['id']}.pdf"
    path.write_bytes(pdf_bytes())
    return db.upsert_paper(dict(title='Format evidence', filename=path.name, file_path=str(path), owner_id=user['id'], page_count=1))


def test_pdf_geometry_and_noncertifying_findings(tmp_path):
    path = tmp_path / 'paper.pdf'; path.write_bytes(pdf_bytes(size=12))
    result = analyze_format(path, dict(id=1, name='Test', revision=1, rules=dict(
        page_sizes=[dict(width_mm=215.9, height_mm=279.4)], body_font_pt=10, max_pages=1, columns=2,
        min_text_margins_mm=dict(left=30), required_sections=['Abstract', 'Missing heading'])))
    assert result['measurements']['pages'][0]['width_mm'] == pytest.approx(210, abs=.02)
    assert result['measurements']['pages'][0]['dominant_font_pt'] == 12
    assert result['outcome'] == 'needs_changes'
    assert len(result['manuscript_sha256']) == 64
    by_rule = {f['rule']: f for f in result['findings']}
    assert by_rule['Khổ giấy']['status'] == 'fail'
    assert by_rule['Cỡ chữ phổ biến']['status'] == 'warning'
    assert by_rule['Lề văn bản tối thiểu']['status'] == 'warning'
    assert by_rule['Mục bắt buộc: Missing heading']['status'] == 'not_assessed'
    assert by_rule['Mục bắt buộc: Abstract']['status'] == 'warning'
    assert all(f['page'] == 1 for f in result['findings'] if f['rule'] in ('Khổ giấy', 'Cỡ chữ phổ biến'))
    assert 'text' not in result['measurements']['pages'][0]


def test_scan_is_not_a_false_pass(tmp_path):
    path = tmp_path / 'scan.pdf'; path.write_bytes(pdf_bytes(text=False))
    result = analyze_format(path, dict(rules=dict(body_font_pt=10)))
    assert result['outcome'] == 'needs_manual_review'
    assert result['counts']['not_assessed'] == 2
    assert result['counts']['fail'] == 0


def test_measure_every_page_and_enforce_page_limit(tmp_path):
    path = tmp_path / 'three.pdf'; path.write_bytes(pdf_bytes(pages=3))
    result = analyze_format(path, dict(rules=dict(max_pages=2)))
    assert [p['page'] for p in result['measurements']['pages']] == [1, 2, 3]
    assert result['counts']['fail'] == 1
    with pytest.raises(ValueError):
        measure_pdf(io.BytesIO(pdf_bytes(pages=201, text=False)))


def test_template_inference_pdf_tex_docx():
    rules, notes = infer_template('sample.pdf', pdf_bytes())
    assert rules['body_font_pt'] == 10 and rules['max_pages'] is None
    assert rules['min_text_margins_mm'] is None
    tex = br'\documentclass[a4paper,11pt,twocolumn]{article}\input{private}\write18{touch /tmp/should-not-exist}'
    rules, notes = infer_template('sample.tex', tex)
    assert rules['columns'] == 2 and rules['body_font_pt'] == 11
    assert rules['page_sizes'] == [dict(width_mm=210, height_mm=297)]
    rules, _ = infer_template('class.tex', br'\documentclass{custom}')
    assert rules['manual_checks'] and not rules['page_sizes']
    output = io.BytesIO()
    with ZipFile(output, 'w') as z:
        z.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:cols w:num="2"/></w:sectPr></w:body></w:document>')
        z.writestr('word/styles.xml', '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:style w:styleId="Normal"><w:rPr><w:sz w:val="20"/></w:rPr></w:style></w:styles>')
    rules, _ = infer_template('sample.docx', output.getvalue())
    assert rules['page_sizes'][0]['width_mm'] == pytest.approx(210, abs=.02)
    assert rules['body_font_pt'] == 10 and rules['columns'] == 2


@pytest.mark.parametrize('rules', [{}, {'body_font_pt': float('nan')}, {'max_pages': True}, {'columns': 3}, {'body_font_pt': 10, 'secret': 'ignored?'}, {'manual_checks': ['']}])
def test_invalid_rules_rejected(rules):
    with pytest.raises(ValidationError):
        FormatRules.model_validate(rules)


def test_admin_permissions_import_revision_and_export(env):
    client, db = env
    assert client.get('/api/format-profiles').status_code == 401
    login(client, db)
    assert client.get('/api/admin/format-profiles').status_code == 403
    assert client.post('/api/admin/format-profiles/import', files={'file': ('evil.tex', b'x')}).status_code == 403
    login(client, db, 'admin', True)
    initial = client.get('/api/admin/format-profiles').json()
    assert len(initial) == 3
    db.initialize()
    assert len(db.format_profiles(True)) == 3
    tex = br'\documentclass[a4paper,10pt,twocolumn]{IEEEtran}'
    response = client.post('/api/admin/format-profiles/import', files={'file': ('conference.tex', tex)})
    assert response.status_code == 201, response.text
    profile = response.json(); pid = profile['id']
    assert not profile['active'] and profile['template_sha256']
    assert len(client.get('/api/format-profiles').json()) == 3
    assert client.get(f'/api/admin/format-profiles/{pid}/template').content == tex
    rules = client.get(f'/api/admin/format-profiles/{pid}/rules').json()
    assert rules['columns'] == 2
    body = {k: profile[k] for k in ('name', 'description', 'source_url', 'rules', 'active', 'revision')}
    body['active'] = True
    updated = client.put(f'/api/admin/format-profiles/{pid}', json=body)
    assert updated.status_code == 200
    assert updated.json()['revision'] == 2
    assert client.put(f'/api/admin/format-profiles/{pid}', json=body).status_code == 409
    assert len(client.get('/api/format-profiles').json()) == 4
    body['source_url'] = 'javascript:alert(1)'
    assert client.post('/api/admin/format-profiles', json=body).status_code == 422
    assert client.post('/api/admin/format-profiles/import', files={'file': ('old.doc', b'fake')}).status_code == 415
    assert client.post('/api/admin/format-profiles/import', files={'file': ('bad.pdf', b'broken')}).status_code == 422
    assert client.post('/api/admin/format-profiles/import', files={'file': ('big.pdf', b'x' * (10 * 1024 * 1024 + 1))}).status_code == 413
    client.headers['X-CSRF-Token'] = 'wrong'
    assert client.put(f'/api/admin/format-profiles/{pid}', json=body).status_code == 403


def test_check_lifecycle_snapshot_ownership_billed(env, tmp_path):
    client, db = env
    alice = login(client, db, admin=True, credits=20)
    pid = paper(db, tmp_path, alice)
    request = dict(profile_id=1, request_id=str(uuid4()), expected_cost=20)
    response = client.post(f'/api/papers/{pid}/format-checks', json=request)
    assert response.status_code == 202, response.text
    check_id = response.json()['check_id']
    check = client.get(f'/api/format-checks/{check_id}').json()
    assert check['status'] == 'completed'
    assert check['credit_cost'] == 20 and not check['refunded']
    assert db.user(alice['id'])['credits'] == 0
    assert client.post(f'/api/papers/{pid}/format-checks', json=request).json()['check_id'] == check_id
    assert client.post(f'/api/papers/{pid}/format-checks', json={**request, 'profile_id': 2}).status_code == 409
    profile = db.format_profiles(True)[0]
    db.save_format_profile(alice['id'], {**profile, 'name': 'Edited', 'active': False}, 1)
    assert client.get(f'/api/format-checks/{check_id}').json()['profile']['name'] != 'Edited'
    assert client.post(f'/api/papers/{pid}/format-checks', json=dict(profile_id=1, request_id=str(uuid4()), expected_cost=20)).status_code == 404
    assert client.get(f'/api/format-checks/{check_id}/report').status_code == 200
    exported = client.get(f'/api/format-checks/{check_id}/report?kind=json').json()
    assert exported['result'] == check['result']
    assert exported['profile']['revision'] == 1
    assert db.get_paper(pid)['reviews'] == []
    login(client, db, 'bob')
    for url in (f'/api/format-checks/{check_id}', f'/api/format-checks/{check_id}/report', f'/api/papers/{pid}/format-checks'):
        assert client.get(url).status_code == 404
    assert client.post(f'/api/papers/{pid}/format-checks', json=request).status_code == 404


def test_concurrency_idempotency_recovery(env, tmp_path):
    client, db = env
    user = login(client, db, credits=40)
    pid = paper(db, tmp_path, user)
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = list(pool.map(lambda _: db.reserve_format_check(pid, user['id'], 1, 'same'), range(5)))
    assert len({job[0] for job in jobs}) == 1 and sum(created for _, created in jobs) == 1
    db.reserve_format_check(pid, user['id'], 2, 'second')
    with pytest.raises(ValueError):
        db.reserve_format_check(pid, user['id'], 3, 'third')
    assert db.user(user['id'])['credits'] == 0
    db.recover_format_checks()
    db.recover_format_checks()
    assert db.user(user['id'])['credits'] == 40
    assert all(c['status'] == 'failed' for c in db.list_format_checks(pid, user['id']))
    assert client.get(f'/api/format-checks/{jobs[0][0]}/report').status_code == 409


def test_format_browser_workflow(env, tmp_path, monkeypatch):
    import os
    if os.getenv('PAPERSCOPE_BROWSER_TEST') != '1':
        pytest.skip('Optional Chromium verification')
    from urllib.parse import urlsplit
    from playwright.sync_api import sync_playwright, expect
    client, db = env
    monkeypatch.setenv('APP_BASE_URL', 'http://localhost:8000')
    user = login(client, db, 'admin', True, credits=100)
    pid = paper(db, tmp_path, user)
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport=dict(width=1440, height=1000), reduced_motion='reduce')
        page.on('pageerror', lambda e: errors.append(str(e)))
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
        page.locator('[data-view="admin-formats"]').click()
        expect(page.locator('.format-profile-card')).to_have_count(3)
        if os.getenv('PAPERSCOPE_SCREENSHOT_DIR'):
            page.screenshot(path=str(Path(os.environ['PAPERSCOPE_SCREENSHOT_DIR']) / 'formats-desktop.png'), full_page=True)
        expect(page.locator('#format-pricing-form input')).to_have_value('20')
        page.locator('#format-pricing-form input').fill('27')
        page.locator('#format-pricing-form button').click()
        expect(page.locator('.toast-region')).to_contain_text('Đã lưu phí kiểm tra định dạng.')
        page.locator('#format-import input[type=file]').set_input_files(dict(name='Example.tex', mimeType='text/plain', buffer=br'\documentclass[a4paper,10pt]{article}'))
        page.locator('#format-import button').click()
        expect(page.locator('.format-profile-card')).to_have_count(4)
        expect(page.locator('#format-form input[name=active]')).not_to_be_checked()
        page.locator('#format-form input[name=active]').check()
        page.locator('#format-form button[type=submit]').click()
        expect(page.locator('#format-editor')).to_contain_text('v2')
        page.locator('[data-view="papers"]').click()
        page.locator('#paper-list [data-paper-id]').click()
        expect(page.locator('#paper-format-select option')).to_have_count(4)
        expect(page.locator('#run-format-check')).to_contain_text('27 credit')
        page.locator('#run-format-check').click()
        expect(page.locator('[data-format-report]')).to_have_count(1)
        expect(page.locator('.format-history')).to_contain_text('27 credit')
        assert db.user(user['id'])['credits'] == 73
        page.locator('[data-format-report]').click()
        expect(page.locator('.format-finding')).not_to_have_count(0)
        assert not errors, errors
        for width in [768, 390, 320]:
            page.set_viewport_size(dict(width=width, height=844))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
            assert page.locator('#detail-drawer').evaluate('(el) => el.scrollWidth <= el.clientWidth'), width
            assert page.locator('#detail-drawer').bounding_box()['x'] >= 0, width
        if os.getenv('PAPERSCOPE_SCREENSHOT_DIR'):
            page.set_viewport_size(dict(width=390, height=844))
            page.locator('.format-report').scroll_into_view_if_needed()
            page.evaluate("document.querySelector('#toast-region').replaceChildren()")
            page.screenshot(path=str(Path(os.environ['PAPERSCOPE_SCREENSHOT_DIR']) / 'format-report-mobile.png'))
        page.locator('#close-drawer').click()
        page.locator('#mobile-menu').click()
        expect(page.locator('#mobile-menu')).to_have_attribute('aria-expanded', 'true')
        page.keyboard.press('Escape')
        expect(page.locator('#mobile-menu')).to_have_attribute('aria-expanded', 'false')
        page.locator('#mobile-menu').click()
        page.locator('[data-view="formats"]').click()
        expect(page.locator('#formats-view')).to_be_visible()
        for width in [390, 320]:
            page.set_viewport_size(dict(width=width, height=844))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
        for view in ('dashboard', 'papers', 'profile', 'wallet', 'admin-dashboard'):
            page.locator('#mobile-menu').click()
            page.locator(f'[data-view="{view}"]').click()
            expect(page.locator('#admin-view' if view.startswith('admin-') else f'#{view}-view')).to_be_visible()
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), view
        login(client, db, 'reader')
        page.reload()
        expect(page.locator('#account-name')).to_have_text('reader')
        page.locator('#mobile-menu').click()
        page.locator('[data-view="formats"]').click()
        expect(page.locator('.format-profile-card')).to_have_count(4)
        assert page.locator('#format-form').count() == 0
        page.locator('[data-format-select]').first.click()
        expect(page.locator('#formats-view table')).to_contain_text('Khổ giấy')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        browser.close()
