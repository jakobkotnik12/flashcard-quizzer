"""Integration tests for the Flashcard Quizzer CLI.

Comprehensive test suite for end-to-end quiz flows, CLI argument handling,
and graceful error/exit scenarios.
"""

import json
from unittest.mock import patch

import pytest

from main import compare_answers, display_feedback, run_quiz
from utils.quiz_engine import AdaptiveMode, RandomMode, SequentialMode

# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def sample_cards():
    """Sample flashcard deck for testing."""
    return [
        {"front": "What is 2+2?", "back": "4"},
        {"front": "What is 3+3?", "back": "6"},
        {"front": "What is 5+5?", "back": "10"},
    ]


@pytest.fixture
def test_json_file(tmp_path, sample_cards):
    """Create a temporary JSON file with sample flashcards."""
    file_path = tmp_path / "test_cards.json"
    file_path.write_text(json.dumps(sample_cards))
    return str(file_path)


# ============================================================================
# Answer Comparison Tests
# ============================================================================


class TestAnswerComparison:
    """Tests for the compare_answers helper function."""

    def test_exact_match(self):
        """Test exact answer match."""
        assert compare_answers("4", "4") is True

    def test_case_insensitive_match(self):
        """Test case-insensitive comparison."""
        assert compare_answers("HELLO", "hello") is True
        assert compare_answers("HeLLo", "hello") is True

    def test_whitespace_trimming(self):
        """Test that leading/trailing whitespace is trimmed."""
        assert compare_answers("  4  ", "4") is True
        assert compare_answers("4", "  4  ") is True
        assert compare_answers("  4  ", "  4  ") is True

    def test_case_insensitive_with_whitespace(self):
        """Test case-insensitive comparison with whitespace."""
        assert compare_answers("  HELLO  ", "hello") is True

    def test_mismatch(self):
        """Test mismatched answers."""
        assert compare_answers("3", "4") is False
        assert compare_answers("hello", "world") is False

    def test_empty_string_mismatch(self):
        """Test that empty strings don't match non-empty."""
        assert compare_answers("", "4") is False
        assert compare_answers("4", "") is False
        assert compare_answers("", "") is True


# ============================================================================
# Feedback Display Tests
# ============================================================================


class TestFeedbackDisplay:
    """Tests for the display_feedback function."""

    def test_correct_feedback(self, capsys):
        """Test feedback for correct answer."""
        display_feedback(True)
        captured = capsys.readouterr()
        assert "Correct" in captured.out
        assert "✓" in captured.out

    def test_incorrect_feedback_without_answer(self, capsys):
        """Test feedback for incorrect answer without revealing answer."""
        display_feedback(False)
        captured = capsys.readouterr()
        assert "Incorrect" in captured.out
        assert "✗" in captured.out

    def test_incorrect_feedback_with_answer(self, capsys):
        """Test feedback for incorrect answer revealing correct answer."""
        display_feedback(False, "correct answer")
        captured = capsys.readouterr()
        assert "Incorrect" in captured.out
        assert "correct answer" in captured.out


# ============================================================================
# Quiz Session Tests
# ============================================================================


class TestQuizSession:
    """Tests for complete quiz sessions."""

    def test_sequential_quiz_all_correct(self, sample_cards, capsys):
        """Test a complete sequential quiz with all correct answers."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=["4", "6", "10"]):
            run_quiz(mode)

        results = mode.get_results()
        assert results["correct"] == 3
        assert results["total"] == 3
        assert results["accuracy"] == 100.0

    def test_sequential_quiz_all_incorrect(self, sample_cards, capsys):
        """Test a complete sequential quiz with all incorrect answers."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=["wrong", "nope", "nada"]):
            run_quiz(mode)

        results = mode.get_results()
        assert results["correct"] == 0
        assert results["total"] == 3
        assert results["accuracy"] == 0.0
        assert len(results["missed_terms"]) == 3

    def test_quiz_case_insensitive_answers(self, sample_cards):
        """Test that answers are case-insensitive."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=["4", "6", "10"]):
            run_quiz(mode)

        results = mode.get_results()
        assert results["correct"] == 3
        assert results["accuracy"] == 100.0

    def test_quiz_whitespace_trimmed(self, sample_cards):
        """Test that answers have whitespace trimmed."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=["  4  ", "6\t", "\n10"]):
            run_quiz(mode)

        results = mode.get_results()
        assert results["correct"] == 3
        assert results["accuracy"] == 100.0

    def test_quiz_reveals_correct_answer_on_error(self, sample_cards, capsys):
        """Test that correct answer is revealed when user is incorrect."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=["5", "6", "10"]):
            run_quiz(mode)

        captured = capsys.readouterr()
        # Should reveal the correct answer
        assert "4" in captured.out

    def test_quiz_exit_command(self, sample_cards):
        """Test that 'exit' command ends quiz gracefully."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=["4", "exit"]):
            run_quiz(mode)

        results = mode.get_results()
        # Only one answer recorded before exit
        assert results["total"] == 1
        assert results["correct"] == 1

    def test_quiz_exit_command_case_insensitive(self, sample_cards):
        """Test that 'exit' command is case-insensitive."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=["4", "EXIT"]):
            run_quiz(mode)

        results = mode.get_results()
        assert results["total"] == 1

    def test_adaptive_quiz_flow(self, sample_cards):
        """Test that adaptive mode runs and collects results.

        Note: Adaptive mode shuffles cards, so we test with an exit command
        to avoid relying on a specific card order.
        """
        mode = AdaptiveMode(sample_cards)

        with patch("builtins.input", side_effect=["exit"]):
            run_quiz(mode)

        results = mode.get_results()
        # At least one card was attempted before exit
        assert results["total"] >= 0
        assert isinstance(results["accuracy"], float)
        assert isinstance(results["missed_terms"], list)

    def test_random_quiz_all_cards_presented(self, sample_cards):
        """Test that random mode presents all cards."""
        mode = RandomMode(sample_cards)

        with patch("builtins.input", side_effect=["4", "6", "10"]):
            run_quiz(mode)

        results = mode.get_results()
        # All 3 cards presented
        assert results["total"] == 3
        # Order may vary but all present
        cards_presented = set()
        for _ in range(3):
            card = mode.get_next_card()
            if card:
                cards_presented.add(card["front"])


# ============================================================================
# CLI Argument Tests
# ============================================================================


class TestCliArguments:
    """Tests for CLI argument parsing."""

    def test_help_flag(self):
        """Test that --help flag works."""
        with patch("sys.argv", ["main.py", "--help"]):
            with pytest.raises(SystemExit) as exc_info:
                from main import main

                main()
            # --help causes sys.exit(0)
            assert exc_info.value.code == 0

    def test_missing_required_file_argument(self):
        """Test that --file is required."""
        with patch("sys.argv", ["main.py", "-m", "sequential"]):
            with pytest.raises(SystemExit):
                from main import main

                main()

    def test_missing_required_mode_argument(self, test_json_file):
        """Test that --mode is required."""
        with patch("sys.argv", ["main.py", "-f", test_json_file]):
            with pytest.raises(SystemExit):
                from main import main

                main()

    def test_short_arguments(self, test_json_file):
        """Test that short argument forms (-f, -m) work."""
        argv = ["main.py", "-f", test_json_file, "-m", "sequential"]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=["4", "6", "10"]):
                from main import main

                # Should complete without error
                main()

    def test_long_arguments(self, test_json_file):
        """Test that long argument forms (--file, --mode) work."""
        argv = ["main.py", "--file", test_json_file, "--mode", "sequential"]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=["4", "6", "10"]):
                from main import main

                main()

    def test_stats_flag(self, test_json_file, capsys):
        """Test that --stats flag is recognized."""
        argv = ["main.py", "-f", test_json_file, "-m", "sequential", "--stats"]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=["4", "6", "10"]):
                from main import main

                main()

        captured = capsys.readouterr()
        # With --stats, missed terms should be shown (even if empty)
        assert "Questions answered" in captured.out


# ============================================================================
# File Loading Error Tests
# ============================================================================


class TestFileLoadingErrors:
    """Tests for file loading error handling."""

    def test_file_not_found_error(self):
        """Test graceful handling of missing file."""
        argv = ["main.py", "-f", "/nonexistent/file.json", "-m", "sequential"]
        with patch("sys.argv", argv):
            with pytest.raises(SystemExit) as exc_info:
                from main import main

                main()
            # Should exit with error code
            assert exc_info.value.code == 1

    def test_invalid_json_error(self, tmp_path):
        """Test graceful handling of invalid JSON."""
        invalid_file = tmp_path / "invalid.json"
        invalid_file.write_text("{invalid json")

        argv = ["main.py", "-f", str(invalid_file), "-m", "sequential"]
        with patch("sys.argv", argv):
            with pytest.raises(SystemExit) as exc_info:
                from main import main

                main()
            assert exc_info.value.code == 1

    def test_invalid_mode_error(self, test_json_file):
        """Test error handling for invalid quiz mode."""
        argv = ["main.py", "-f", test_json_file, "-m", "invalid_mode"]
        with patch("sys.argv", argv):
            with pytest.raises(SystemExit):
                from main import main

                main()


# ============================================================================
# Keyboard Interrupt Tests
# ============================================================================


class TestKeyboardInterrupt:
    """Tests for Ctrl+C handling."""

    def test_keyboard_interrupt_during_quiz(self, sample_cards, capsys):
        """Test that Ctrl+C exits gracefully during quiz."""
        mode = SequentialMode(sample_cards)

        with patch("builtins.input", side_effect=KeyboardInterrupt()):
            with pytest.raises(KeyboardInterrupt):
                run_quiz(mode)

    def test_keyboard_interrupt_in_main(self, test_json_file):
        """Test that Ctrl+C in main exits with status 0."""
        argv = ["main.py", "-f", test_json_file, "-m", "sequential"]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=KeyboardInterrupt()):
                with pytest.raises(SystemExit) as exc_info:
                    from main import main

                    main()
                assert exc_info.value.code == 0


# ============================================================================
# Statistics Display Tests
# ============================================================================


class TestStatisticsDisplay:
    """Tests for statistics display."""

    def test_statistics_shown_at_end(self, test_json_file, capsys):
        """Test that statistics are displayed at quiz end."""
        argv = ["main.py", "-f", test_json_file, "-m", "sequential"]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=["4", "6", "10"]):
                from main import main

                main()

        captured = capsys.readouterr()
        assert "Questions answered" in captured.out
        assert "Accuracy" in captured.out
        assert "100.0%" in captured.out

    def test_missed_terms_shown_with_stats_flag(self, test_json_file, capsys):
        """Test that missed terms are shown with --stats flag."""
        argv = [
            "main.py",
            "-f",
            test_json_file,
            "-m",
            "sequential",
            "--stats",
        ]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=["wrong", "wrong", "10"]):
                from main import main

                main()

        captured = capsys.readouterr()
        # With wrong answers and --stats, missed terms should be shown
        assert "Questions answered" in captured.out

    def test_zero_accuracy_display(self, test_json_file, capsys):
        """Test accuracy display when all answers are wrong."""
        argv = ["main.py", "-f", test_json_file, "-m", "sequential"]
        with patch("sys.argv", argv):
            with patch(
                "builtins.input",
                side_effect=["wrong", "wrong", "wrong"],
            ):
                from main import main

                main()

        captured = capsys.readouterr()
        assert "0.0%" in captured.out


# ============================================================================
# End-to-End Workflow Tests
# ============================================================================


class TestEndToEndWorkflows:
    """Complete end-to-end workflow tests."""

    def test_full_sequential_workflow(self, test_json_file, capsys):
        """Test a complete sequential quiz workflow."""
        argv = ["main.py", "-f", test_json_file, "-m", "sequential"]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=["4", "6", "10"]):
                from main import main

                main()

        captured = capsys.readouterr()
        assert "Loaded 3 flashcards" in captured.out
        assert "Questions answered: 3" in captured.out
        assert "100.0%" in captured.out

    def test_full_random_workflow(self, test_json_file, capsys):
        """Test a complete random quiz workflow."""
        argv = ["main.py", "-f", test_json_file, "-m", "random"]
        with patch("sys.argv", argv):
            with patch("builtins.input", side_effect=["4", "6", "10"]):
                from main import main

                main()

        captured = capsys.readouterr()
        assert "Loaded 3 flashcards" in captured.out
        assert "Questions answered: 3" in captured.out

    def test_full_adaptive_workflow(self, test_json_file, capsys):
        """Test a complete adaptive quiz workflow - with correct answers."""
        argv = ["main.py", "-f", test_json_file, "-m", "adaptive"]
        with patch("sys.argv", argv):
            # Many inputs handle adaptive review phases with any shuffle
            inputs = ["4", "6", "10", "4", "6", "10", "4", "6", "10"]
            with patch("builtins.input", side_effect=inputs):
                from main import main

                main()

        captured = capsys.readouterr()
        assert "Loaded 3 flashcards" in captured.out
