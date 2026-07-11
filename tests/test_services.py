from backend.services import extract_themes


def test_extract_themes_returns_keywords():
    result = extract_themes("AI for Sustainable Cities", ["climate change", "urban planning"])
    assert "AI" in result
    assert any("Climate" in theme for theme in result)
    assert any("Urban" in theme or "Planning" in theme for theme in result)


def test_extract_themes_limits_count():
    result = extract_themes(
        "AI for Sustainable Cities with climate change and urban planning",
        ["sustainability", "smart cities", "green design"],
        max_themes=3,
    )
    assert len(result) == 3
