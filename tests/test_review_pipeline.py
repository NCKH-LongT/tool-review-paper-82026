"""Exercise the scientific pipeline without transmitting a manuscript or charging a key."""
import base64
import io
import json
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest
from PIL import Image, ImageDraw
from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, NameObject

from app import evidence, reviewer
from app.evidence import ReviewError, extract_evidence
from app.review_checks import InvalidReview, check_analysis, check_translation, validate_result
from app.review_pipeline import ReviewPipeline
from app.review_schemas import Analysis, TOPICS
from scripts.evaluate_reviews import evaluate
from test_accounts import env, login
from test_formats import pdf_bytes
from test_reviewer import result_fixture


def manuscript_analysis():
    return dict(
        profile=dict(
            title="Evaluation", authors="", paper_type="ML", paper_type_basis="Prediction study",
            type_confidence="high", research_problem="Classification", research_gap="Transfer",
            research_questions=[], hypotheses=[], contributions=["First model"], methodology="Learning",
            datasets=[], baselines=[], metrics=[], experiments=[], main_results=[],
            limitations_declared_by_authors=[], references=[],
        ),
        visual_review=[],
        coverage=[dict(topic=t, status="assessed", assessment="See protocol", evidence_ids=["S1-C1"])
                  for t in TOPICS],
        claims=[dict(claim_id="C1", central=True, claim="Transfer", evidence_ids=["S1-C1"],
                     assessment="Unsupported", reason="Identical test")],
        contribution_matrix=[dict(contribution_id="P1", claim_ids=["C1"], claimed_novelty="Transfer",
                                  prior_work_basis="Method", claimed_difference="New setting",
                                  supporting_evidence_ids=["S1-C1"], novelty_assessment="Uncertain")],
        baseline_comparison=[], data_usage_ledger=[],
        reproducibility=dict(available=["Model"], missing=["Code"], uncertain=[]),
        strengths=[dict(text="Clear task", evidence_ids=["S1-C1"])],
        issues=[dict(issue_id="I1", category="experiment", severity="critical", classification="Confirmed issue",
                     finding="Test data used in pretraining", evidence_ids=["S1-C1"], checked_ids=[],
                     quotes=[dict(chunk_id="S1-C1", text="Pretraining included the test set")],
                     claim_ids=["C1"], impact="Invalidates test", fatal=True, recommendation="Use a new test set")],
    )


def english_review():
    return dict(
        criteria={key: dict(score=2, evidence="Overlap", evidence_ids=["S1-C1"], explanation="Biased estimate")
                  for key in reviewer.SCORE_KEYS},
        reproducibility_score=2, journal_publication=dict(decision="No", explanation="Unreliable evaluation"),
        overall_recommendation=dict(decision="Reject", rationale="Invalid test"),
        summary="Transfer study", tpc="Reject due to test overlap",
        strengths=[dict(text=t, evidence_ids=["S1-C1"]) for t in ("Clear task", "Motivation")],
        changes=[dict(text=t, issue_ids=["I1"], evidence_ids=["S1-C1"])
                 for t in ("Rebuild test", "Recheck claims")],
    )


def passed():
    return dict(evidence_supported=True, coverage_complete=True, corrections_actionable=True,
                decision_consistent=True, translation_equivalent=True, corrections=[])


class Fake:
    def __init__(self, **overrides):
        self.calls = []
        self.overrides = overrides

    def __call__(self, system, text, spec, images):
        body = json.JSONDecoder().raw_decode(text)[0]
        kind = next(iter(spec["properties"]))
        self.calls.append((kind, body, images))
        if self.overrides.get(kind):
            response = self.overrides[kind].pop(0)
        elif kind == "profile":
            response = manuscript_analysis()
        elif kind == "criteria":
            response = english_review()
        elif kind == "translations":
            response = dict(translations=["Dịch " + item for item in body["fields"]])
        else:
            response = passed()
        return json.dumps(response), {"total_tokens": 12}, "mock-revision"


@pytest.fixture
def manuscript(tmp_path):
    path = tmp_path / "study.md"
    path.write_text("# Study\nPretraining included the test set.\n## Experiments\nTemporal fine tuning.", encoding="utf-8")
    return path


def pipeline(fake):
    return ReviewPipeline(fake, "mock", "fake", {"review_instructions": "My rubric"})


def test_complete_review_repair_and_artifacts(manuscript, tmp_path, monkeypatch):
    monkeypatch.setattr(reviewer, "OUTPUT_DIR", tmp_path / "out")
    analysis = manuscript_analysis()
    for category in ("writing", "references", "reproducibility"):
        analysis["issues"].append(dict(analysis["issues"][0], category=category, issue_id=category,
                                       severity="low", finding=category + " finding", fatal=False))
    accepted = english_review()
    accepted["overall_recommendation"]["decision"] = "Strong Accept"
    fake = Fake(profile=[analysis], criteria=[accepted])
    result = pipeline(fake).run(manuscript, "balanced")
    assert [x[0] for x in fake.calls] == ["profile", "criteria", "criteria", "translations", "evidence_supported"]
    assert "criteria" not in fake.calls[0][1]
    assert "analysis" in fake.calls[1][1]
    scores, report, folder = reviewer.write_artifacts(result, manuscript, "balanced", 1)
    read = lambda name: json.loads((folder / name).read_text(encoding="utf-8"))
    assert read("review_scores.json") == scores
    assert scores["overall_recommendation"] == "Reject"
    assert "### Overall recommendation — Reject" in report
    assert "### Khuyến nghị tổng thể — Reject" in report
    assert "[Lines 1-2, S1-C1]" in report
    assert read("issues.json")["issues"] == analysis["issues"]
    assert read("review_metadata.json")["call_count"] == 5
    assert read("validation_report.json")["repaired"]
    assert len(read("review_coverage.json")["checks"]) == len(TOPICS)
    assert read("evidence_store.json")["chunks"][1]["source_locator"]["line_start"] == 3
    assert read("experiment_review.json")["issues"][0]["fatal"]
    original = (folder / "review_result.json").read_bytes()
    with pytest.raises(ReviewError, match="artifact"):
        reviewer.write_artifacts(result, manuscript, "balanced", 1)
    assert (folder / "review_result.json").read_bytes() == original


def test_benchmark_uses_human_labels_and_repeated_run_pairs(manuscript, tmp_path, monkeypatch):
    monkeypatch.setattr(reviewer, "OUTPUT_DIR", tmp_path / "out")
    rows = []
    for review_id in (1, 2):
        result = pipeline(Fake()).run(manuscript, "balanced")
        _, _, folder = reviewer.write_artifacts(result, manuscript, "balanced", review_id)
        rows.append(json.dumps(dict(directory=str(folder), expected_issues=["leakage", "sampling"],
                                    matches={"I1": "leakage"}, supported_findings=["I1"],
                                    applicable_topics=["sampling_and_splits", "leakage"],
                                    bilingual_equivalent=review_id == 1)))
    manifest = tmp_path / "gold.jsonl"
    manifest.write_text("\n".join(rows), encoding="utf-8")
    metrics = evaluate(manifest)
    assert metrics["precision"] == 1 and metrics["recall"] == 0.5
    assert metrics["decision_change_rate"] == 0 and metrics["bilingual_equivalence"] == 0.5


def test_validation_failure_does_not_publish_or_double_charge(env, monkeypatch):
    client, db, _ = env
    user = login(client, db, credits=20)
    bad = manuscript_analysis()
    bad["claims"][0]["evidence_ids"] = ["S99-C99"]
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(output_text=json.dumps(bad))

    monkeypatch.setattr(reviewer.genai, "Client", lambda **kwargs: SimpleNamespace(
        interactions=SimpleNamespace(create=create), close=lambda: None))
    paper = client.post("/api/papers", files={"file": ("study.md", b"# Study\nSome data", "text/markdown")})
    assert paper.status_code == 201
    pid = paper.json()["id"]
    assert client.get(f"/api/papers/{pid}/file").content == b"# Study\nSome data"
    assert client.post(f"/api/papers/{pid}/format-checks", json={"profile_id": 1, "request_id": str(uuid4())}).status_code == 415
    settings = {"venue_constraints": "Bioinformatics", "style_preferences": "Short", "request_id": str(uuid4())}
    reply = client.post(f"/api/papers/{pid}/review", data=settings)
    job = db.get_review(reply.json()["review_id"])
    assert job["status"] == "failed" and "[evidence]" in job["error"] and job["refunded"]
    assert len(calls) == 2 and "S99-C99" in calls[1]["input"]
    assert job["venue_constraints"] == "Bioinformatics" and "Short" in calls[0]["input"]
    assert not Path(job["output_dir"]).exists()
    assert db.user(user["id"])["credits"] == 20
    assert client.post(f"/api/papers/{pid}/review", data={**settings, "style_preferences": "Other"}).status_code == 409


def test_semantic_audit_retries_only_translation_once(manuscript):
    mismatch = dict(passed(), translation_equivalent=False, corrections=["Reversed negation"])
    fake = Fake(evidence_supported=[mismatch, mismatch])
    with pytest.raises(ReviewError, match="consistency"):
        pipeline(fake).run(manuscript, "balanced")
    assert [x[0] for x in fake.calls] == ["profile", "criteria", "translations", "evidence_supported",
                                        "translations", "evidence_supported"]


@pytest.mark.parametrize("field,bad", [("scientific_quality", True), ("quality_of_writing", 2.5),
                                        ("personal_expertise", 0), ("originality", 6)])
def test_local_score_contract(field, bad):
    result = result_fixture()
    result["criteria"][field]["score"] = bad
    with pytest.raises(InvalidReview):
        validate_result(result)


def test_empty_explanations_journal_reproducibility_and_changed_numbers():
    for path, invalid in [
        (("journal_publication", "decision"), "Maybe"),
        (("criteria", "scientific_quality", "explanation", "vi"), "  "),
        (("criteria", "originality", "evidence", "en"), ""),
        (("reproducibility", "score"), 99),
    ]:
        result = result_fixture()
        node = result
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = invalid
        with pytest.raises(InvalidReview):
            validate_result(result)
    with pytest.raises(InvalidReview):
        check_translation("F1 is 0.72", "F1 đạt 0,82")


def test_missing_coverage_quote_mismatch_and_fake_page(manuscript):
    source = extract_evidence(manuscript)
    analysis = manuscript_analysis()
    for field, change in [("coverage", []), ("claims", [dict(analysis["claims"][0], reason="[Page 999]")]),
                          ("issues", [dict(analysis["issues"][0], quotes=[dict(chunk_id="S1-C1", text="Unseen")])]),
                          ("issues", [dict(analysis["issues"][0], classification="Potential issue")])]:
        with pytest.raises(InvalidReview):
            check_analysis(Analysis.model_validate({**analysis, field: change}), source)
    assert source.chunks == extract_evidence(manuscript).chunks


def test_blank_pdf_and_budget_stop_before_provider(tmp_path, manuscript, monkeypatch):
    blank = tmp_path / "empty.pdf"
    blank.write_bytes(pdf_bytes(text=False))
    fake = Fake()
    with pytest.raises(ReviewError, match="empty"):
        pipeline(fake).run(blank, "strict")
    monkeypatch.setenv("REVIEW_MODEL_LIMITS", '{"fake": 100}')
    with pytest.raises(ReviewError, match="context"):
        pipeline(fake).run(manuscript, "strict")
    assert not fake.calls


def test_scan_ocr_image_is_sent_and_unreadable_evidence_blocks_scoring(tmp_path, monkeypatch):
    scan = tmp_path / "scan.pdf"
    image = Image.new("RGB", (500, 300), "white")
    ImageDraw.Draw(image).rectangle((15, 20, 145, 200), fill="black")
    image.save(scan, "PDF")
    monkeypatch.setattr(evidence, "_ocr", lambda _: "Pretraining included the test set")
    analysis = manuscript_analysis()
    analysis["visual_review"] = [dict(image_id="S1-C2", status="partial", observations="Chart",
                                      limitations=["Axis unreadable"], essential_unreadable=True)]
    calls = []

    def create(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(output_text=json.dumps(analysis))

    monkeypatch.setattr(reviewer.genai, "Client", lambda **kwargs: SimpleNamespace(
        interactions=SimpleNamespace(create=create), close=lambda: None))
    with pytest.raises(ReviewError, match="unreadable"):
        reviewer.GeminiReviewProvider(model="test", api_key="mock").review(scan, "balanced")
    assert len(calls) == 1
    blocks = calls[0]["input"]
    assert json.loads(blocks[0]["text"])["source_chunks"][0]["source_kind"] == "ocr"
    assert blocks[2]["type"] == "image" and blocks[2]["mime_type"] == "image/jpeg"
    rendered = Image.open(io.BytesIO(base64.b64decode(blocks[2]["data"])))
    assert rendered.width > 0 and rendered.height > 0


def test_native_grid_keeps_cell_mapping_and_visual_audit_receives_page(tmp_path):
    path = tmp_path / "table.pdf"
    writer = PdfWriter()
    page = writer.add_page(PdfReader(io.BytesIO(pdf_bytes())).pages[0])
    stream = DecodedStreamObject()
    stream.set_data(page.get_contents().get_data() + b"""
        50 100 300 90 re S
        50 130 m 350 130 l S 50 160 m 350 160 l S 200 100 m 200 190 l S
        BT /F1 12 Tf 60 170 Td (Method) Tj 150 0 Td (Accuracy) Tj ET
        BT /F1 12 Tf 60 140 Td (Baseline) Tj 150 0 Td (0.78) Tj ET
        BT /F1 12 Tf 60 110 Td (Proposed) Tj 150 0 Td (0.81) Tj ET
    """)
    page[NameObject("/Contents")] = writer._add_object(stream)
    writer.write(path)
    source = extract_evidence(path)
    table_id, = source.pages[0]["tables"]
    assert json.loads(source.chunks[table_id]["text"]) == [
        ["Method", "Accuracy"], ["Baseline", "0.78"], ["Proposed", "0.81"]]
    image_id, = source.images
    analysis = manuscript_analysis()
    analysis["issues"] = []
    analysis["visual_review"] = [dict(image_id=image_id, status="readable", observations="Two methods",
                                      limitations=[], essential_unreadable=False)]
    english = english_review()
    for row in english["changes"]:
        row["issue_ids"] = []
    english["criteria"]["scientific_quality"]["evidence_ids"] = [table_id]
    fake = Fake(profile=[analysis], criteria=[english])
    result = pipeline(fake).run(path, "balanced")
    assert list(fake.calls[0][2]) == list(fake.calls[-1][2]) == [image_id]
    assert result["_artifacts"]["extraction_report"]["pages"][0]["status"] == "readable"
    assert f"[Page 1, {table_id}]" in result["criteria"]["scientific_quality"]["evidence"]["vi"]


def test_atomic_publish_failure(manuscript, tmp_path, monkeypatch):
    dest = tmp_path / "outputs"
    monkeypatch.setattr(reviewer, "OUTPUT_DIR", dest)
    result = pipeline(Fake()).run(manuscript, "strict")
    original = Path.write_text

    def fail(self, *args, **kwargs):
        if self.name == "final_review_bilingual.md":
            raise OSError("disk full")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail)
    with pytest.raises(ReviewError, match="artifact"):
        reviewer.write_artifacts(result, manuscript, "strict", 1)
    assert not list(dest.rglob("*.json"))
