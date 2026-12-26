"""Tests for the flashcard file handler module.

Comprehensive test suite covering both valid formats and error cases
for the flashcard loader, using pytest fixtures and temporary files.
"""

import json
import pytest

from utils.file_handler import FlashcardLoadError, load_flashcards

# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def valid_array_data() -> list:
    """Sample valid array format flashcards."""
    return [
        {"front": "API", "back": "Application Programming Interface"},
        {"front": "CDN", "back": "Content Delivery Network"},
        {"front": "CPU", "back": "Central Processing Unit"},
    ]


@pytest.fixture
def valid_object_data() -> dict:
    """Sample valid object format with 'cards' key."""
    return {
        "cards": [
            {"front": "Which keyword defines a function?", "back": "def"},
            {"front": "Which built-in returns the length?", "back": "len"},
            {"front": "Which keyword starts a loop?", "back": "for"},
        ]
    }


@pytest.fixture
def single_card_array() -> list:
    """Single card in array format."""
    return [{"front": "Q", "back": "A"}]


@pytest.fixture
def single_card_object() -> dict:
    """Single card in object format."""
    return {"cards": [{"front": "Q", "back": "A"}]}


# ============================================================================
# Valid Format Tests
# ============================================================================


class TestValidArrayFormat:
    """Tests for array format: [{"front": "...", "back": "..."}, ...]"""

    def test_load_valid_array_format(self, tmp_path, valid_array_data):
        """Test loading valid array format JSON."""
        file_path = tmp_path / "cards.json"
        file_path.write_text(json.dumps(valid_array_data))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 3
        assert cards[0]["front"] == "API"
        assert cards[0]["back"] == "Application Programming Interface"
        assert cards[2]["front"] == "CPU"

    def test_load_array_with_single_card(self, tmp_path, single_card_array):
        """Test loading array format with a single card."""
        file_path = tmp_path / "single.json"
        file_path.write_text(json.dumps(single_card_array))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 1
        assert cards[0]["front"] == "Q"
        assert cards[0]["back"] == "A"


class TestValidObjectFormat:
    """Tests for object format: {"cards": [...]} with front/back."""

    def test_load_valid_object_format(self, tmp_path, valid_object_data):
        """Test loading valid object format with 'cards' key."""
        file_path = tmp_path / "cards.json"
        file_path.write_text(json.dumps(valid_object_data))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 3
        assert cards[0]["front"] == "Which keyword defines a function?"
        assert cards[0]["back"] == "def"
        assert cards[2]["front"] == "Which keyword starts a loop?"

    def test_load_object_with_single_card(self, tmp_path, single_card_object):
        """Test loading object format with a single card."""
        file_path = tmp_path / "single.json"
        file_path.write_text(json.dumps(single_card_object))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 1
        assert cards[0]["front"] == "Q"
        assert cards[0]["back"] == "A"

    def test_load_object_format_with_extra_keys(self, tmp_path):
        """Test that object format ignores extra keys."""
        data = {
            "metadata": {"created": "2024-01-01"},
            "cards": [
                {"front": "Q1", "back": "A1"},
                {"front": "Q2", "back": "A2"},
            ],
            "version": "1.0",
        }
        file_path = tmp_path / "cards.json"
        file_path.write_text(json.dumps(data))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 2
        assert cards[0]["front"] == "Q1"


# ============================================================================
# File Access Error Tests
# ============================================================================


class TestFileAccessErrors:
    """Tests for file access and reading errors."""

    def test_missing_file(self, tmp_path):
        """Test error when file does not exist."""
        file_path = tmp_path / "nonexistent.json"

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "File not found" in str(exc_info.value)
        assert "nonexistent.json" in str(exc_info.value)

    def test_directory_instead_of_file(self, tmp_path):
        """Test error when path is a directory."""
        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(tmp_path))

        assert "not a file" in str(exc_info.value)


# ============================================================================
# JSON Syntax Error Tests
# ============================================================================


class TestJsonSyntaxErrors:
    """Tests for invalid JSON syntax."""

    def test_invalid_json_syntax(self, tmp_path):
        """Test error on malformed JSON."""
        file_path = tmp_path / "invalid.json"
        file_path.write_text("{invalid json syntax")

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "Invalid JSON syntax" in str(exc_info.value)

    def test_incomplete_json(self, tmp_path):
        """Test error on incomplete JSON."""
        file_path = tmp_path / "incomplete.json"
        file_path.write_text('[{"front": "Q"')

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "Invalid JSON syntax" in str(exc_info.value)


# ============================================================================
# Root Structure Error Tests
# ============================================================================


class TestRootStructureErrors:
    """Tests for invalid root structure."""

    def test_empty_array(self, tmp_path):
        """Test error on empty array."""
        file_path = tmp_path / "empty.json"
        file_path.write_text(json.dumps([]))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "empty" in str(exc_info.value).lower()

    def test_empty_object_no_cards_key(self, tmp_path):
        """Test error on empty object without 'cards' key."""
        file_path = tmp_path / "empty_obj.json"
        file_path.write_text(json.dumps({}))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "cards" in str(exc_info.value).lower()

    def test_object_missing_cards_key(self, tmp_path):
        """Test error when object lacks 'cards' key."""
        data = {"metadata": {}, "decks": []}
        file_path = tmp_path / "no_cards.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "cards" in str(exc_info.value).lower()

    def test_cards_key_not_array(self, tmp_path):
        """Test error when 'cards' value is not an array."""
        data = {"cards": "not an array"}
        file_path = tmp_path / "cards_not_array.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "array" in str(exc_info.value).lower()

    def test_root_is_string(self, tmp_path):
        """Test error when root is a string."""
        file_path = tmp_path / "string_root.json"
        file_path.write_text(json.dumps("invalid"))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "Invalid root structure" in str(exc_info.value)

    def test_root_is_number(self, tmp_path):
        """Test error when root is a number."""
        file_path = tmp_path / "number_root.json"
        file_path.write_text(json.dumps(42))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "Invalid root structure" in str(exc_info.value)


# ============================================================================
# Card Field Validation Tests
# ============================================================================


class TestCardFieldValidation:
    """Tests for individual card field validation."""

    def test_card_missing_front_field(self, tmp_path):
        """Test error when card lacks 'front' field."""
        data = [{"back": "Answer"}]
        file_path = tmp_path / "no_front.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "front" in str(exc_info.value).lower()

    def test_card_missing_back_field(self, tmp_path):
        """Test error when card lacks 'back' field."""
        data = [{"front": "Question"}]
        file_path = tmp_path / "no_back.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "back" in str(exc_info.value).lower()

    def test_missing_field_in_later_card(self, tmp_path):
        """Test error message includes correct card index."""
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": "A2"},
            {"front": "Q3"},  # Missing 'back'
        ]
        file_path = tmp_path / "bad_card.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 2" in str(exc_info.value)


# ============================================================================
# Card Type Validation Tests
# ============================================================================


class TestCardTypeValidation:
    """Tests for card data type validation."""

    def test_card_is_string_not_object(self, tmp_path):
        """Test error when card is a string instead of object."""
        data = ["not an object"]
        file_path = tmp_path / "string_card.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "object" in str(exc_info.value).lower()

    def test_card_is_array_not_object(self, tmp_path):
        """Test error when card is an array instead of object."""
        data = [["Q", "A"]]
        file_path = tmp_path / "array_card.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "object" in str(exc_info.value).lower()

    def test_front_is_number_not_string(self, tmp_path):
        """Test error when 'front' is a number."""
        data = [{"front": 123, "back": "Answer"}]
        file_path = tmp_path / "number_front.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "front" in str(exc_info.value).lower()
        assert "string" in str(exc_info.value).lower()

    def test_back_is_null_not_string(self, tmp_path):
        """Test error when 'back' is null."""
        data = [{"front": "Question", "back": None}]
        file_path = tmp_path / "null_back.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "back" in str(exc_info.value).lower()
        assert "string" in str(exc_info.value).lower()

    def test_front_is_array(self, tmp_path):
        """Test error when 'front' is an array."""
        data = [{"front": ["Q1", "Q2"], "back": "Answer"}]
        file_path = tmp_path / "array_front.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "front" in str(exc_info.value).lower()


# ============================================================================
# Empty String Validation Tests
# ============================================================================


class TestEmptyStringValidation:
    """Tests for empty and whitespace-only string validation."""

    def test_front_is_empty_string(self, tmp_path):
        """Test error when 'front' is an empty string."""
        data = [{"front": "", "back": "Answer"}]
        file_path = tmp_path / "empty_front.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "front" in str(exc_info.value).lower()
        assert "empty" in str(exc_info.value).lower()

    def test_back_is_empty_string(self, tmp_path):
        """Test error when 'back' is an empty string."""
        data = [{"front": "Question", "back": ""}]
        file_path = tmp_path / "empty_back.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "back" in str(exc_info.value).lower()
        assert "empty" in str(exc_info.value).lower()

    def test_front_is_whitespace_only(self, tmp_path):
        """Test error when 'front' contains only whitespace."""
        data = [{"front": "   ", "back": "Answer"}]
        file_path = tmp_path / "whitespace_front.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "front" in str(exc_info.value).lower()
        assert "empty" in str(exc_info.value).lower()

    def test_back_is_whitespace_only(self, tmp_path):
        """Test error when 'back' contains only whitespace."""
        data = [{"front": "Question", "back": "\t\n"}]
        file_path = tmp_path / "whitespace_back.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 0" in str(exc_info.value)
        assert "back" in str(exc_info.value).lower()
        assert "empty" in str(exc_info.value).lower()


# ============================================================================
# Multiple Card Error Tests
# ============================================================================


class TestMultipleCardErrors:
    """Tests for errors occurring in multiple card scenarios."""

    def test_error_reports_first_bad_card_in_array(self, tmp_path):
        """Test that error identifies the first problematic card."""
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "", "back": "A2"},  # Error at index 1
            {"front": "Q3", "back": "A3"},
        ]
        file_path = tmp_path / "first_error.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        assert "index 1" in str(exc_info.value)

    def test_valid_cards_before_error(self, tmp_path):
        """Test loading stops at first error even if valid cards exist."""
        data = [
            {"front": "Q1", "back": "A1"},
            {"front": "Q2", "back": "A2"},
            {"front": "Q3"},  # Missing 'back' at index 2
            {"front": "Q4", "back": "A4"},
        ]
        file_path = tmp_path / "valid_then_error.json"
        file_path.write_text(json.dumps(data))

        with pytest.raises(FlashcardLoadError) as exc_info:
            load_flashcards(str(file_path))

        # Should report the error at index 2
        assert "index 2" in str(exc_info.value)


# ============================================================================
# Edge Cases
# ============================================================================


class TestEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_card_with_unicode_characters(self, tmp_path):
        """Test that unicode characters in front/back are accepted."""
        data = [
            {"front": "¿Cómo estás?", "back": "Bien, gracias"},
            {"front": "日本語", "back": "Japanese"},
            {"front": "🎉", "back": "Party"},
        ]
        file_path = tmp_path / "unicode.json"
        file_path.write_text(json.dumps(data, ensure_ascii=False))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 3
        assert cards[0]["front"] == "¿Cómo estás?"
        assert cards[2]["front"] == "🎉"

    def test_card_with_special_characters(self, tmp_path):
        """Test that special characters are accepted."""
        data = [
            {"front": "What is 2+2?", "back": "4"},
            {"front": 'What is "foo"?', "back": "A string"},
            {"front": "Line1\\nLine2", "back": "Backslash N"},
        ]
        file_path = tmp_path / "special_chars.json"
        file_path.write_text(json.dumps(data))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 3

    def test_card_with_long_text(self, tmp_path):
        """Test that very long front/back values are accepted."""
        long_text = "A" * 10000
        data = [{"front": long_text, "back": "Long answer"}]
        file_path = tmp_path / "long_text.json"
        file_path.write_text(json.dumps(data))

        cards = load_flashcards(str(file_path))

        assert len(cards) == 1
        assert cards[0]["front"] == long_text

    def test_card_with_nested_object_structure(self, tmp_path):
        """Test that extra keys in cards are preserved."""
        data = [
            {
                "front": "Q",
                "back": "A",
                "difficulty": "hard",
                "tags": ["tag1", "tag2"],
            }
        ]
        file_path = tmp_path / "extra_keys.json"
        file_path.write_text(json.dumps(data))

        cards = load_flashcards(str(file_path))

        # Only front and back are required; extra keys are allowed
        assert cards[0]["front"] == "Q"
        assert cards[0]["back"] == "A"
        assert cards[0]["difficulty"] == "hard"
class TestEncodingErrors:
    def test_invalid_utf8_encoding(self, tmp_path):
        file_path = tmp_path / "invalid_encoding.json"
        file_path.write_bytes(b"\xff\xfe\xfa")

        with pytest.raises(
            FlashcardLoadError,
            match="not valid UTF-8"
        ):
            load_flashcards(str(file_path))