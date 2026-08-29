from pathlib import Path

from app.db import Database


def sample_profile(path: Path) -> dict:
    path.write_bytes(b"%PDF-test")
    return {
        "title": "A Test Paper",
        "authors": "Ada Researcher",
        "abstract": "A compact abstract.",
        "keywords": ["testing", "review"],
        "paper_type": "Application Paper",
        "filename": path.name,
        "file_path": str(path),
        "file_size": path.stat().st_size,
        "page_count": 3,
    }


def test_paper_and_review_lifecycle(tmp_path: Path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()
    paper_id = database.upsert_paper(sample_profile(tmp_path / "paper.pdf"))
    paper = database.get_paper(paper_id)
    assert paper is not None
    assert paper["title"] == "A Test Paper"
    assert paper["keywords"] == ["testing", "review"]
    assert paper["status"] == "pending"

    review_id = database.create_review(paper_id, "balanced", "test-model")
    scores = {
        "scientific_quality": 3,
        "originality": 3,
        "quality_of_writing": 4,
        "topical_suitability": 4,
        "completeness_of_references": 3,
        "innovation_potential": 3,
        "implementation_viability": 4,
        "personal_expertise": 4,
        "journal_publication": "No",
        "overall_recommendation": "Borderline",
    }
    database.complete_review(review_id, paper_id, scores, "# Review", str(tmp_path / "outputs"))
    paper = database.get_paper(paper_id)
    assert paper is not None
    assert paper["status"] == "reviewed"
    assert paper["reviews"][0]["recommendation"] == "Borderline"
    assert database.dashboard()["counts"]["reviewed"] == 1


def test_upsert_does_not_duplicate_path(tmp_path: Path) -> None:
    database = Database(tmp_path / "test.db")
    database.initialize()
    profile = sample_profile(tmp_path / "paper.pdf")
    first = database.upsert_paper(profile)
    profile["title"] = "Updated title"
    second = database.upsert_paper(profile)
    assert first == second
    assert database.get_paper(first)["title"] == "Updated title"

