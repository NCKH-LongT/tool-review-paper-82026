import json
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app import main
from app.ai_features import normalize_usage
from app.manuscript_tools import ManuscriptTools
from app.reviewer import GeminiReviewProvider
from test_accounts import env, login, paper
from test_storage import upload


def test_pricing_authorization_validation_snapshot_refund_and_recovery(env, tmp_path):
    client, db, _ = env
    user = login(client, db, credits=100)
    pid = paper(db, tmp_path, user['id'])
    payload = dict(gemini_model='test', system_reviews_enabled=True, system_review_cost=27,
                   personal_review_cost=4, system_improve_cost=15, personal_improve_cost=2,
                   system_response_cost=18, personal_response_cost=5, assistance_context_mode='retrieval')
    assert client.patch('/api/admin/settings/ai', json=payload).status_code == 403
    admin = login(client, db, 'admin', admin=True)
    assert client.patch('/api/admin/settings/ai', json={**payload, 'system_review_cost':True}).status_code == 422
    assert client.patch('/api/admin/settings/ai', json={**payload, 'system_response_cost':-1}).status_code == 422
    assert client.patch('/api/admin/settings/ai', json=payload).status_code == 200
    config = client.get('/api/config').json()
    assert config['system_review_cost'] == 27 and config['personal_response_cost'] == 5
    request_id = str(uuid4())
    def reserve(_):
        return db.reserve_review(pid, user['id'], 'balanced', 'test', 'system', request_id, task_kind='response', user_input='Explain Table 1')
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = list(pool.map(reserve, range(5)))
    assert sum(created for _, created in jobs) == 1
    job = db.get_review(jobs[0][0]['id'])
    assert job['credit_cost'] == 18 and job['context_mode'] == 'retrieval'
    assert job['user_input'] == 'Explain Table 1' and job['output_format'] == 'markdown'
    assert db.user(user['id'])['credits'] == 82
    with pytest.raises(ValueError):
        db.reserve_review(pid, user['id'], 'balanced', 'test', 'system', request_id, task_kind='response', user_input='Changed')
    db.save_settings({'system_response_cost':50}, admin['id'])
    db.recover_reviews(); db.recover_reviews()
    assert db.user(user['id'])['credits'] == 100
    assert db.get_review(job['id'])['refunded'] == 1
    with db.connect() as c:
        assert c.execute("SELECT COUNT(*) FROM credit_ledger WHERE kind='refund'").fetchone()[0] == 1


def test_assistance_api_is_owned_requires_comments_and_free_price(env, tmp_path, monkeypatch):
    client, db, _ = env
    alice = login(client, db, credits=20)
    pid = paper(db, tmp_path, alice['id'])
    assert client.post(f'/api/papers/{pid}/review', data={'task_kind':'response','user_input':'  '}).status_code == 409
    assert client.post(f'/api/papers/{pid}/review', data={'task_kind':'response','user_input':'好'*10000}).status_code == 413
    assert db.user(alice['id'])['credits'] == 20
    bob = login(client, db, 'bob', admin=True)
    assert client.post(f'/api/papers/{pid}/review', data={'task_kind':'improve'}).status_code == 404
    db.save_settings({'system_improve_cost':0}, bob['id'])
    login(client, db)
    monkeypatch.setattr(main, 'run_review_job', lambda *a: None)
    result = client.post(f'/api/papers/{pid}/review', data={'task_kind':'improve', 'user_input':'Improve abstract'})
    assert result.status_code == 202
    assert db.get_review(result.json()['review_id'])['credit_cost'] == 0
    assert db.user(alice['id'])['credits'] == 20


def test_usage_retained_on_failure_deletion_unknown_and_scoped_reports(env, tmp_path):
    client, db, _ = env
    alice = login(client, db, credits=100)
    pid = paper(db, tmp_path, alice['id'])
    job, _ = db.reserve_review(pid, alice['id'], 'balanced', 'test', 'system')
    db.record_ai_usage(job['id'], 1, dict(total_input_tokens=100, total_output_tokens=20, total_cached_tokens=50, total_thought_tokens=5, total_tokens=125))
    db.record_ai_usage(job['id'], 1, dict(total_tokens=999))
    db.record_ai_usage(job['id'], 2, None)
    db.fail_review(job['id'],pid,'invalid output')
    assert client.get('/api/admin/ai-usage').status_code == 403
    login(client, db, 'admin', admin=True)
    stats = client.get(f'/api/admin/ai-usage?user_id={alice["id"]}&paper_id={pid}').json()
    assert stats['summary']['total_tokens'] == 125
    assert stats['summary']['unknown_calls'] == 1 and stats['summary']['calls'] == 2
    assert client.get('/api/admin/ai-usage?user_id=999').json()['summary']['calls'] == 0
    assert client.get('/api/admin/ai-usage?start=bad').status_code == 422
    assert client.get('/api/admin/ai-usage?start=2026-01-01').status_code == 422
    assert client.get('/api/admin/ai-usage?page=0').status_code == 422
    with db.connect() as c:
        c.execute('DELETE FROM papers WHERE id=?',(pid,))
    assert db.ai_usage_report(user_id=alice['id'])['summary']['total_tokens'] == 125
    assert normalize_usage({'total_tokens':True})['total_tokens'] is None


def test_admin_paper_search_details_pdf_audit_and_tenant_isolation(env):
    client, db, _ = env
    alice = login(client, db)
    pid = upload(client).json()['id']
    body = {'topic':'Machine learning', 'keywords':['transformers','clinical']}
    assert client.patch(f'/api/papers/{pid}/metadata',json=body).status_code == 200
    assert client.get(f'/api/admin/papers/{pid}').status_code == 403
    login(client, db, 'bob')
    assert client.patch(f'/api/papers/{pid}/metadata',json=body).status_code == 404
    assert client.get(f'/api/admin/papers/{pid}/file').status_code == 403
    admin = login(client, db, 'admin', admin=True)
    assert client.get(f'/api/papers/{pid}').status_code == 404
    assert client.get('/api/admin/reports/papers?keyword=transformer&topic=learning&q=alice').json()['total'] == 1
    assert client.get('/api/admin/reports/papers?keyword=absent').json()['total'] == 0
    assert client.get('/api/admin/reports/papers?status=reviewed').json()['total'] == 0
    result = client.get(f'/api/admin/papers/{pid}')
    assert result.status_code == 200
    assert result.json()['owner']['id'] == alice['id'] and 'file_path' not in result.text
    assert client.get(f'/api/admin/papers/{pid}/file').content.startswith(b'%PDF')
    logs = client.get('/api/admin/reports/audit').json()['items']
    assert {'paper_read','paper_pdf_read'} <= {r['action'] for r in logs}
    assert all(r['actor_id'] == admin['id'] for r in logs)
    assert client.patch(f'/api/admin/users/{alice["id"]}',json={'role':'admin','disabled':False}).status_code == 200
    login(client,db)
    assert client.get('/api/admin/ai-usage').status_code == 200


def test_provider_records_usage_before_invalid_json_and_retrieval_scope(monkeypatch, tmp_path):
    job = dict(task_kind='improve', review_type_id=0, review_type_name='Improve',review_type_revision=1,
        review_instructions='Improve', output_format='markdown',credit_cost=10,billing_mode='system',user_input='Improve methods',context_mode='retrieval')
    manuscript = '[[PAGE 1]]\nIntroduction only\n[[PAGE 2]]\nMethods randomization controlled study'
    monkeypatch.setattr('app.reviewer.extract_pdf',lambda _: ({},manuscript))
    calls=[]
    def create(**kwargs):
        calls.append(kwargs)
        if 'tools' in kwargs:
            return SimpleNamespace(usage={'total_tokens':10},steps=[SimpleNamespace(type='function_call',name='read_chunks',arguments={'chunk_ids':['P2-C1']})])
        return SimpleNamespace(usage={'total_tokens':30},output_text=json.dumps({'profile':{'title':'T','authors':'A','paper_type':'Other'},'report_markdown':'Suggested edits [Page 2]'}))
    monkeypatch.setattr('app.reviewer.genai.Client', lambda **_: SimpleNamespace(interactions=SimpleNamespace(create=create)))
    provider=GeminiReviewProvider(model='test',api_key='x',review_type=job)
    usage=[];provider.usage_callback=usage.append
    result=provider.review(tmp_path/'paper.pdf','balanced')
    assert len(usage)==2 and len(calls)==2
    assert 'Introduction only' not in calls[1]['input'] and 'Methods randomization' in calls[1]['input']
    assert result['_context_coverage']['selected_chunks']==['P2-C1']
    assert 'chưa đánh giá toàn văn' in result['report_markdown']
    job['context_mode']='full'
    def invalid(**kw):
        return SimpleNamespace(usage={'total_tokens':7},output_text='not json')
    monkeypatch.setattr('app.reviewer.genai.Client',lambda **_: SimpleNamespace(interactions=SimpleNamespace(create=invalid)))
    with pytest.raises(ValueError):provider.review(tmp_path/'paper.pdf','balanced')
    assert usage[-1]['total_tokens']==7


def test_manuscript_tools_reject_unscoped_access_and_bound_context():
    tool=ManuscriptTools('[[PAGE 1]]\n'+'A'*100000)
    for name,args in [('read_chunks',{'chunk_ids':['../../secret']}),('get_user',{'id':1}),('search_manuscript',{'query':'x'*201})]:
        with pytest.raises(ValueError):tool.execute(name,args)
    tool.execute('read_chunks',{'chunk_ids':list(tool.chunks)[:12]})
    tool.execute('read_chunks',{'chunk_ids':list(tool.chunks)[12:24]})
    assert tool.used_chars<=48000


def test_assistance_job_writes_artifacts_preserves_profile_and_refunds_invalid_output(env, monkeypatch):
    client, db, _ = env
    alice = login(client, db, credits=100)
    pid = upload(client).json()['id']
    original_title = db.get_paper(pid)['title']
    def create(**kwargs):
        return SimpleNamespace(usage={'total_input_tokens':100, 'total_output_tokens':20,'total_tokens':120},
            output_text=json.dumps({'profile':{'title':'Do not overwrite','authors':'AI','paper_type':'Other'},'report_markdown':'# Suggested revision\n\n[Page 1] Add explanation.'}))
    monkeypatch.setattr('app.reviewer.genai.Client',lambda **_:SimpleNamespace(interactions=SimpleNamespace(create=create)))
    request = dict(task_kind='response',user_input='Reviewer asks for clearer methodology.',request_id=str(uuid4()))
    result = client.post(f'/api/papers/{pid}/review',data=request)
    assert result.status_code == 202
    job = db.get_review(result.json()['review_id'])
    assert job['status']=='completed' and job['credit_cost']==10
    assert db.get_paper(pid)['title']==original_title
    from pathlib import Path
    assert (Path(job['output_dir'])/'final_review.md').is_file()
    assert json.loads((Path(job['output_dir'])/'review_metadata.json').read_text())['user_input']==request['user_input']
    assert client.post(f'/api/papers/{pid}/review',data=request).json()['review_id']==job['id']
    assert db.user(alice['id'])['credits']==90
    assert db.ai_usage_report(paper_id=pid)['summary']['total_tokens']==120
    monkeypatch.setattr('app.reviewer.genai.Client',lambda **_:SimpleNamespace(interactions=SimpleNamespace(create=lambda **_:SimpleNamespace(usage={'total_tokens':7},output_text='broken'))))
    failed = client.post(f'/api/papers/{pid}/review',data={**request,'request_id':str(uuid4())}).json()['review_id']
    assert db.get_review(failed)['status']=='failed'
    assert db.user(alice['id'])['credits']==90
    assert db.ai_usage_report(paper_id=pid)['summary']['total_tokens']==127


def test_ai_browser_prices_assistance_admin_search_and_token_filters(env, monkeypatch):
    import os
    if os.getenv('PAPERSCOPE_BROWSER_TEST') != '1':
        pytest.skip('Optional Chromium verification')
    from urllib.parse import urlsplit
    from playwright.sync_api import sync_playwright, expect
    client, db, _ = env
    monkeypatch.setenv('APP_BASE_URL','http://localhost:8000')
    admin=login(client,db,'admin',admin=True,credits=100)
    pid=upload(client).json()['id']
    def create(**kwargs):
        return SimpleNamespace(usage={'total_input_tokens':30,'total_output_tokens':20,'total_tokens':50},
            output_text=json.dumps({'profile':{'title':'Test','authors':'Test','paper_type':'Other'},'report_markdown':'# Góp ý\n\nĐề xuất sửa [Page 1].'}))
    monkeypatch.setattr('app.reviewer.genai.Client',lambda **_:SimpleNamespace(interactions=SimpleNamespace(create=create)))
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        def proxy(route):
            url=urlsplit(route.request.url)
            if url.hostname!='localhost':route.abort();return
            response=client.request(route.request.method,url.path+('?' + url.query if url.query else ''),
                content=route.request.post_data_buffer,headers={k:v for k,v in route.request.headers.items() if k not in {'host','content-length','cookie'}})
            route.fulfill(status=response.status_code,body=response.content,headers={k:v for k,v in response.headers.items() if k not in {'content-length','content-encoding','set-cookie'}})
        page.route('**/*',proxy)
        page.goto('http://localhost:8000/')
        expect(page.locator('#metric-total')).to_have_text('1')
        page.locator('[data-view=admin-ai]').click()
        expect(page.locator('[name=system_response_cost]')).to_have_value('10')
        page.locator('[name=system_response_cost]').fill('17')
        page.locator('#settings-form button').click()
        expect(page.locator('.toast-region')).to_contain_text('Đã lưu cấu hình.')
        assert db.settings_values()['system_response_cost']==17
        page.evaluate(f'openPaper({pid})')
        page.locator('#assistance-form [name=task_kind]').select_option('response')
        page.locator('#assistance-form [name=user_input]').fill('Reviewer: clarify methods.')
        expect(page.locator('[data-assistance-price]')).to_contain_text('17 credit')
        page.locator('#assistance-form button').click()
        expect(page.locator('.review-history')).to_contain_text('17 credit')
        page.locator('[data-view-review]').first.click()
        expect(page.locator('#report-slot')).to_contain_text('Đề xuất sửa')
        page.locator('#close-drawer').click()
        page.locator('[data-view=admin-papers]').click()
        page.locator('#all-paper-filter [name=q]').fill('admin@gmail.com')
        page.locator('#all-paper-filter button').click()
        expect(page.locator('#all-paper-results [data-admin-paper]')).to_have_count(1)
        page.locator('#all-paper-results [data-admin-paper]').click()
        expect(page.locator('#drawer-body')).to_contain_text('Reviewer: clarify methods.')
        page.locator('#close-drawer').click()
        page.locator('[data-view=admin-tokens]').click()
        expect(page.locator('#token-results')).to_contain_text('50')
        page.locator('#token-filter [name=user_id]').fill(str(admin['id']))
        page.locator('#token-filter button').click()
        expect(page.locator('#token-results')).to_contain_text('response')
        for width in (320,390,768):
            page.set_viewport_size({'width':width,'height':1000})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors,errors
        browser.close()


@pytest.mark.parametrize('task,mode,cost', [('review','system',21),('review','personal',6),('improve','system',11),('improve','personal',2),('response','system',19),('response','personal',4)])
def test_all_task_prices_are_taken_from_settings(env, tmp_path, task, mode, cost):
    client, db, _=env
    user=login(client,db,admin=True,credits=100)
    pid=paper(db,tmp_path,user['id'])
    db.save_settings({f'{mode}_{task}_cost':cost},user['id'])
    args=dict(paper_id=pid,user_id=user['id'],strictness='balanced',model='test',mode=mode,task_kind=task,user_input='Review concern',request_id=str(uuid4()))
    job,_=db.reserve_review(**args)
    assert db.get_review(job['id'])['credit_cost']==cost
    assert db.user(user['id'])['credits']==100-cost
    with pytest.raises(ValueError):
        db.reserve_review(**{**args,'request_id':str(uuid4())})
    db.fail_review(job['id'],pid,'failed')
    assert db.user(user['id'])['credits']==100


def test_stale_displayed_price_never_debits_and_replay_keeps_old_price(env, tmp_path):
    client,db,_=env
    user=login(client,db,admin=True,credits=100)
    pid=paper(db,tmp_path,user['id'])
    db.save_settings({'system_review_cost':20},user['id'])
    with pytest.raises(ValueError,match='Giá AI đã thay đổi'):
        db.reserve_review(pid,user['id'],'balanced','test','system',expected_cost=10)
    assert db.user(user['id'])['credits']==100
    key=str(uuid4())
    job,_=db.reserve_review(pid,user['id'],'balanced','test','system',key,expected_cost=20)
    db.save_settings({'system_review_cost':30},user['id'])
    replay,created=db.reserve_review(pid,user['id'],'balanced','test','system',key,expected_cost=20)
    assert replay['id']==job['id'] and not created
    assert db.user(user['id'])['credits']==80
