"""Command-line interface for the Flashcard Quizzer.

This module provides the main entry point for running interactive
quiz sessions with flashcard decks in various modes (sequential,
random, or adaptive).
"""

import argparse
import sys
from typing import Any, Dict

from utils.file_handler import FlashcardLoadError, load_flashcards
from utils.quiz_engine import QuizMode
from utils.strategy_factory import create_quiz_mode


def compare_answers(user_answer: str, correct_answer: str) -> bool:
    """Compare user answer with correct answer (case-insensitive).

    Args:
        user_answer: User's typed answer.
        correct_answer: Correct answer from flashcard.

    Returns:
        True if answers match (case-insensitive, whitespace-trimmed).
    """
    return user_answer.strip().lower() == correct_answer.strip().lower()


def display_feedback(is_correct: bool, correct_answer: str = "") -> None:
    """Display colored feedback for user's answer.

    Args:
        is_correct: True if answer was correct, False otherwise.
        correct_answer: The correct answer (displayed if incorrect).
    """
    if is_correct:
        print("\033[92m✓ Correct!\033[0m")
    else:
        print("\033[91m✗ Incorrect.\033[0m")
        if correct_answer:
            print(f"  The correct answer is: {correct_answer}")


def display_statistics(  # noqa: E501
    results: Dict[str, Any],
    show_details: bool = False,
) -> None:
    """Display final quiz statistics.

    Args:
        results: Dictionary containing quiz results from
            QuizMode.get_results().
        show_details: If True, display detailed statistics including
            missed terms.
    """
    total = results["total"]
    accuracy = results["accuracy"]
    missed_terms = results["missed_terms"]

    print("\n" + "=" * 50)
    print("QUIZ COMPLETE!")
    print("=" * 50)
    print(f"Questions answered: {total}")
    print(f"Accuracy: {accuracy:.1f}%")

    if show_details and missed_terms:
        print("\nMissed Terms:")
        for i, term in enumerate(missed_terms, 1):
            print(f"  {i}. {term['front']}")
            print(f"     Answer: {term['back']}")


def run_quiz(mode: QuizMode) -> None:
    """Run an interactive quiz session.

    Args:
        mode: QuizMode instance (Sequential, Random, or Adaptive).
    """
    print("\nStarting quiz. Type 'exit' to quit.\n")

    while True:
        card = mode.get_next_card()
        if card is None:
            break

        # Display question
        print(f"Q: {card['front']}")
        try:
            user_answer = input("Your answer: ").strip()
        except EOFError:
            # Handle EOF (empty input)
            user_answer = ""

        # Check for exit command
        if user_answer.lower() == "exit":
            print("\nQuiz ended. Here are your results so far:")
            break

        # Compare answer
        is_correct = compare_answers(user_answer, card["back"])
        mode.process_answer(is_correct)
        display_feedback(is_correct, card["back"])
        print()


def main() -> None:
    """Main entry point for the Flashcard Quizzer CLI."""
    parser = argparse.ArgumentParser(
        description="Flashcard Quizzer - Interactive study tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py --mode sequential --file data/glossary.json\n"
            "  python main.py -m adaptive -f data/python_basics.json\n"
            "  python main.py -m random -f data/glossary.json --stats"
        ),
    )

    parser.add_argument(
        "-f",
        "--file",
        required=True,
        help="Path to the JSON flashcard file",
    )
    parser.add_argument(
        "-m",
        "--mode",
        required=True,
        choices=["sequential", "random", "adaptive"],
        help="Quiz mode: sequential, random, or adaptive",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Display detailed final statistics including missed " "terms",
    )

    args = parser.parse_args()

    try:
        # Load flashcards
        cards = load_flashcards(args.file)
        print(f"Loaded {len(cards)} flashcards from {args.file}")

        # Create quiz mode
        mode = create_quiz_mode(args.mode, cards)

        # Run quiz
        run_quiz(mode)

        # Display results
        results = mode.get_results()
        display_statistics(results, show_details=args.stats)

    except FlashcardLoadError as e:
        print(f"Error loading flashcards: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        print("\n\nQuiz interrupted.")
        sys.exit(0)


if __name__ == "__main__":
    main()
