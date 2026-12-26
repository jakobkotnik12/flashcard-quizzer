"""Tests for quiz modes and factory.

Comprehensive test suite for the Strategy Pattern implementation,
including Sequential, Random, and Adaptive modes, plus factory tests.
"""

import pytest

from utils.quiz_engine import AdaptiveMode, RandomMode, SequentialMode
from utils.strategy_factory import create_quiz_mode

# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def sample_cards():
    """Sample flashcard deck."""
    return [
        {"front": "Q1", "back": "A1"},
        {"front": "Q2", "back": "A2"},
        {"front": "Q3", "back": "A3"},
    ]


@pytest.fixture
def single_card():
    """Single card deck."""
    return [{"front": "Only Q", "back": "Only A"}]


@pytest.fixture
def large_deck():
    """Larger deck for testing."""
    return [{"front": f"Q{i}", "back": f"A{i}"} for i in range(10)]


# ============================================================================
# Sequential Mode Tests
# ============================================================================


class TestSequentialMode:
    """Tests for SequentialMode."""

    def test_sequential_cards_in_order(self, sample_cards):
        """Test that cards are presented in original order."""
        mode = SequentialMode(sample_cards)

        card1 = mode.get_next_card()
        card2 = mode.get_next_card()
        card3 = mode.get_next_card()

        assert card1["front"] == "Q1"
        assert card2["front"] == "Q2"
        assert card3["front"] == "Q3"

    def test_sequential_session_ends(self, sample_cards):
        """Test that session ends after all cards presented."""
        mode = SequentialMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()

        next_card = mode.get_next_card()
        assert next_card is None

    def test_sequential_all_correct(self, sample_cards):
        """Test statistics when all answers are correct."""
        mode = SequentialMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(True)

        results = mode.get_results()

        assert results["correct"] == 3
        assert results["total"] == 3
        assert results["accuracy"] == 100.0
        assert results["missed_terms"] == []

    def test_sequential_all_incorrect(self, sample_cards):
        """Test statistics when all answers are incorrect."""
        mode = SequentialMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(False)

        results = mode.get_results()

        assert results["correct"] == 0
        assert results["total"] == 3
        assert results["accuracy"] == 0.0
        assert len(results["missed_terms"]) == 3

    def test_sequential_mixed_answers(self, sample_cards):
        """Test statistics with mixed correct/incorrect answers."""
        mode = SequentialMode(sample_cards)

        mode.get_next_card()
        mode.process_answer(True)
        mode.get_next_card()
        mode.process_answer(False)
        mode.get_next_card()
        mode.process_answer(True)

        results = mode.get_results()

        assert results["correct"] == 2
        assert results["total"] == 3
        assert results["accuracy"] == pytest.approx(66.666, rel=0.01)
        assert len(results["missed_terms"]) == 1
        assert results["missed_terms"][0]["front"] == "Q2"

    def test_sequential_no_answers_accuracy_zero(self, sample_cards):
        """Test accuracy is 0 when no answers submitted."""
        mode = SequentialMode(sample_cards)
        results = mode.get_results()

        assert results["accuracy"] == 0.0
        assert results["total"] == 0

    def test_sequential_missed_terms_no_duplicates(self, sample_cards):
        """Test that missed terms are not duplicated."""
        mode = SequentialMode(sample_cards)

        mode.get_next_card()
        mode.process_answer(False)
        mode.get_next_card()
        mode.process_answer(True)
        mode.get_next_card()
        mode.process_answer(False)

        results = mode.get_results()

        assert len(results["missed_terms"]) == 2
        assert results["missed_terms"][0]["front"] == "Q1"
        assert results["missed_terms"][1]["front"] == "Q3"

    def test_sequential_single_card(self, single_card):
        """Test sequential mode with single card."""
        mode = SequentialMode(single_card)

        card = mode.get_next_card()
        mode.process_answer(True)
        next_card = mode.get_next_card()

        assert card is not None
        assert next_card is None
        assert mode.get_results()["total"] == 1


# ============================================================================
# Random Mode Tests
# ============================================================================


class TestRandomMode:
    """Tests for RandomMode."""

    def test_random_all_cards_presented(self, sample_cards):
        """Test that all cards are presented exactly once."""
        mode = RandomMode(sample_cards)

        cards_presented = []
        for _ in range(3):
            card = mode.get_next_card()
            if card:
                cards_presented.append(card["front"])

        assert len(cards_presented) == 3
        assert set(cards_presented) == {"Q1", "Q2", "Q3"}

    def test_random_session_ends(self, sample_cards):
        """Test that session ends after all cards."""
        mode = RandomMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()

        next_card = mode.get_next_card()
        assert next_card is None

    def test_random_all_correct(self, sample_cards):
        """Test statistics when all answers are correct."""
        mode = RandomMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(True)

        results = mode.get_results()

        assert results["correct"] == 3
        assert results["total"] == 3
        assert results["accuracy"] == 100.0
        assert results["missed_terms"] == []

    def test_random_all_incorrect(self, sample_cards):
        """Test statistics when all answers are incorrect."""
        mode = RandomMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(False)

        results = mode.get_results()

        assert results["correct"] == 0
        assert results["total"] == 3
        assert results["accuracy"] == 0.0
        assert len(results["missed_terms"]) == 3

    def test_random_mixed_answers(self, sample_cards):
        """Test statistics with mixed correct/incorrect answers."""
        mode = RandomMode(sample_cards)

        mode.get_next_card()
        mode.process_answer(True)
        mode.get_next_card()
        mode.process_answer(False)
        mode.get_next_card()
        mode.process_answer(True)

        results = mode.get_results()

        assert results["correct"] == 2
        assert results["total"] == 3
        assert results["accuracy"] == pytest.approx(66.666, rel=0.01)
        assert len(results["missed_terms"]) == 1

    def test_random_does_not_modify_original(self, sample_cards):
        """Test that original cards list is not modified."""
        original_order = [card["front"] for card in sample_cards]

        RandomMode(sample_cards)

        current_order = [card["front"] for card in sample_cards]
        assert current_order == original_order


# ============================================================================
# Adaptive Mode Tests
# ============================================================================


class TestAdaptiveMode:
    """Tests for AdaptiveMode."""

    def test_adaptive_initial_presentation(self, sample_cards):
        """Test initial presentation covers all cards."""
        mode = AdaptiveMode(sample_cards)

        cards_presented = set()
        for _ in range(3):
            card = mode.get_next_card()
            if card:
                cards_presented.add(card["front"])

        assert len(cards_presented) == 3
        assert cards_presented == {"Q1", "Q2", "Q3"}

    def test_adaptive_all_correct_first_pass(self, sample_cards):
        """Test session ends after all correct on first pass."""
        mode = AdaptiveMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(True)

        next_card = mode.get_next_card()
        assert next_card is None

        results = mode.get_results()
        assert results["correct"] == 3
        assert results["total"] == 3
        assert results["missed_terms"] == []

    def test_adaptive_repeats_incorrect_cards(self, sample_cards):
        """Test that incorrect cards are repeated."""
        mode = AdaptiveMode(sample_cards)

        incorrect_card = None

        # First pass: answer 2 correct, 1 incorrect
        mode.get_next_card()
        mode.process_answer(True)
        card2 = mode.get_next_card()
        mode.process_answer(False)
        incorrect_card = card2
        mode.get_next_card()
        mode.process_answer(True)

        # Next call should start review phase with the incorrect card
        review_card = mode.get_next_card()
        assert review_card is not None
        assert review_card == incorrect_card

    def test_adaptive_until_all_correct(self, sample_cards):
        """Test session continues until all cards answered correctly."""
        mode = AdaptiveMode(sample_cards)

        # First pass: all incorrect
        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(False)

        # Review phase 1: answer all correctly
        for _ in range(3):
            card = mode.get_next_card()
            assert card is not None
            mode.process_answer(True)

        # Session should end
        assert mode.get_next_card() is None

    def test_adaptive_multiple_review_phases(self, sample_cards):
        """Test multiple review phases before success."""
        mode = AdaptiveMode(sample_cards)

        # First pass: Q1 correct, Q2 incorrect, Q3 correct
        mode.get_next_card()
        mode.process_answer(True)
        mode.get_next_card()
        mode.process_answer(False)
        mode.get_next_card()
        mode.process_answer(True)

        # Review 1: Q2 incorrect again
        mode.get_next_card()
        mode.process_answer(False)

        # Review 2: Q2 correct
        mode.get_next_card()
        mode.process_answer(True)

        # Session ends
        assert mode.get_next_card() is None

    def test_adaptive_statistics_count_repetitions(self, sample_cards):
        """Test that statistics count repeated presentations."""
        mode = AdaptiveMode(sample_cards)

        # First pass: 3 questions
        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(True)

        results = mode.get_results()

        assert results["total"] == 3  # All presented once, all correct

        # Reset and test with one incorrect
        mode2 = AdaptiveMode(sample_cards)

        # First pass: 3 questions (1 correct, 1 incorrect, 1 correct)
        mode2.get_next_card()
        mode2.process_answer(True)
        mode2.get_next_card()
        mode2.process_answer(False)
        mode2.get_next_card()
        mode2.process_answer(True)

        # Review pass: 1 question (1 correct)
        mode2.get_next_card()
        mode2.process_answer(True)

        results2 = mode2.get_results()

        assert results2["total"] == 4  # 3 initial + 1 review
        assert results2["correct"] == 3  # 2 from initial + 1 from review

    def test_adaptive_accuracy_with_repetitions(self, sample_cards):
        """Test accuracy calculation with repeated cards."""
        mode = AdaptiveMode(sample_cards)

        # First pass: Q1 incorrect, Q2 correct, Q3 correct
        mode.get_next_card()
        mode.process_answer(False)
        mode.get_next_card()
        mode.process_answer(True)
        mode.get_next_card()
        mode.process_answer(True)

        # Review: Q1 correct
        mode.get_next_card()
        mode.process_answer(True)

        results = mode.get_results()

        # 4 total questions, 3 correct
        assert results["total"] == 4
        assert results["correct"] == 3
        assert results["accuracy"] == 75.0

    def test_adaptive_missed_terms(self, sample_cards):
        """Test that missed terms list is accurate."""
        mode = AdaptiveMode(sample_cards)

        incorrect_cards = []

        # First pass: answer 3 cards, 2 incorrect and 1 correct
        card1 = mode.get_next_card()
        mode.process_answer(False)
        incorrect_cards.append(card1)

        mode.get_next_card()
        mode.process_answer(True)

        card3 = mode.get_next_card()
        mode.process_answer(False)
        incorrect_cards.append(card3)

        # Review: both correct
        for _ in range(2):
            mode.get_next_card()
            mode.process_answer(True)

        results = mode.get_results()

        assert len(results["missed_terms"]) == 2
        missed_fronts = {term["front"] for term in results["missed_terms"]}
        incorrect_fronts = {card["front"] for card in incorrect_cards}
        assert missed_fronts == incorrect_fronts

    def test_adaptive_no_missed_terms_all_correct(self, sample_cards):
        """Test no missed terms when all correct on first pass."""
        mode = AdaptiveMode(sample_cards)

        for _ in range(3):
            mode.get_next_card()
            mode.process_answer(True)

        results = mode.get_results()

        assert results["missed_terms"] == []

    def test_adaptive_single_card(self, single_card):
        """Test adaptive mode with single card."""
        mode = AdaptiveMode(single_card)

        mode.get_next_card()
        mode.process_answer(True)

        assert mode.get_next_card() is None

    def test_adaptive_no_answers_accuracy_zero(self, sample_cards):
        """Test accuracy is 0 when no answers submitted."""
        mode = AdaptiveMode(sample_cards)
        results = mode.get_results()

        assert results["accuracy"] == 0.0
        assert results["total"] == 0


# ============================================================================
# Factory Tests
# ============================================================================


class TestQuizModeFactory:
    """Tests for quiz mode factory."""

    def test_factory_sequential(self, sample_cards):
        """Test factory creates SequentialMode."""
        mode = create_quiz_mode("sequential", sample_cards)
        assert isinstance(mode, SequentialMode)

    def test_factory_random(self, sample_cards):
        """Test factory creates RandomMode."""
        mode = create_quiz_mode("random", sample_cards)
        assert isinstance(mode, RandomMode)

    def test_factory_adaptive(self, sample_cards):
        """Test factory creates AdaptiveMode."""
        mode = create_quiz_mode("adaptive", sample_cards)
        assert isinstance(mode, AdaptiveMode)

    def test_factory_case_insensitive(self, sample_cards):
        """Test factory handles case-insensitive mode strings."""
        mode1 = create_quiz_mode("SEQUENTIAL", sample_cards)
        mode2 = create_quiz_mode("Random", sample_cards)
        mode3 = create_quiz_mode("aDaPtIvE", sample_cards)

        assert isinstance(mode1, SequentialMode)
        assert isinstance(mode2, RandomMode)
        assert isinstance(mode3, AdaptiveMode)

    def test_factory_invalid_mode(self, sample_cards):
        """Test factory raises ValueError for invalid mode."""
        with pytest.raises(ValueError) as exc_info:
            create_quiz_mode("invalid", sample_cards)

        assert "Invalid mode" in str(exc_info.value)
        assert "sequential" in str(exc_info.value)
        assert "random" in str(exc_info.value)
        assert "adaptive" in str(exc_info.value)

    def test_factory_empty_string_mode(self, sample_cards):
        """Test factory raises ValueError for empty mode string."""
        with pytest.raises(ValueError) as exc_info:
            create_quiz_mode("", sample_cards)

        assert "Invalid mode" in str(exc_info.value)


# ============================================================================
# Original Cards Preservation Tests
# ============================================================================


class TestCardsPreservation:
    """Tests to ensure original cards list is not modified."""

    def test_sequential_does_not_modify_original(self, sample_cards):
        """Test Sequential mode doesn't modify original cards."""
        original_id = id(sample_cards)
        original_order = [card["front"] for card in sample_cards]

        SequentialMode(sample_cards)

        assert id(sample_cards) == original_id
        assert [card["front"] for card in sample_cards] == original_order

    def test_random_does_not_modify_original(self, sample_cards):
        """Test Random mode doesn't modify original cards."""
        original_order = [card["front"] for card in sample_cards]

        RandomMode(sample_cards)

        assert [card["front"] for card in sample_cards] == original_order

    def test_adaptive_does_not_modify_original(self, sample_cards):
        """Test Adaptive mode doesn't modify original cards."""
        original_order = [card["front"] for card in sample_cards]

        AdaptiveMode(sample_cards)

        assert [card["front"] for card in sample_cards] == original_order

    def test_factory_does_not_modify_original(self, sample_cards):
        """Test factory doesn't modify original cards."""
        original_order = [card["front"] for card in sample_cards]

        create_quiz_mode("sequential", sample_cards)
        create_quiz_mode("random", sample_cards)
        create_quiz_mode("adaptive", sample_cards)

        assert [card["front"] for card in sample_cards] == original_order
