from app.importer import similarity


def test_title_similarity_ignores_connective_words() -> None:
    assert similarity(
        "Graph-based Question Answering on University Data Using LightRAG: Design and Evaluation",
        "Graph based Question Answering University Data LightRAG Design Evaluation",
    ) > 0.8


def test_unrelated_titles_have_low_similarity() -> None:
    assert similarity("Artwork recognition with agents", "Bearing fault detection with Mamba") < 0.2

