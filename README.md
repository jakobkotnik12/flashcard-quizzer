# Flashcard Quizzer

A command-line Python application for interactive learning with flashcard decks. Supports three quiz modes (sequential, random, and adaptive), flexible JSON file formats, and comprehensive test coverage.

## Features

- **Sequential Mode:** Study flashcards in their original order.
- **Random Mode:** Flashcards are shuffled for varied presentation.
- **Adaptive Mode:** Incorrect answers are queued for review until all cards have been answered correctly at least once.
- **Case-insensitive answers:** Answers are compared without distinguishing uppercase and lowercase letters, and surrounding whitespace is ignored.
- **Colored terminal feedback:** Green check marks for correct answers and red crosses for incorrect answers, including the correct answer.
- **Statistics:** Total questions answered, accuracy percentage, and optional missed terms.
- **Graceful exit:** Type `exit` or press `Ctrl+C` to leave the quiz without an unhandled traceback.
- **Input validation:** Clear error messages for missing files, invalid JSON, and malformed flashcards.

## Project Structure

```text
starter/
├── main.py                 # CLI entry point
├── utils/
│   ├── file_handler.py     # JSON loading and validation
│   ├── quiz_engine.py      # Strategy Pattern and quiz modes
│   ├── strategy_factory.py # Factory Pattern
│   └── __init__.py
├── data/
│   ├── glossary.json       # Array format example
│   └── python_basics.json  # Object format example
├── tests/
│   ├── test_flashcard_loader.py
│   ├── test_quiz_modes.py
│   ├── test_integration.py
│   └── __init__.py
├── docs/
│   ├── ai_edit_log.md
│   ├── report_template.md
│   └── design_patterns.md
├── ai_guidance/
├── .claude/
├── requirements.txt
└── README.md
```

## Installation

### Prerequisites

- Python 3.10 or higher
- pip

### Setup

Clone the repository and navigate to the project directory.

Create and activate a virtual environment.

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install the development and testing dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

### Basic Command Structure

```bash
python main.py -f <filepath> -m <mode> [--stats]
```

### Command-Line Arguments

| Argument | Description |
|---|---|
| `-f`, `--file` | Required. Path to the JSON flashcard file. |
| `-m`, `--mode` | Required. Quiz mode: `sequential`, `random`, or `adaptive`. |
| `--stats` | Optional. Displays detailed final statistics, including missed terms. |
| `-h`, `--help` | Displays available commands and usage examples. |

### Examples

**Sequential Mode** – Cards are presented in their original order:

```bash
python main.py --mode sequential --file data/glossary.json
```

**Random Mode** – Cards are presented in shuffled order:

```bash
python main.py -m random -f data/glossary.json
```

**Adaptive Mode** – Incorrectly answered cards are repeated until answered correctly:

```bash
python main.py -m adaptive -f data/python_basics.json
```

**Adaptive Mode with detailed statistics:**

```bash
python main.py -m adaptive -f data/glossary.json --stats
```

During a quiz, type `exit` to finish the session early. Pressing `Ctrl+C` also exits without an unhandled traceback.

## Supported JSON Formats

The application supports two JSON structures for flashcard decks.

### 1. Array Format

```json
[
  {
    "front": "API",
    "back": "Application Programming Interface"
  },
  {
    "front": "HTTP",
    "back": "Hypertext Transfer Protocol"
  },
  {
    "front": "IP",
    "back": "Internet Protocol"
  }
]
```

### 2. Object Format

```json
{
  "cards": [
    {
      "front": "Which keyword defines a function?",
      "back": "def"
    },
    {
      "front": "Which built-in function returns length?",
      "back": "len"
    },
    {
      "front": "Which keyword imports a module?",
      "back": "import"
    }
  ]
}
```

Both formats are supported and normalized internally.

Every flashcard must contain:
- `front`: A non-empty string containing the question or term.
- `back`: A non-empty string containing the expected answer.

Invalid structures, missing fields, empty values, and malformed JSON files are rejected with descriptive error messages.

## Architecture and Design Patterns

The application uses a separation-of-concerns architecture, with three main components:

- **Data Layer (`file_handler.py`):** Loads JSON files, normalizes supported formats, and validates flashcard data.
- **Business Logic (`quiz_engine.py`):** Contains the quiz strategies and manages questions, answers, and statistics.
- **CLI (`main.py`):** Handles command-line arguments, user interaction, feedback, and final results.

### Strategy Pattern

The `QuizMode` abstract base class defines a common interface:

- `get_next_card()`: Returns the next flashcard or `None` when the session is complete.
- `process_answer(is_correct)`: Records the result of an answer.
- `get_results()`: Returns the session statistics.

Three concrete strategies implement this interface:

- `SequentialMode`
- `RandomMode`
- `AdaptiveMode`

This pattern allows quiz algorithms to be developed and tested independently of the command-line interface.

### Factory Pattern

The `create_quiz_mode()` function in `strategy_factory.py` centralizes the creation of quiz strategies.

It receives the selected mode and the flashcard collection, validates the requested mode, and returns the appropriate strategy instance.

This keeps object creation separate from the main CLI workflow and makes it easier to introduce additional quiz modes in the future.

## Testing

The project includes **104 automated tests**, covering data validation, quiz logic, design patterns, and CLI integration.

### Run All Tests

```bash
python -m pytest tests/
```

### Run Tests with HTML Coverage Report

```bash
python -m pytest --cov=main --cov=utils --cov-report=html --cov-report=term-missing tests/
```

This command generates an HTML report in:

```text
htmlcov/index.html
```

Open `htmlcov/index.html` in a browser to inspect overall application coverage and the individual source files.

### Verified Test Results

| Metric | Result |
|---|---:|
| Tests passing | 104 |
| Application code coverage | 96% |
| Required coverage | Above 80% |

Coverage measures the application code in `main.py` and `utils/`.

## Code Quality

The project uses the following development tools:

**Black – Code Formatting**

```bash
python -m black --check main.py utils/ tests/
```

**Flake8 – Linting**

```bash
python -m flake8 main.py utils/ tests/
```

**MyPy – Static Type Checking**

```bash
python -m mypy main.py utils/ tests/
```

**isort – Import Organization**

```bash
python -m isort --check-only main.py utils/ tests/
```

All four tools passed the project's reported quality checks.

## AI-Assisted Development

Claude Code and ChatGPT supported different stages of the development process.

- **Claude Code:** Architecture analysis, initial implementation of the data layer, quiz engine, factory, CLI, and test scaffolding.
- **ChatGPT:** Code review, Python explanations, debugging assistance, and guidance on type annotations and UTF-8 error handling.

All AI-generated code was reviewed and validated through automated testing and code quality checks.

Further details about the prompts, implementation decisions, corrections, and lessons learned are documented in `docs/ai_edit_log.md`.

## Future Improvements

Possible extensions include:

- Spaced repetition with time-based scheduling.
- Persistent quiz history and performance tracking.
- A richer terminal user interface with progress indicators.
- Performance benchmarking with larger flashcard collections.

---

**The Flashcard Quizzer** – A lightweight, extensible command-line learning application built with Python.