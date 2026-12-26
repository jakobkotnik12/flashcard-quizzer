"""Factory for creating quiz mode instances.

Provides centralized instantiation of quiz mode strategies based on
user input, with validation and clear error messages.
"""

from typing import Dict, List, Type

from utils.quiz_engine import (
    AdaptiveMode,
    QuizMode,
    RandomMode,
    SequentialMode,
)


def create_quiz_mode(mode: str, cards: List[Dict[str, str]]) -> QuizMode:
    """Create a quiz mode based on the specified mode string.

    Args:
        mode: One of 'sequential', 'random', 'adaptive' (no-case).
        cards: List of flashcard dictionaries with 'front' and 'back'.

    Returns:
        A QuizMode instance of the requested type.

    Raises:
        ValueError: If mode is not recognized.

    Example:
        >>> cards = [{'front': 'Q1', 'back': 'A1'}]
        >>> seq_mode = create_quiz_mode('sequential', cards)
        >>> isinstance(seq_mode, SequentialMode)
        True
    """
    modes_map: Dict[str, Type[QuizMode]] = {
        "sequential": SequentialMode,
        "random": RandomMode,
        "adaptive": AdaptiveMode,
    }

    mode_lower = mode.lower()
    mode_class = modes_map.get(mode_lower)

    if not mode_class:
        valid_modes = ", ".join(modes_map.keys())
        raise ValueError(  # noqa: E501
            f"Invalid mode: '{mode}'. Must be one of: {valid_modes}"
        )

    return mode_class(cards)  # type: ignore
