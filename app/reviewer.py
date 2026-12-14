from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Protocol

from google import genai
from openai import OpenAI

from app.config import ALLOWED_RECOMMENDATIONS, OUTPUT_DIR
from app.evidence import ReviewError
from app.review_checks import validate_result
from app.review_pipeline import ReviewPipeline
from app.review_schemas import Conference, Custom, SCORE_KEYS, schema

REVIEW_SCHEMA = schema(Conference)
CUSTOM_REVIEW_SCHEMA = schema(Custom)


CRITERION_LABELS = {
    "scientific_quality": ("Scientific quality", "Chất lượng khoa học"),
    "originality": ("Originality", "Tính nguyên bản / tính mới"),
    "quality_of_writing": ("Quality of writing", "Chất lượng trình bày"),
    "topical_suitability": ("Topical suitability", "Mức độ phù hợp chủ đề"),
    "completeness_of_references": ("Completeness of References", "Mức độ đầy đủ của tài liệu tham khảo"),
    "innovation_potential": ("Innovation potential of the proposed concept", "Tiềm năng đổi mới của ý tưởng đề xuất"),
    "implementation_viability": ("Implementation viability of the proposed concept", "Khả năng triển khai của ý tưởng đề xuất"),
    "personal_expertise": ("Indicate your personal expertise on the subject matter of the paper", "Mức độ am hiểu chủ đề của reviewer"),
}


def safe_slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")
    return slug[:80] or "paper"


class ReviewProvider(Protocol):
    model: str

    def review(self, pdf_path: Path, strictness: str) -> dict[str, Any]: ...


def _usage(response):
    usage = getattr(response, "usage", None)
    keys = ("total_input_tokens", "total_output_tokens", "input_tokens", "output_tokens", "total_tokens")
    return {key: getattr(usage, key) for key in keys if isinstance(getattr(usage, key, None), int)}


class GeminiReviewProvider:
    def __init__(self, model: str | None = None, api_key: str | None = None, review_type: dict | None = None) -> None:
        self.api_key = api_key
        self.review_type = review_type
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-3.7-flash")

    def review(self, pdf_path: Path, strictness: str) -> dict[str, Any]:
        api_key = self.api_key if self.api_key is not None else os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GEMINI_API_KEY chưa được cấu hình. Hãy thêm khóa Gemini vào file .env trước khi chạy AI review."
            )
        client = genai.Client(api_key=api_key)

        def generate(system, text, spec, images):
            blocks = [{"type": "text", "text": text}]
            for key, data in images.items():
                blocks.extend([{"type": "text", "text": f"Page image {key}"},
                               {"type": "image", "mime_type": "image/jpeg", "data": data}])
            response = client.interactions.create(
                model=self.model, system_instruction=system, input=blocks if images else text,
                response_format={"type": "text", "mime_type": "application/json", "schema": spec},
                store=False, timeout=240,
            )
            return response.output_text, _usage(response), getattr(response, "model", None)

        try:
            return ReviewPipeline(generate, "gemini", self.model, self.review_type).run(pdf_path, strictness)
        finally:
            client.close()


class OpenAIReviewProvider:
    def __init__(self, model: str | None = None) -> None:
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-5.5")

    def review(self, pdf_path: Path, strictness: str) -> dict[str, Any]:
        if not os.getenv("OPENAI_API_KEY"):
            raise RuntimeError("OPENAI_API_KEY chưa được cấu hình. Hãy thêm khóa vào biến môi trường hoặc file .env trước khi chạy AI review.")
        with OpenAI(timeout=240, max_retries=1) as client:
            def generate(system, text, spec, images):
                content = [{"type": "input_text", "text": text}]
                for key, data in images.items():
                    content.extend([{"type": "input_text", "text": f"Page image {key}"},
                                    {"type": "input_image", "image_url": "data:image/jpeg;base64," + data,
                                     "detail": "high"}])
                response = client.responses.create(
                    model=self.model, instructions=system, store=False,
                    input=[{"role": "user", "content": content}], max_output_tokens=16000,
                    text={"format": {"type": "json_schema", "name": "scientific_paper_review",
                                     "strict": True, "schema": spec}},
                )
                return response.output_text, _usage(response), response.model

            return ReviewPipeline(generate, "openai", self.model, None).run(pdf_path, strictness)


def get_review_provider() -> ReviewProvider:
    provider = os.getenv("AI_PROVIDER", "gemini").strip().lower()
    if provider == "gemini":
        return GeminiReviewProvider()
    if provider == "openai":
        return OpenAIReviewProvider()
    raise RuntimeError("AI_PROVIDER phải là 'gemini' hoặc 'openai'.")


def provider_status() -> dict[str, Any]:
    provider = os.getenv("AI_PROVIDER", "gemini").strip().lower()
    if provider == "gemini":
        return {
            "provider": "gemini",
            "configured": bool(os.getenv("GEMINI_API_KEY")),
            "model": os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
        }
    if provider == "openai":
        return {
            "provider": "openai",
            "configured": bool(os.getenv("OPENAI_API_KEY")),
            "model": os.getenv("OPENAI_MODEL", "gpt-5.5"),
        }
    return {"provider": provider, "configured": False, "model": "invalid provider"}


def scores_from_result(result: dict[str, Any]) -> dict[str, Any]:
    scores = {key: result["criteria"][key]["score"] for key in SCORE_KEYS}
    scores["journal_publication"] = result["journal_publication"]["decision"]
    scores["overall_recommendation"] = result["overall_recommendation"]["decision"]
    return scores


def render_report(result: dict[str, Any]) -> str:
    lines = ["# Scientific Paper Review", "", "# Part A — English Review", "", "## Review Form", ""]
    for key in SCORE_KEYS[:5]:
        en, _ = CRITERION_LABELS[key]
        item = result["criteria"][key]
        lines.extend([f"### {en} — {item['score']}/5", "", "**Evidence:**  ", item["evidence"]["en"], "", "**Explanation:**  ", item["explanation"]["en"], ""])
    journal = result["journal_publication"]
    lines.extend([f"### Would you recommend this paper for journal publication? — {journal['decision']}", "", "**Explanation:**  ", journal["explanation"]["en"], ""])
    for key in SCORE_KEYS[5:]:
        en, _ = CRITERION_LABELS[key]
        item = result["criteria"][key]
        lines.extend([f"### {en} — {item['score']}/5", ""])
        lines.extend(["**Evidence:**  ", item["evidence"]["en"], ""])
        lines.extend(["**Explanation:**  ", item["explanation"]["en"], ""])
    overall = result["overall_recommendation"]
    lines.extend([
        f"### Overall recommendation — {overall['decision']}", "",
        "**Allowed values:** Strong Reject / Reject / Borderline / Accept / Strong Accept  ", "",
        "**Decision rationale:**  ", overall["rationale"]["en"], "", "---", "",
        "## Remarks to the Authors", "", "### Brief Summary", "", result["remarks"]["summary"]["en"], "",
        "### Strong Aspects", "",
    ])
    lines.extend(f"{index}. {value}" for index, value in enumerate(result["remarks"]["strengths_en"], 1))
    lines.extend(["", "### Recommended Changes", ""])
    lines.extend(f"{index}. {value}" for index, value in enumerate(result["remarks"]["changes_en"], 1))
    lines.extend(["", "---", "", "## Remarks for TPC Member", "", result["remarks"]["tpc"]["en"], "", "# Part B — Đánh giá tiếng Việt", "", "## Phiếu đánh giá", ""])
    for key in SCORE_KEYS[:5]:
        _, vi = CRITERION_LABELS[key]
        item = result["criteria"][key]
        lines.extend([f"### {vi} — {item['score']}/5", "", "**Bằng chứng:**  ", item["evidence"]["vi"], "", "**Giải thích:**  ", item["explanation"]["vi"], ""])
    journal_vi = "Có" if journal["decision"] == "Yes" else "Không"
    lines.extend([f"### Có đề xuất bài báo cho xuất bản tạp chí không? — {journal_vi}", "", "**Giải thích:**  ", journal["explanation"]["vi"], ""])
    for key in SCORE_KEYS[5:]:
        _, vi = CRITERION_LABELS[key]
        item = result["criteria"][key]
        lines.extend([f"### {vi} — {item['score']}/5", ""])
        lines.extend(["**Bằng chứng:**  ", item["evidence"]["vi"], ""])
        lines.extend(["**Giải thích:**  ", item["explanation"]["vi"], ""])
    lines.extend([
        f"### Khuyến nghị tổng thể — {overall['decision']}", "",
        "**Các giá trị hợp lệ:** Strong Reject / Reject / Borderline / Accept / Strong Accept  ", "",
        "**Giải thích quyết định:**  ", overall["rationale"]["vi"], "", "---", "",
        "## Nhận xét gửi tác giả", "", "### Tóm tắt ngắn", "", result["remarks"]["summary"]["vi"], "",
        "### Điểm mạnh", "",
    ])
    lines.extend(f"{index}. {value}" for index, value in enumerate(result["remarks"]["strengths_vi"], 1))
    lines.extend(["", "### Các nội dung cần chỉnh sửa", ""])
    lines.extend(f"{index}. {value}" for index, value in enumerate(result["remarks"]["changes_vi"], 1))
    lines.extend(["", "---", "", "## Nhận xét dành cho TPC Member", "", result["remarks"]["tpc"]["vi"], ""])
    return "\n".join(lines)


def write_artifacts(result: dict, source_path: Path, strictness: str, review_id: int):
    """Publish only complete, validated directories. The path is also tracked by storage."""
    metadata = result.get("_review_type", {})
    custom = metadata.get("output_format") == "markdown"
    payload = {k: v for k, v in result.items() if not k.startswith("_")}
    analysis = result.get("_analysis", payload)
    issues = analysis.get("issues", [])
    artifacts = {
        **result.get("_artifacts", {}),
        "review_metadata": {k: v for k, v in metadata.items() if k != "review_instructions"},
        "review_result": {"review": payload, "analysis": analysis, "english": result.get("_english", {})},
        "paper_analysis": analysis["profile"],
        "issues": {"issues": issues},
    }
    if custom:
        scores, report, filename = {}, payload["report_markdown"], "final_review.md"
    else:
        validate_result(payload)
        scores, report, filename = scores_from_result(payload), render_report(payload), "final_review_bilingual.md"
        artifacts.update({
            "novelty_review": {"contribution_matrix": analysis["contribution_matrix"]},
            "methodology_review": {"methodology": analysis["profile"]["methodology"]},
            "experiment_review": {k: analysis[k] for k in ("baseline_comparison", "data_usage_ledger", "visual_review")},
            "claims": {"claims": analysis["claims"]},
            "reproducibility_review": {**analysis["reproducibility"], **payload["reproducibility"]},
            "internal_scores": dict(
                strictness=strictness, review_id=review_id, criteria=payload["criteria"],
                journal_publication=payload["journal_publication"],
                overall_recommendation_scale=list(ALLOWED_RECOMMENDATIONS),
                overall_recommendation=payload["overall_recommendation"],
            ),
        })
        for category in ("novelty", "methodology", "experiment", "reproducibility"):
            artifacts[category + "_review"]["issues"] = [i for i in issues if i["category"] == category]
    artifacts["review_scores"] = scores
    output_dir = OUTPUT_DIR / safe_slug(source_path.stem) / f"review_{review_id}_{strictness}"
    try:
        output_dir.parent.mkdir(parents=True, exist_ok=True)
        if output_dir.exists():
            raise FileExistsError(output_dir)
        with tempfile.TemporaryDirectory(dir=output_dir.parent, prefix=".review-") as temp:
            stage = Path(temp) / "result"
            stage.mkdir()
            if metadata.get("review_instructions"):
                (stage / "review_template.md").write_text(metadata["review_instructions"], encoding="utf-8")
            for name, data in artifacts.items():
                if name != "review_scores":
                    data = {"schema_version": 2, **data}
                path = stage / (name + ".json")
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
                if json.loads(path.read_text(encoding="utf-8")) != data:
                    raise OSError("Incomplete JSON")
            report_path = stage / filename
            report_path.write_text(report, encoding="utf-8", newline="\n")
            if not report.strip() or report_path.read_bytes() != report.encode():
                raise OSError("Incomplete report")
            stage.rename(output_dir)
    except OSError as exc:
        raise ReviewError("artifact") from exc
    return scores, report, output_dir
