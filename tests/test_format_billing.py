import json
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest

from test_accounts import env, login
from test_storage import upload


def test_format_price_admin_validation_public_and_csrf(env):
    client, db, _ = env
    assert client.get('/api/config').json()['format_check_cost'] == 20
    login(client, db)
    url = '/api/admin/settings/format'
    assert client.patch(url, json={'format_check_cost':30}).status_code == 403
    admin = login(client, db, 'admin', admin=True)
    for value in (-1, True, 2.5, '20', 1000001, None):
        assert client.patch(url, json={'format_check_cost':value}).status_code == 422
    assert client.patch(url,json={'format_check_cost':30}).status_code == 200
    assert client.get('/api/config').json()['format_check_cost'] == 30
    with db.connect() as c:
        assert c.execute("SELECT actor_id FROM admin_audit WHERE action='settings' ORDER BY id DESC").fetchone()[0] == admin['id']
    client.headers['X-CSRF-Token']='wrong'
    assert client.patch(url,json={'format_check_cost':0}).status_code == 403
    assert db.settings_values()['format_check_cost'] == 30


def test_insufficient_and_stale_price_create_no_jobs_or_ledger(env):
    client,db,_=env
    user=login(client,db,credits=19)
    pid=upload(client).json()['id']
    url=f'/api/papers/{pid}/format-checks'
    assert client.post(url,json={'profile_id':1,'request_id':str(uuid4())}).status_code == 409
    assert client.post(url,json={'profile_id':1,'request_id':str(uuid4()),'expected_cost':20}).status_code == 409
    assert db.user(user['id'])['credits'] == 19
    with db.connect() as c:
        c.execute('UPDATE users SET credits=100 WHERE id=?',(user['id'],))
    assert client.post(url,json={'profile_id':1,'request_id':str(uuid4()),'expected_cost':10}).status_code == 409
    assert db.user(user['id'])['credits'] == 100
    with db.connect() as c:
        assert c.execute('SELECT COUNT(*) FROM format_checks').fetchone()[0] == 0
        assert c.execute('SELECT COUNT(*) FROM credit_ledger').fetchone()[0] == 0
        assert c.execute("SELECT COUNT(*) FROM usage_budgets WHERE action LIKE 'format:%'").fetchone()[0] == 0


def test_atomic_debit_and_refund_use_price_snapshot(env):
    client,db,_=env
    user=login(client,db,admin=True,credits=40)
    pid=upload(client).json()['id']
    key=str(uuid4())
    with ThreadPoolExecutor(max_workers=6) as pool:
        jobs=list(pool.map(lambda _:db.reserve_format_check(pid,user['id'],1,key,20),range(6)))
    assert sum(created for _,created in jobs)==1
    check_id=jobs[0][0]
    assert db.user(user['id'])['credits']==20
    db.save_settings({'format_check_cost':35},user['id'])
    assert db.reserve_format_check(pid,user['id'],1,key,20)==(check_id,False)
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(lambda _:db.update_format_check(check_id,'failed',error='failure'),range(6)))
    assert db.user(user['id'])['credits']==40
    assert db.format_check(check_id)['credit_cost']==20
    assert db.format_check(check_id)['refunded']==1
    db.update_format_check(check_id,'completed',{'outcome':'checks_passed'})
    assert db.format_check(check_id)['status']=='failed'
    assert len(db.wallet(user['id'])['ledger'])==2


def test_concurrent_distinct_jobs_cannot_overdraw(env):
    client,db,_=env
    user=login(client,db,credits=20)
    pid=upload(client).json()['id']
    def reserve(_):
        try:return db.reserve_format_check(pid,user['id'],1,str(uuid4()))
        except ValueError:return None
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs=list(pool.map(reserve,range(2)))
    assert sum(j is not None for j in jobs)==1
    assert db.user(user['id'])['credits']==0
    db.recover_format_checks()
    assert db.user(user['id'])['credits']==20


def test_completed_findings_billed_errors_refunded_and_free_mode(env, monkeypatch):
    client,db,_=env
    user=login(client,db,admin=True,credits=100)
    pid=upload(client).json()['id']
    url=f'/api/papers/{pid}/format-checks'
    def start():
        result=client.post(url,json={'profile_id':1,'request_id':str(uuid4()),'expected_cost':client.get('/api/config').json()['format_check_cost']})
        assert result.status_code==202,result.text
        return db.format_check(result.json()['check_id'])
    monkeypatch.setattr('app.format_routes.analyze_format',lambda *a:{'outcome':'needs_changes','counts':{'fail':1}})
    job=start()
    assert job['status']=='completed' and job['credit_cost']==20
    assert db.user(user['id'])['credits']==80
    db.update_format_check(job['id'],'failed',error='late failure')
    assert db.format_check(job['id'])['status']=='completed'
    assert db.user(user['id'])['credits']==80
    def fail(*args):raise ValueError('Bad PDF')
    monkeypatch.setattr('app.format_routes.analyze_format',fail)
    failed=start()
    assert failed['status']=='failed' and failed['refunded']==1
    assert db.user(user['id'])['credits']==80
    assert db.admin_user_detail(user['id'])['financial']['format_credits']==40
    assert db.ai_usage_report(user_id=user['id'])['summary']['calls']==0
    db.save_settings({'format_check_cost':0},user['id'])
    monkeypatch.setattr('app.format_routes.analyze_format',lambda *a:{'outcome':'checks_passed'})
    free=start()
    assert free['credit_cost']==0 and free['status']=='completed'
    assert db.user(user['id'])['credits']==80


def test_legacy_format_checks_are_not_retroactively_billed(env):
    client,db,_=env
    user=login(client,db,credits=50)
    pid=upload(client).json()['id']
    profile=db.format_profiles()[0]
    with db.connect() as c:
        c.execute('ALTER TABLE format_checks DROP COLUMN credit_cost')
        c.execute('ALTER TABLE format_checks DROP COLUMN refunded')
        check_id=c.execute('INSERT INTO format_checks(paper_id,owner_id,request_id,profile_json) VALUES(?,?,?,?)',
                           (pid,user['id'],str(uuid4()),json.dumps(profile))).lastrowid
    db.initialize(); db.initialize(); db.recover_format_checks()
    assert db.user(user['id'])['credits']==50
    assert db.format_check(check_id)['credit_cost']==0
    assert db.wallet(user['id'])['ledger']==[]
