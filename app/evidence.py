"""Local source locations, table cells and bounded page renders for manuscript review."""
from __future__ import annotations

import base64
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import threading
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium

from app.pdf_utils import extract_text_document


PARSER_VERSION = "2.0"
# PDFium calls must be serialized even when reviewing different papers.
_RENDER_LOCK = threading.Lock()
_HEADING = re.compile(
    r"^(?:#{1,6}\s+\S.*|(?:\d+(?:\.\d+)*\.?|[IVX]+\.)\s+[A-ZÀ-Ỹ]\D.{0,95}|"
    r"(?i:abstract|introduction|background|related works?|methods?|methodology|experiments?|"
    r"results?|discussion|conclusions?|references|appendix(?:\s+\w+)?|tóm tắt|kết luận|tài liệu tham khảo))$"
)
_CAPTION = re.compile(r"(?im)^\s*(?:fig(?:ure)?\.?|table|hình|bảng)\s*(?:\d+|[IVX]+)\b")
MAX_PAGES = 200


class ReviewError(ValueError):
    """Public error codes, never include provider bodies or manuscript text."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def check_budget(size: int, key: str, default: int):
    if size > int(os.getenv(key, str(default))):
        raise ReviewError("context")


def _ocr(image):
    exe = shutil.which("tesseract")
    if not exe:
        return ""
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    try:
        proc = subprocess.run(
            [exe, "stdin", "stdout", "-l", os.getenv("REVIEW_OCR_LANG", "eng+vie")],
            input=buffer.getvalue(), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=25, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return proc.stdout.decode("utf-8", "replace").strip() if not proc.returncode else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _render(doc, index):
    with _RENDER_LOCK:
        page = doc[index]
        try:
            width, height = page.get_size()
            if not (width > 0 and height > 0):
                raise ReviewError("parsing")
            bitmap = page.render(scale=min(3, 2000 / max(width, height)))
            try:
                return bitmap.to_pil().convert("RGB")
            finally:
                bitmap.close()
        finally:
            page.close()


@dataclass
class Evidence:
    document_hash: str
    chunks: dict[str, dict] = field(default_factory=dict)
    pages: list[dict] = field(default_factory=list)
    images: dict[str, str] = field(default_factory=dict, repr=False)
    section: int = 1
    title: str = ""
    counter: int = 0
    text_chars: int = 0
    image_bytes: int = 0

    def add(self, text, kind, page, locator, status="extracted"):
        self.counter += 1
        key = f"S{self.section}-C{self.counter}"
        self.text_chars += len(text)
        check_budget(self.text_chars, "REVIEW_MAX_INPUT_CHARS", 600_000)
        self.chunks[key] = dict(chunk_id=key, section_id=f"S{self.section}", section_title=self.title,
                                section_status="inferred" if self.title else "unknown",
                                page_start=page, page_end=page, text=text, source_kind=kind,
                                source_locator=locator, extraction_status=status)
        return key

    def add_lines(self, text: str, kind: str, page: int | None):
        lines = text.splitlines()
        start = 0
        size = 0

        def flush(stop):
            body = "\n".join(lines[start:stop]).strip()
            if body:
                self.add(body, kind, page, {"line_start": start + 1, "line_end": stop},
                         "uncertain" if kind == "ocr" else "extracted")

        for i, line in enumerate(lines):
            heading = _HEADING.fullmatch(line.strip()) if len(line) <= 150 else None
            if heading or size + len(line) > 1800 or (not line.strip() and size > 700):
                flush(i)
                start = i
                size = 0
            if heading:
                if self.chunks:
                    self.section += 1
                self.counter = 0
                self.title = line.strip()
            size += len(line) + 1
        flush(len(lines))

    def add_page(self, page, image):
        number = page.page_number
        warnings = []
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
            warnings.append("text_layer_unavailable")
        sparse = sum(ch.isalnum() for ch in text) < 80
        damaged = "\ufffd" in text or "(cid:" in text or "\x00" in text
        blank = image.convert("L").getextrema()[0] >= 250 and not text.strip()
        record = dict(page=number, native_chars=len(text), warnings=warnings, tables=[],
                      method="pdf_text+vision", captions_detected=len(_CAPTION.findall(text)))
        self.pages.append(record)
        if blank:
            record.update(method="blank", status="blank")
            return
        if sparse or damaged:
            warnings.append("sparse_text" if sparse else "damaged_text")
            recovered = _ocr(image)
            record["ocr_chars"] = len(recovered)
            if recovered:
                self.add_lines(recovered, "ocr", number)
                record["method"] = "ocr+vision"
            else:
                warnings.append("ocr_unavailable")
                record["method"] = "vision"
        if text.strip():
            self.add_lines(text, "pdf_text", number)
        # Native cells preserve column membership. Borderless or scanned tables still get a visual pass.
        if len(page.edges) > 1500:
            warnings.append("complex_grid_use_image")
        elif len(page.edges) >= 4:
            try:
                tables = page.find_tables()
                for table in tables:
                    rows = table.extract()
                    if len(rows) < 2 or len(rows[0]) < 2:
                        continue
                    ref = self.add(json.dumps(rows, ensure_ascii=False), "table", number,
                                   {"bbox": list(table.bbox), "table_index": len(record["tables"]) + 1},
                                   "check_against_image")
                    record["tables"].append(ref)
            except ReviewError:
                raise
            except Exception:
                warnings.append("table_structure_unavailable")
        buf = io.BytesIO()
        image.save(buf, "JPEG", quality=90, subsampling=0)
        raw = buf.getvalue()
        self.image_bytes += len(raw)
        check_budget(self.image_bytes, "REVIEW_MAX_IMAGE_BYTES", 12_000_000)
        ref = self.add("", "page_image", number,
                       {"width": image.width, "height": image.height, "sha256": hashlib.sha256(raw).hexdigest()},
                       "pending_visual_review")
        record.update(image_id=ref, status="pending_visual_review")
        self.images[ref] = base64.b64encode(raw).decode("ascii")

    def artifacts(self):
        info = dict(document_hash=self.document_hash, parser_version=PARSER_VERSION)
        return {
            "evidence_store": dict(**info, chunks=list(self.chunks.values())),
            "extraction_report": dict(**info, pages=self.pages, text_chars=self.text_chars,
                                     image_bytes=self.image_bytes, chunk_ids=list(self.chunks)),
        }


def extract_evidence(path: Path) -> Evidence:
    try:
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        evidence = Evidence(digest.hexdigest())
        if path.suffix.lower() in {".txt", ".md"}:
            check_budget(path.stat().st_size, "REVIEW_MAX_INPUT_CHARS", 600_000 * 4)
            _, text = extract_text_document(path)
            evidence.add_lines(text, "text", None)
        elif path.suffix.lower() == ".pdf":
            with pdfplumber.open(path) as pdf:
                if len(pdf.pages) > MAX_PAGES:
                    raise ReviewError("context")
                with _RENDER_LOCK:
                    doc = pdfium.PdfDocument(path)
                    count = len(doc)
                try:
                    if count != len(pdf.pages):
                        raise ReviewError("parsing")
                    for i, page in enumerate(pdf.pages):
                        with _render(doc, i) as image:
                            evidence.add_page(page, image)
                        page.close()
                finally:
                    with _RENDER_LOCK:
                        doc.close()
        if not evidence.chunks:
            raise ReviewError("empty")
        return evidence
    except ReviewError:
        raise
    except Exception as exc:
        raise ReviewError("parsing") from exc
