from app.pdf_utils import clean_text


def test_broken_math_characters_are_safe_to_send():
    assert clean_text("x\ud835y") == "x�y"
    assert clean_text("Kết quả 𝑥 đạt") == "Kết quả \U0001d465 đạt"
