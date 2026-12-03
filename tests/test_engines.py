from app.story_engine import generate_story
from app.script_engine import generate_script
from app.character_engine import build_character_profiles
from app.export_engine import make_text_export, make_markdown_export

def test_story_demo_or_ai_returns_text():
    result = generate_story("Test Story", "Family Drama", "Hope", "A family secret", "English", 5)
    assert isinstance(result, str) and len(result) > 20

def test_script_has_title():
    result = generate_script("Test", "A family reconciles.", "Roman Urdu", 3)
    assert "Test" in result

def test_character_profiles():
    result = build_character_profiles("Story")
    assert "Character" in result or "Mother" in result

def test_exports_are_bytes():
    assert isinstance(make_text_export("Title", "Story"), bytes)
    assert isinstance(make_markdown_export("Title", "Story"), bytes)
