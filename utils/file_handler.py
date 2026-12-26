"""Flashcard file loading and validation module.

This module handles loading and validating flashcard data from JSON files.
It supports two JSON formats:
  1. Array format: [{"front": "...", "back": "..."}, ...]
  2. Object format: {"cards": [{"front": "...", "back": "..."}, ...]}
"""

import json
from pathlib import Path
from typing import Any, Dict, List


class FlashcardLoadError(Exception):
    """Exception raised when flashcard loading or validation fails.

    Provides clear, user-friendly error messages with context about what
    went wrong and where (e.g., card index) to help users debug issues.
    """

    pass


def load_flashcards(filepath: str) -> List[Dict[str, Any]]:
    """Load and validate flashcards from a JSON file.

    Supports two JSON formats:
      - Array format: [{"front": "...", "back": "..."}, ...]
      - Object format: {"cards": [{"front": "...", "back": "..."}, ...]}

    Args:
        filepath: Path to the JSON file containing flashcards.

    Returns:
        A list of flashcard dictionaries, each with "front" and "back" keys.
        Both values are non-empty strings.

    Raises:
        FlashcardLoadError: If the file is missing, JSON is invalid,
            structure is invalid, or cards are malformed.

    Example:
        >>> cards = load_flashcards('data/glossary.json')
        >>> print(len(cards))
        10
        >>> print(cards[0])
        {'front': 'API', 'back': 'Application Programming Interface'}
    """
    # Step 1: Check if file exists
    path = Path(filepath)
    if not path.exists():
        raise FlashcardLoadError(f"File not found: '{filepath}'")

    if not path.is_file():
        raise FlashcardLoadError(f"Path is not a file: '{filepath}'")

    # Step 2: Load JSON
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise FlashcardLoadError(
            f"Invalid JSON syntax in '{filepath}': {e.msg}"
        ) from e
    except UnicodeDecodeError as e:
        raise FlashcardLoadError(
            f"File '{filepath}' is not valid UTF-8 encoded JSON."
        ) from e
    except IOError as e:
        raise FlashcardLoadError(
            f"Error reading file '{filepath}': {e}"
        ) from e
    # Step 3: Normalize to array format
    cards = _normalize_format(data)

    # Step 4: Validate empty deck
    if not cards:
        raise FlashcardLoadError("Deck is empty. No flashcards found.")

    # Step 5: Validate each card
    for index, card in enumerate(cards):
        _validate_card(card, index)

    return cards


def _normalize_format(data: Any) -> List[Any]:  # noqa: E501
    """Normalize JSON data to array format.

    Args:
        data: The parsed JSON data (should be array or object with
              'cards' key).

    Returns:
        A list of card dictionaries.

    Raises:
        FlashcardLoadError: If the root structure is invalid.
    """
    if isinstance(data, list):
        # Array format: [{"front": "...", "back": "..."}, ...]
        return data

    elif isinstance(data, dict):
        # Object format: {"cards": [...]}
        if "cards" not in data:
            raise FlashcardLoadError(
                "Invalid structure: expected 'cards' key in JSON object. "
                'Use format: {"cards": [...]}'
            )

        cards = data["cards"]
        if not isinstance(cards, list):
            raise FlashcardLoadError(
                "Invalid structure: 'cards' must be an array. "
                f"Got {type(cards).__name__} instead."
            )
        return cards

    else:
        raise FlashcardLoadError(
            f"Invalid root structure: expected array or object, "
            f"got {type(data).__name__}"
        )


def _validate_card(card: Any, index: int) -> None:
    """Validate a single flashcard.

    Args:
        card: The card object to validate.
        index: The card's index in the deck (for error messages).

    Raises:
        FlashcardLoadError: If the card is malformed.
    """
    # Check if card is a dictionary
    if not isinstance(card, dict):
        raise FlashcardLoadError(
            f"Card at index {index}: expected object (dict), "
            f"got {type(card).__name__}"
        )

    # Check if 'front' field exists
    if "front" not in card:
        raise FlashcardLoadError(
            f"Card at index {index}: missing required field 'front'"
        )

    # Check if 'back' field exists
    if "back" not in card:
        raise FlashcardLoadError(
            f"Card at index {index}: missing required field 'back'"
        )

    # Validate 'front' field
    front = card["front"]
    if not isinstance(front, str):
        raise FlashcardLoadError(
            f"Card at index {index}: 'front' must be a string, "
            f"got {type(front).__name__}"
        )

    if not front or front.strip() == "":
        raise FlashcardLoadError(  # noqa: E501
            f"Card at index {index}: 'front' cannot be empty"
        )

    # Validate 'back' field
    back = card["back"]
    if not isinstance(back, str):
        raise FlashcardLoadError(
            f"Card at index {index}: 'back' must be a string, "
            f"got {type(back).__name__}"
        )

    if not back or back.strip() == "":
        raise FlashcardLoadError(  # noqa: E501
            f"Card at index {index}: 'back' cannot be empty"
        )
