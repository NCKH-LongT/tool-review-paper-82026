from copy import deepcopy

import pytest

from app.reviewer import (
    REVIEW_SCHEMA,
    SCORE_KEYS,
    GeminiReviewProvider,
    provider_status,
    render_report,
    scores_from_result,
    validate_result,
)


def bilingual(value: str) -> dict[str, str]:
    return {"en": value, "vi": f"VI {value}"}


def result_fixture() -> dict:
    criteria = {
        key: {"score": 3, "evidence": bilingual(f"Evidence {key}"), "explanation": bilingual(f"Explanation {key}")}
        for key in SCORE_KEYS
    }
    return {
        "profile": {
            "title": "Paper", "authors": "Author", "paper_type": "Other",
            "research_problem": "Problem", "research_gap": "Gap", "contributions": ["Contribution"],
            "datasets": ["Dataset"], "baselines": ["Baseline"], "metrics": ["Metric"],
        },
        "criteria": criteria,
        "journal_publication": {"decision": "No", "explanation": bilingual("Not mature")},
        "overall_recommendation": {"decision": "Borderline", "rationale": bilingual("Balanced evidence")},
        "remarks": {
            "summary": bilingual("Summary"),
            "strengths_en": ["Strength one", "Strength two"],
            "strengths_vi": ["Điểm mạnh một", "Điểm mạnh hai"],
            "changes_en": ["Change one", "Change two"],
            "changes_vi": ["Sửa một", "Sửa hai"],
            "tpc": bilingual("TPC note"),
        },
        "issues": [], "claims": [],
        "reproducibility": {"score": 3, "available": ["Method"], "missing": ["Code"]},
    }


def test_report_is_bilingual_and_scores_match() -> None:
    result = result_fixture()
    validate_result(result)
    scores = scores_from_result(result)
    report = render_report(result)
    assert scores["overall_recommendation"] == "Borderline"
    assert "### Overall recommendation — Borderline" in report
    assert "### Khuyến nghị tổng thể — Borderline" in report
    assert "# Part A — English Review" in report
    assert "# Part B — Đánh giá tiếng Việt" in report


def test_invalid_recommendation_is_rejected() -> None:
    result = deepcopy(result_fixture())
    result["overall_recommendation"]["decision"] = "Weak Accept"
    with pytest.raises(ValueError, match="không hợp lệ"):
        validate_result(result)


def test_structured_schema_is_strict() -> None:
    assert REVIEW_SCHEMA["additionalProperties"] is False
    assert set(REVIEW_SCHEMA["properties"]["overall_recommendation"]["properties"]["decision"]["enum"]) == {
        "Strong Reject", "Reject", "Borderline", "Accept", "Strong Accept"
    }


def test_gemini_is_default_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    assert provider_status() == {"provider": "gemini", "configured": True, "model": "gemini-test"}
    assert GeminiReviewProvider().model == "gemini-test"
