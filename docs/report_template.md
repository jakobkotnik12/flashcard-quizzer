# AI-Assisted Development Project Report

**Student Name:** Jakob Kotnik Lopez  
**Project Title:** The Flashcard Quizzer  
**Date:** December 26, 2026

## Executive Summary

The Flashcard Quizzer is a Python command-line application designed to make studying with flashcards flexible and accessible. It loads flashcard decks from JSON files and provides three learning modes: sequential, random, and adaptive. The project was developed as an exercise in software engineering, object-oriented programming, design patterns, automated testing, and AI-assisted development.

Claude Code was used primarily for architecture analysis and initial code generation, while ChatGPT supported code review and technical problem-solving. The developer reviewed the generated implementations, made targeted manual improvements, and validated the application through automated tests and code quality tools.

The completed application has 104 passing tests and 96% application code coverage. It implements the Strategy and Factory design patterns and satisfies the main functional requirements of the project.

## 1. Project Overview

### Problem Statement

Flashcards are a useful way to learn and memorize information. However, an effective study tool should offer different ways to review material and provide feedback on learning progress. The objective of this project was to develop a lightweight application that allows users to study collections of flashcards directly from a terminal, without requiring an internet connection or a graphical interface.

### Solution

The Flashcard Quizzer provides an interactive study experience through three modes:

- **Sequential:** presents cards in their original order, once per session.
- **Random:** presents all cards in a shuffled order, once per session.
- **Adaptive:** initially shuffles the cards and repeats incorrectly answered cards until they are answered correctly.

The application also validates input files, compares answers without distinguishing between uppercase and lowercase letters, provides immediate feedback, reveals correct answers after mistakes, and displays session statistics.

## 2. Architecture and Implementation

The application follows a separation-of-concerns approach, dividing responsibilities between three main components.

### Data Layer: `utils/file_handler.py`

The data layer is responsible for reading and validating JSON flashcard decks. It supports two formats: a direct array of flashcards and an object containing a `cards` array.

Each card must contain non-empty string values for `front` and `back`. The loader also handles missing files, invalid JSON syntax, incorrect structures, missing fields, invalid value types, and empty decks.

A custom `FlashcardLoadError` exception provides understandable error messages rather than exposing unnecessary technical tracebacks.

### Business Logic: `utils/quiz_engine.py`

The quiz engine contains the application logic and manages the three learning strategies. It tracks correct answers, total questions, accuracy, and missed terms.

The engine is independent of terminal input and output. This makes its functionality easier to test and allows the CLI to interact with different quiz modes through a common interface.

### CLI: `main.py`

The command-line interface connects the data layer and quiz engine. It uses Python's `argparse` module to accept the file path, learning mode, and optional statistics flag.

The interface displays questions, collects user answers, provides color-coded feedback, and presents the final results. Users can type `exit` to leave a session gracefully. Ctrl+C is also handled without an unhandled traceback.

## 3. Design Patterns

### Strategy Pattern

The Strategy Pattern allows different quiz algorithms to share a common interface.

An abstract base class, `QuizMode`, defines three methods:

- `get_next_card()`: retrieves the next flashcard.
- `process_answer()`: records whether an answer was correct.
- `get_results()`: returns the session statistics.

Three concrete classes implement this interface: `SequentialMode`, `RandomMode`, and `AdaptiveMode`.

This design keeps each algorithm independent. New quiz strategies could be introduced without having to rewrite the main CLI workflow.

### Factory Pattern

The Factory Pattern is implemented through `create_quiz_mode()` in `utils/strategy_factory.py`.

Instead of making the CLI responsible for constructing individual strategy classes, it passes the selected mode to the factory. The factory validates the requested mode and returns the appropriate quiz strategy.

This centralizes object creation, simplifies the main application, and makes the system easier to extend.

## 4. Testing Strategy and Code Quality

Testing was an important part of every implementation phase.

The project includes 104 automated tests covering:

- JSON loading and validation.
- Both supported JSON formats.
- Sequential, random, and adaptive quiz behavior.
- Factory instantiation and invalid modes.
- Answer comparison and feedback.
- CLI argument parsing and error handling.
- Complete quiz workflows and graceful exits.

Tests use pytest, including fixtures and simulated user input, to verify interactive functionality without requiring manual input for every test.

The final verified results are:

| Metric | Result |
|---|---:|
| Total tests passing | 104 |
| Application code coverage | 96% |
| Black | Passed |
| Flake8 | 0 linting issues |
| MyPy | Passed |
| isort | Passed |

Application coverage was measured using:

`python -m pytest --cov=main --cov=utils --cov-report=term-missing tests/`

The resulting 96% coverage exceeds the project's requirement of more than 80%. The remaining uncovered statements are mainly exceptional or less frequently triggered execution paths.

## 5. AI-Assisted Development

Two AI tools contributed to the development process.

**Claude Code** was primarily used to analyze the architecture and generate initial implementations of the file handler, quiz engine, factory, CLI, and substantial test scaffolding.

**ChatGPT** was used for focused code review, explanations of Python concepts, debugging guidance, and recommendations concerning type annotations and UTF-8 error handling.

The workflow followed four main steps:

1. **Planning:** reviewing the project requirements and confirming the architecture before implementation.
2. **Generation:** asking Claude to implement each phase with specific requirements, type hints, documentation, and tests.
3. **Review:** examining generated code, asking questions about technical decisions, and identifying possible edge cases.
4. **Validation:** making targeted changes, running automated tests, and checking code quality.

One example of developer-led refinement occurred in the data layer. The return type was manually changed from `List[Dict[str, str]]` to `List[Dict[str, Any]]` because additional JSON fields may contain different value types.

Another example involved UTF-8 error handling. Following a focused review discussion with ChatGPT, the developer manually added `UnicodeDecodeError` handling and a corresponding test.

The detailed interactions, decisions, and lessons are recorded in `docs/ai_edit_log.md`.

## 6. Technical Challenges and Lessons Learned

### Supporting Multiple JSON Formats

Supporting two different input structures required a normalization step. The `_normalize_format()` helper converts both formats into a consistent internal representation, simplifying subsequent validation and processing.

### Adaptive Mode Logic

The adaptive strategy required careful management of incorrectly answered cards. The implementation uses a review queue containing the cards that need another attempt. Each presentation counts as a separate question, including repetitions, so the final accuracy reflects the complete session.

### Testing Interactive Applications

Testing terminal applications can be challenging because they normally depend on user input. Separating business logic from the CLI allowed the quiz engine to be tested independently. Pytest fixtures and mocked input were then used to validate complete interactive workflows.

### Human Review of AI-Generated Code

A significant lesson was that generating working code is only one part of software development. AI suggestions still require human review, especially around exception handling, edge cases, type correctness, and test quality.

Clear prompts with explicit requirements also produced more useful results than broad instructions. Dividing implementation into three phases made the project easier to manage and validate.

## 7. Conclusion and Future Improvements

The Flashcard Quizzer successfully meets its main functional and technical objectives. It provides three working study modes, validates JSON input, uses the Strategy and Factory design patterns, and offers an interactive command-line experience.

The project also demonstrates an effective approach to AI-assisted software development. Claude Code helped accelerate implementation, while ChatGPT supported focused code reviews and technical explanations. The developer remained responsible for understanding the architecture, reviewing generated code, making targeted changes, and validating the final result.

Possible future improvements include spaced repetition based on time intervals, persistent learning history, a richer terminal user interface, and additional performance testing with larger flashcard collections.

Overall, the project demonstrates that AI can be a valuable development assistant when combined with clear specifications, human judgment, systematic testing, and continuous validation.

---

## Appendices

- **Appendix A – AI Interaction Log:** `docs/ai_edit_log.md`
- **Appendix B – Test Results:** 104 tests passing, 96% application code coverage.
- **Appendix C – Code Quality:** Black, Flake8, MyPy, and isort checks passed.