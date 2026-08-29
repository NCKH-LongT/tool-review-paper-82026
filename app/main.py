from __future__ import annotations

import asyncio
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import (
    ALLOWED_STRICTNESS,
    MAX_UPLOAD_BYTES,
    STATIC_DIR,
    UPLOAD_DIR,
    ensure_directories,
)
from app.db import Database
from app.importer import import_workspace
from app.pdf_utils import extract_pdf
from app.reviewer import get_review_provider, provider_status, write_artifacts


database = Database()


@asynccontextmanager
async def lifespan(_: FastAPI):
    ensure_directories()
    database.initialize()
    import_workspace(database)
    yield


app = FastAPI(title="PaperScope Review Studio", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health() -> dict[str, object]:
    ai = provider_status()
    return {
        "status": "ok",
        "ai_configured": ai["configured"],
        "provider": ai["provider"],
        "model": ai["model"],
    }


@app.get("/api/dashboard")
def dashboard() -> dict[str, object]:
    return database.dashboard()


@app.get("/api/papers")
def list_papers(
    q: str = Query(default="", max_length=200),
    status: str = Query(default="", pattern="^(|pending|reviewing|reviewed|failed)$"),
) -> list[dict[str, object]]:
    return database.list_papers(q.strip(), status)


@app.get("/api/papers/{paper_id}")
def get_paper(paper_id: int) -> dict[str, object]:
    paper = database.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài báo")
    return paper


@app.get("/api/papers/{paper_id}/file")
def get_paper_file(paper_id: int) -> FileResponse:
    paper = database.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài báo")
    path = Path(paper["file_path"])
    if not path.exists():
        raise HTTPException(status_code=404, detail="File PDF không còn tồn tại")
    return FileResponse(path, media_type="application/pdf", filename=paper["filename"])


@app.get("/api/reviews/{review_id}")
def get_review(review_id: int) -> dict[str, object]:
    review = database.get_review(review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Không tìm thấy báo cáo")
    return review


@app.post("/api/papers", status_code=201)
async def upload_paper(
    file: UploadFile = File(...),
    title: str = Form(default=""),
    authors: str = Form(default=""),
) -> dict[str, object]:
    if file.content_type not in {"application/pdf", "application/x-pdf"} or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=415, detail="Chỉ hỗ trợ file PDF")
    safe_name = Path(file.filename).name
    destination = UPLOAD_DIR / f"{uuid.uuid4().hex}_{safe_name}"
    size = 0
    try:
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_UPLOAD_BYTES:
                    raise HTTPException(status_code=413, detail="PDF vượt quá giới hạn 30 MB")
                output.write(chunk)
        profile, _ = await asyncio.to_thread(extract_pdf, destination)
        if title.strip():
            profile["title"] = title.strip()
        if authors.strip():
            profile["authors"] = authors.strip()
        paper_id = database.upsert_paper(profile)
        return database.get_paper(paper_id) or {}
    except HTTPException:
        destination.unlink(missing_ok=True)
        raise
    except Exception as exc:
        destination.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail=f"Không thể đọc PDF: {exc}") from exc


@app.post("/api/papers/{paper_id}/review", status_code=202)
def start_review(
    paper_id: int,
    background_tasks: BackgroundTasks,
    strictness: str = Form(default="balanced"),
) -> dict[str, object]:
    if strictness not in ALLOWED_STRICTNESS:
        raise HTTPException(status_code=422, detail="Strictness không hợp lệ")
    paper = database.get_paper(paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Không tìm thấy bài báo")
    running = next((review for review in paper["reviews"] if review["status"] in {"queued", "running"}), None)
    if running:
        return {"review_id": running["id"], "status": running["status"]}
    model = str(provider_status()["model"])
    review_id = database.create_review(paper_id, strictness, model)
    background_tasks.add_task(run_review_job, review_id, paper_id, Path(paper["file_path"]), strictness)
    return {"review_id": review_id, "status": "queued"}


def run_review_job(review_id: int, paper_id: int, path: Path, strictness: str) -> None:
    database.update_review(review_id, status="running")
    try:
        result = get_review_provider().review(path, strictness)
        scores, report, output_dir = write_artifacts(result, path, strictness, review_id)
        profile = result["profile"]
        database.update_paper_profile(
            paper_id,
            title=profile.get("title") or path.stem,
            authors=profile.get("authors", ""),
            paper_type=profile.get("paper_type", "Other"),
        )
        database.complete_review(review_id, paper_id, scores, report, str(output_dir.resolve()))
    except Exception as exc:
        database.fail_review(review_id, paper_id, str(exc))
