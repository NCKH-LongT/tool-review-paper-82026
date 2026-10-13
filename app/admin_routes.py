from datetime import date, datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
import json


def admin_router(database, security, storage):
    router = APIRouter(prefix='/api/admin', dependencies=[Depends(security.admin)])

    def period(start, end, default=False):
        if default and start is None and end is None:
            end = datetime.now(timezone.utc).date()
            start = end - timedelta(days=29)
        if (start is None) != (end is None) or (start and (start > end or (end-start).days > 365 or end == date.max)):
            raise HTTPException(422, 'Chọn đủ ngày bắt đầu/kết thúc, tối đa 366 ngày, ngày bắt đầu không sau ngày kết thúc.')
        return start, end

    @router.get('/dashboard')
    def dashboard(start: date | None = None, end: date | None = None):
        return database.admin_dashboard(*period(start, end, True))

    @router.get('/users')
    def users(q: str = Query('', max_length=200), status: Literal['all', 'active', 'inactive'] = 'all',
              page: int = Query(1, ge=1, le=1000000), limit: int = Query(25, ge=1, le=100)):
        return database.admin_users(q.strip(), status, page, limit)

    @router.get('/users/{user_id}')
    def user(user_id: int):
        result = database.admin_user_detail(user_id)
        if result is None:
            raise HTTPException(404, 'Không tìm thấy tài khoản')
        return result

    @router.get('/reports/{kind}')
    def records(kind: Literal['orders', 'credits', 'activity', 'audit', 'papers'],
                user_id: int | None = Query(None, ge=1), page: int = Query(1, ge=1, le=1000000),
                limit: int = Query(25, ge=1, le=100), status: str = Query('', max_length=30),
                start: date | None = None, end: date | None = None,
                q: str = Query('', max_length=200), keyword: str = Query('', max_length=100),
                topic: str = Query('', max_length=200)):
        start, end = period(start, end)
        return database.admin_records(kind, user_id, page, limit, status, start, end, q.strip(), keyword.strip(), topic.strip())

    @router.get('/ai-usage')
    def ai_usage(user_id: int | None = Query(None, ge=1), paper_id: int | None = Query(None, ge=1),
                 start: date | None = None, end: date | None = None,
                 page: int = Query(1, ge=1, le=1000000), limit: int = Query(25, ge=1, le=100)):
        start, end = period(start, end)
        return database.ai_usage_report(user_id, paper_id, start, end, page, limit)

    def audited_paper(paper_id, actor, action):
        paper = database.get_paper(paper_id)
        if not paper or paper.get('deletion_pending'):
            raise HTTPException(404, 'Không tìm thấy bài báo')
        with database.connect() as c:
            c.execute('INSERT INTO admin_audit(actor_id,action,detail) VALUES(?,?,?)',
                      (actor['id'], action, json.dumps({'paper_id': paper_id, 'owner_id': paper['owner_id']})))
        return paper

    @router.get('/papers/{paper_id}')
    def paper_detail(paper_id: int, actor=Depends(security.admin)):
        paper = audited_paper(paper_id, actor, 'paper_read')
        paper.pop('file_path', None)
        for review in paper['reviews']:
            for key in ('output_dir', 'review_instructions', 'billing_user_id'):
                review.pop(key, None)
        owner = database.user(paper['owner_id']) if paper['owner_id'] else None
        paper['owner'] = {k: owner[k] for k in ('id', 'name', 'email')} if owner else None
        with database.connect() as c:
            ids = [r['id'] for r in c.execute('SELECT id FROM format_checks WHERE paper_id=? ORDER BY id DESC', (paper_id,))]
        paper['format_checks'] = [database.format_check(i) for i in ids]
        paper['usage'] = database.ai_usage_report(paper_id=paper_id)['summary']
        return paper

    @router.get('/papers/{paper_id}/file')
    def paper_file(paper_id: int, request: Request, actor=Depends(security.admin)):
        paper = audited_paper(paper_id, actor, 'paper_pdf_read')
        security.limit(request, 'download', actor['id'], maximum=20)
        snapshot = storage.materialize(paper_id, snapshot=True)
        try:
            path = snapshot.__enter__()
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(503, 'Không truy xuất được PDF. Hãy kiểm tra lưu trữ.') from None
        return FileResponse(path, media_type='application/pdf', filename=paper['filename'],
                            background=BackgroundTask(snapshot.__exit__, None, None, None))

    return router
