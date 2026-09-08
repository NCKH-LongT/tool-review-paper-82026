import os
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt

from app.storage import Drive


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid')


class StorageSettings(StrictModel):
    storage_base_mb: StrictInt = Field(ge=1, le=102400)
    upload_max_mb: StrictInt = Field(ge=1, le=200)
    storage_price_credits: StrictInt = Field(ge=1, le=1000000)
    storage_sales_enabled: StrictBool
    storage_backend: Literal['local', 'drive']
    drive_folder_id: str = Field(default='', max_length=200, pattern=r'^[A-Za-z0-9_-]*$')
    requests_per_minute: StrictInt = Field(ge=30, le=10000)
    uploads_per_minute: StrictInt = Field(ge=1, le=60)
    ai_per_minute: StrictInt = Field(ge=1, le=60)
    ai_per_day: StrictInt = Field(ge=1, le=10000)
    ai_concurrent: StrictInt = Field(ge=1, le=10)
    ai_global_concurrent: StrictInt = Field(ge=1, le=32)
    format_per_day: StrictInt = Field(ge=1, le=10000)
    format_global_concurrent: StrictInt = Field(default=4, ge=1, le=16)


class Purchase(StrictModel):
    units: StrictInt = Field(ge=1, le=100)
    expected_price: StrictInt = Field(ge=1, le=1000000)
    request_id: UUID


class Folder(StrictModel):
    folder_id: str = Field(min_length=1, max_length=200, pattern=r'^[A-Za-z0-9_-]+$')


def storage_router(database, security, storage):
    router = APIRouter(prefix='/api')

    @router.get('/storage')
    def dashboard(user=Depends(security.current_user)):
        return database.storage_dashboard(user['id'])

    @router.post('/storage/purchases')
    def purchase(body: Purchase, request: Request, user=Depends(security.current_user)):
        security.limit(request, 'storage_purchase', user['id'], maximum=6)
        return database.buy_storage(user['id'], body.units, str(body.request_id), body.expected_price)

    @router.delete('/papers/{paper_id}')
    def delete(paper_id: int, request: Request, user=Depends(security.current_user)):
        security.limit(request, 'paper_delete', user['id'], maximum=30)
        return storage.delete_paper(paper_id, user['id'])

    @router.get('/admin/storage/settings')
    def settings(actor=Depends(security.admin)):
        with database.connect() as c:
            pending = c.execute("SELECT COUNT(*) FROM stored_files WHERE drive_id!='' AND backend='local' AND deleted=0").fetchone()[0]
        return {'settings': database.storage_policy(), 'drive_credentials_configured': bool(os.getenv('SYSTEM_DRIVE_CREDENTIALS_FILE')),
                'pending_drive_files': pending}

    def test_folder(folder_id):
        drive = None
        try:
            drive = Drive()
            folder = drive.folder(folder_id)
            return {'connected': True, 'folder_name': folder['name']}
        except Exception:
            raise HTTPException(503, 'Chưa kết nối được Drive hoặc thiếu quyền thêm/xóa file. Kiểm tra credentials, Drive API và thư mục hệ thống.') from None
        finally:
            if drive:
                drive.close()

    @router.post('/admin/storage/drive/test')
    def test(body: Folder, request: Request, actor=Depends(security.admin)):
        security.limit(request, 'drive_test', actor['id'], maximum=6)
        return test_folder(body.folder_id)

    @router.put('/admin/storage/settings')
    def save(body: StorageSettings, actor=Depends(security.admin)):
        if body.storage_backend == 'drive':
            if not body.drive_folder_id:
                raise HTTPException(422, 'Cần ID thư mục Drive')
            test_folder(body.drive_folder_id)
        database.save_settings(body.model_dump(), actor['id'])
        return {'saved': True}

    def transfer(paper_id):
        try:
            storage.archive(paper_id, force=True)
        finally:
            with database.connect() as c:
                c.execute('UPDATE papers SET storage_busy=0 WHERE id=?', (paper_id,))

    @router.post('/papers/{paper_id}/storage/drive', status_code=202)
    def retry_transfer(paper_id: int, request: Request, background_tasks: BackgroundTasks, user=Depends(security.current_user)):
        security.limit(request, 'drive_transfer', user['id'], maximum=6)
        with database.connect() as c:
            c.execute('BEGIN IMMEDIATE')
            if not c.execute('SELECT 1 FROM papers WHERE id=? AND owner_id=?', (paper_id, user['id'])).fetchone():
                raise HTTPException(404, 'Không tìm thấy bài báo')
            policy = database.storage_policy(c)
            if policy['storage_backend'] != 'drive' or not policy['drive_folder_id']:
                raise HTTPException(409, 'Admin chưa bật lưu trữ Drive')
            database.assert_paper_idle_storage(c, paper_id)
            if (c.execute("SELECT 1 FROM reviews WHERE paper_id=? AND status IN ('queued','running')", (paper_id,)).fetchone()
                    or c.execute("SELECT 1 FROM format_checks WHERE paper_id=? AND status IN ('queued','running')", (paper_id,)).fetchone()):
                raise HTTPException(409, 'Hãy chờ review/kiểm tra hoàn tất')
            c.execute('UPDATE papers SET storage_busy=1 WHERE id=?', (paper_id,))
        background_tasks.add_task(transfer, paper_id)
        return {'status': 'transferring'}

    return router
