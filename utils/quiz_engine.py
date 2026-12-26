"""Quiz engine and strategy modes for the Flashcard Quizzer.

This module implements the Strategy Pattern with three quiz modes:
  - SequentialMode: presents cards in original order
  - RandomMode: presents cards in random order
  - AdaptiveMode: repeats incorrectly answered cards
"""

import random
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class QuizMode(ABC):
    """Abstract base class for quiz modes."""

    @abstractmethod
    def get_next_card(self) -> Optional[Dict[str, Any]]:
        """Get the next card to present.

        Returns:
            Dict with 'front' and 'back' keys, or None if session complete.
        """
        pass

    @abstractmethod
    def process_answer(self, is_correct: bool) -> None:
        """Process the user's answer (correct/incorrect).

        Args:
            is_correct: True if answer was correct, False otherwise.
        """
        pass

    @abstractmethod
    def get_results(self) -> Dict[str, Any]:
        """Return final statistics.

        Returns:
            Dictionary containing:
            - 'correct': int (number of questions answered correctly)
            - 'total': int (total number of questions presented)
            - 'accuracy': float (percentage, 0-100)
            - 'missed_terms': List[Dict] (cards answered incorrectly)
        """
        pass


class SequentialMode(QuizMode):
    """Quiz mode that presents cards in original order.

    Each card is presented exactly once. Session ends after all cards
    have been presented.
    """

    def __init__(self, cards: List[Dict[str, Any]]) -> None:
        """Initialize Sequential mode.

        Args:
            cards: List of flashcard dictionaries with 'front' and 'back'.
        """
        self.cards = cards
        self.current_index = 0
        self.correct_count = 0
        self.total_count = 0
        self.missed_terms: List[Dict[str, Any]] = []

    def get_next_card(self) -> Optional[Dict[str, Any]]:
        """Get the next card in sequence.

        Returns:
            Next card or None if all cards presented.
        """
        if self.current_index >= len(self.cards):
            return None
        card = self.cards[self.current_index]
        self.current_index += 1
        return card

    def process_answer(self, is_correct: bool) -> None:
        """Record the answer to the current card.

        Args:
            is_correct: True if answer was correct, False otherwise.
        """
        self.total_count += 1
        if is_correct:
            self.correct_count += 1
        else:
            # Add to missed terms if not already there
            card = self.cards[self.current_index - 1]
            if card not in self.missed_terms:
                self.missed_terms.append(card)

    def get_results(self) -> Dict[str, Any]:
        """Return final statistics.

        Returns:
            Dictionary with correct, total, accuracy, and missed_terms.
        """
        accuracy = (
            (self.correct_count / self.total_count * 100)
            if self.total_count > 0
            else 0.0
        )
        return {
            "correct": self.correct_count,
            "total": self.total_count,
            "accuracy": accuracy,
            "missed_terms": self.missed_terms,
        }


class RandomMode(QuizMode):
    """Quiz mode that presents cards in random order.

    Cards are shuffled once at initialization. Each card is presented
    exactly once. Session ends after all cards have been presented.
    """

    def __init__(self, cards: List[Dict[str, Any]]) -> None:
        """Initialize Random mode.

        Args:
            cards: List of flashcard dictionaries with 'front' and 'back'.
        """
        self.cards = cards.copy()  # Don't modify original
        random.shuffle(self.cards)
        self.current_index = 0
        self.correct_count = 0
        self.total_count = 0
        self.missed_terms: List[Dict[str, Any]] = []

    def get_next_card(self) -> Optional[Dict[str, Any]]:
        """Get the next card in shuffled order.

        Returns:
            Next card or None if all cards presented.
        """
        if self.current_index >= len(self.cards):
            return None
        card = self.cards[self.current_index]
        self.current_index += 1
        return card

    def process_answer(self, is_correct: bool) -> None:
        """Record the answer to the current card.

        Args:
            is_correct: True if answer was correct, False otherwise.
        """
        self.total_count += 1
        if is_correct:
            self.correct_count += 1
        else:
            # Add to missed terms if not already there
            card = self.cards[self.current_index - 1]
            if card not in self.missed_terms:
                self.missed_terms.append(card)

    def get_results(self) -> Dict[str, Any]:
        """Return final statistics.

        Returns:
            Dictionary with correct, total, accuracy, and missed_terms.
        """
        accuracy = (
            (self.correct_count / self.total_count * 100)
            if self.total_count > 0
            else 0.0
        )
        return {
            "correct": self.correct_count,
            "total": self.total_count,
            "accuracy": accuracy,
            "missed_terms": self.missed_terms,
        }


class AdaptiveMode(QuizMode):
    """Quiz mode that repeats incorrectly answered cards.

    Initial pass: shuffled presentation of all cards.
    Review phase: incorrectly answered cards are repeated until correct.
    Session ends when all cards have been answered correctly at least once.
    """

    def __init__(self, cards: List[Dict[str, Any]]) -> None:
        """Initialize Adaptive mode.

        Args:
            cards: List of flashcard dictionaries with 'front' and 'back'.
        """
        self.original_cards = cards
        self.shuffled_cards = cards.copy()
        random.shuffle(self.shuffled_cards)
        self.current_queue = self.shuffled_cards.copy()
        self.current_index = 0
        self.correct_count = 0
        self.total_count = 0
        self.incorrect_indices: set[int] = set()  # Indices in original
        self.missed_terms: List[Dict[str, Any]] = []
        # Indices answered correctly
        self._answered_correctly: set[int] = set()

    def _card_to_index(self, card: Dict[str, Any]) -> Optional[int]:
        """Get the index of a card in the original cards list.

        Args:
            card: The card to find.

        Returns:
            Index of the card or None if not found.
        """
        for i, c in enumerate(self.original_cards):
            if c is card:
                return i
        return None

    def get_next_card(self) -> Optional[Dict[str, Any]]:
        """Get the next card to present.

        Returns:
            Next card or None if session complete (all answered correctly).
        """
        # Check if current queue is exhausted
        if self.current_index >= len(self.current_queue):
            # Check if any cards still need correction
            if self.incorrect_indices:
                # Start new review phase with incorrect cards
                incorrect_cards = [
                    self.original_cards[i] for i in self.incorrect_indices
                ]
                self.current_queue = incorrect_cards.copy()
                self.current_index = 0
                self.incorrect_indices.clear()

                if self.current_index < len(self.current_queue):
                    card = self.current_queue[self.current_index]
                    self.current_index += 1
                    return card
            else:
                # Session complete
                return None

        card = self.current_queue[self.current_index]
        self.current_index += 1
        return card

    def process_answer(self, is_correct: bool) -> None:
        """Record the answer to the current card.

        Args:
            is_correct: True if answer was correct, False otherwise.
        """
        self.total_count += 1
        card = self.current_queue[self.current_index - 1]
        card_index = self._card_to_index(card)

        if is_correct:
            self.correct_count += 1
            if card_index is not None:
                self._answered_correctly.add(card_index)
                # Remove from incorrect set if present
                self.incorrect_indices.discard(card_index)
        else:
            if card_index is not None:
                self.incorrect_indices.add(card_index)
                # Add to missed_terms if not already there
                if card not in self.missed_terms:
                    self.missed_terms.append(card)

    def get_results(self) -> Dict[str, Any]:
        """Return final statistics.

        Returns:
            Dictionary with correct, total, accuracy, and missed_terms.
        """
        accuracy = (
            (self.correct_count / self.total_count * 100)
            if self.total_count > 0
            else 0.0
        )
        return {
            "correct": self.correct_count,
            "total": self.total_count,
            "accuracy": accuracy,
            "missed_terms": self.missed_terms,
        }
