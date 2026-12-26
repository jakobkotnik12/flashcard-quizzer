# FLASHCARD QUIZZER - PROJECT ANALYSIS REPORT (REVISED)

## 1. PROJECT OVERVIEW

**Project Name:** The Flashcard Quizzer  
**Type:** Python CLI Application (Educational Project)  
**Current Status:** Starter template with empty implementation  
**Course Context:** AI-Assisted Development course from Udacity

---

## 2. EXISTING PROJECT STRUCTURE

```
starter/
├── main.py                    # Entry point (empty - to be implemented)
├── requirements.txt           # Dependencies (quality tools pre-installed)
├── data/
│   ├── glossary.json         # Format: Array of {front, back} objects (10 cards)
│   └── python_basics.json    # Format: {cards: [...]} (8 cards)
├── utils/                     # Reusable modules (empty - to be populated)
├── tests/                     # pytest suite (empty - to be populated)
├── docs/
│   ├── ai_edit_log.md        # Template for tracking AI interactions (5+ required)
│   ├── report_template.md    # Final report template (1,000-1,500 words)
│   └── design_patterns.md    # Pattern reference with examples
├── ai_guidance/
│   ├── prompting_best_practices.md
│   └── code_review_checklist.md
├── .claude/
│   ├── CLAUDE.md             # Course instructions & guidelines
│   └── mcp.json              # Claude Code configuration
└── README.md                 # Project description & setup
```

---

## 3. FUNCTIONAL REQUIREMENTS

### Core Functionality
The application must:

1. **Load Flashcards from JSON**
   - Support **two JSON formats**:
     - **Array format**: `[{"front": "...", "back": "..."}, ...]` (glossary.json)
     - **Object format**: `{"cards": [{"front": "...", "back": "..."}, ...]}` (python_basics.json)
   - Reject invalid decks with clear, helpful error messages
   - Fail gracefully on file not found, JSON parse errors, missing/invalid card fields

2. **Quiz Modes** (Algorithm Selection Pattern)
   - **Sequential Mode**: Quiz cards in order
   - **Random Mode**: Shuffle and quiz cards randomly
   - **Adaptive Mode**: Prioritize incorrectly answered cards for review

3. **CLI Interface**
   - Required flags:
     - `--mode {sequential|random|adaptive}` or `-m`
     - `--file <path>` or `-f`
   - Display help with `--help`
   - Examples that must work:
     ```bash
     python main.py --help
     python main.py --mode sequential --file data/glossary.json
     python main.py -m adaptive -f data/python_basics.json
     ```

4. **Quiz Interaction**
   - Display card front as a prompt
   - User types answer
   - Application automatically compares answer with correct answer (case-insensitive, whitespace-trimmed)
   - Display feedback with color:
     - **Green** for correct answers
     - **Red** for incorrect answers
   - If incorrect: reveal the correct answer
   - Continue to next card or end session based on mode
   - Support graceful exit:
     - User can type "exit" to quit cleanly
     - User can press Ctrl+C to quit without traceback

5. **Final Statistics**
   - Total questions answered (counted per presentation, not unique cards)
   - Accuracy percentage (correct / total × 100)
   - List of missed terms (cards answered incorrectly, with their fronts/backs)

---

## 4. TECHNICAL REQUIREMENTS

### Code Quality Standards
- **Language:** Python 3.10+ with type hints (required)
- **Testing:** pytest with >80% coverage (target)
- **Code Style:** 
  - PEP 8 compliance (checked with flake8)
  - Black formatting
  - isort import organization
  - mypy static type checking
- **Documentation:** 
  - Docstrings for all functions/classes (Google-style)
  - Type hints on all parameters and returns
  - Usage examples in docstrings

### Required Tools (pre-configured)
```
pytest >= 7.0.0           # Testing framework
pytest-cov >= 4.0.0       # Coverage reporting
black >= 22.0.0           # Code formatting
flake8 >= 5.0.0           # Linting
isort >= 5.10.0           # Import sorting
mypy >= 1.0.0             # Type checking
```

### Quality Checks That Must Pass
```bash
python -m pytest --cov=. --cov-report=html    # >80% coverage
python -m black --check .
python -m flake8 .
python -m mypy .
```

---

## 5. REQUIRED DESIGN PATTERNS

### Pattern 1: Strategy Pattern (Quiz Modes)

**Purpose:** Encapsulate quiz algorithms (sequential, random, adaptive) and allow runtime selection

**Responsibilities:**
- Define common quiz interface that all modes implement
- Encapsulate algorithm-specific logic (card ordering, adaptive review)
- Track quiz state (current card, answers, statistics)
- Determine next card to present
- Process answer results
- Return structured quiz results
- **NO user interaction or display** (all I/O handled by main.py)

**Implementation Details:**

**Important:** Each QuizMode's methods are called by main.py. The mode determines card order and logic but does NOT interact with the user directly.

```python
# Abstract Base Class
class QuizMode(ABC):
    @abstractmethod
    def get_next_card(self) -> Dict[str, str] | None:
        """Get the next card to present, or None if session complete."""
        pass
    
    @abstractmethod
    def process_answer(self, is_correct: bool) -> None:
        """Process the user's answer (correct/incorrect)."""
        pass
    
    @abstractmethod
    def get_results(self) -> Dict[str, Any]:
        """
        Return final statistics.
        
        Returns:
            Dictionary containing:
            - 'correct': int (number of questions answered correctly)
            - 'total': int (total number of questions presented)
            - 'accuracy': float (percentage, 0-100)
            - 'missed_terms': List[Dict] (cards answered incorrectly)
        """
        pass
```

**Mode Responsibilities:**
- Manage internal card order (sequential, shuffled, or adaptive)
- Track quiz state (current position, answers, statistics)
- Determine which card to present next
- Track correct/incorrect answers
- Decide if session continues or ends
- Return final statistics

**main.py Responsibilities:**
- Call `get_next_card()` to get card from mode
- Display card front to user
- Get user input
- Compare answer (case-insensitive)
- Call `process_answer(is_correct)` to update mode state
- Display feedback (green/red)
- Display correct answer if needed
- When session ends: call `get_results()` and display final statistics

**Three Concrete Implementations:**

1. **SequentialMode**
   - Present cards in original order
   - Each card shown exactly once
   - Session ends after all cards presented

2. **RandomMode**
   - Shuffle cards once at start
   - Present in shuffled order
   - Each card shown exactly once
   - Session ends after all cards presented

3. **AdaptiveMode**
   - Initial shuffle and presentation
   - Repeat incorrectly answered cards until answered correctly
   - See detailed algorithm in Section 6

**Key Requirement:** Modes must NOT modify the original flashcard list

---

### Pattern 2: Factory Pattern

**Purpose:** Decouple quiz mode creation from CLI logic, provide centralized mode instantiation

**Responsibilities:**
- Accept mode string from CLI
- Validate mode is one of: sequential, random, adaptive
- Instantiate and return appropriate quiz mode object
- Raise descriptive ValueError for invalid modes

**Implementation Structure:**

```python
class QuizModeFactory:
    """Factory for creating quiz mode instances."""
    
    @staticmethod
    def create_mode(mode: str) -> QuizMode:
        """
        Create a quiz mode based on the specified mode.
        
        Args:
            mode: One of 'sequential', 'random', or 'adaptive'
            
        Returns:
            QuizMode instance
            
        Raises:
            ValueError: If mode is not recognized
        """
        # Map mode strings to mode classes
        modes = {
            'sequential': SequentialMode,
            'random': RandomMode,
            'adaptive': AdaptiveMode,
        }
        
        mode_class = modes.get(mode.lower())
        if not mode_class:
            raise ValueError(
                f"Invalid mode: '{mode}'. "
                f"Must be one of: {', '.join(modes.keys())}"
            )
        return mode_class()
```

---

## 6. ADAPTIVE MODE (AdaptiveMode) ALGORITHM

### Overview
AdaptiveMode presents flashcards with incorrect cards prioritized for immediate review. The algorithm ensures thorough practice of problem areas without artificially duplicating cards in statistics.

### Algorithm Definition

#### Session Structure
1. **Initial Presentation**
   - Shuffle original flashcard deck
   - Present cards in shuffled order
   - Track each answer (correct or incorrect)
   - Track which cards were answered incorrectly

2. **Review Phase** (Only if cards were answered incorrectly)
   - Create a "review queue" containing only cards answered incorrectly
   - Re-present cards from review queue
   - Track these re-presentations as separate attempts
   - Repeat review phase if any cards in current review queue are answered incorrectly
   - Continue until all cards in review queue are answered correctly OR user exits

3. **Session Termination**
   - Explicitly defined end condition: When ALL cards have been answered correctly at least once
   - Alternative exit: User types "exit" or presses Ctrl+C
   - After termination: Display final statistics

#### Example Flow
```
Original deck: [Card A, Card B, Card C]

Initial shuffle: [B, A, C]
Presentation 1: User answers B (correct), A (incorrect), C (correct)
Incorrect cards: [A]

Review phase 1 - Queue: [A]
Presentation 2: User answers A (correct)
Incorrect cards: [] 

Session ends (all cards answered correctly)
```

#### Statistics Calculation
- **Total questions answered**: Count each card presentation separately
  - Initial: 3 questions (B, A, C)
  - Review: 1 question (A)
  - **Total: 4**
  
- **Accuracy**: (Correct answers) / (Total questions answered) × 100
  - Correct: 3 (B, C, A on retry)
  - Total: 4
  - **Accuracy: 75%**
  
- **Missed Terms**: List of cards answered incorrectly at least once (with any presentation)
  - Card A (shown because: incorrect on initial presentation)

### Key Design Principles

1. **No Artificial Duplication**
   - Original cards stored once
   - Tracks which cards have been answered incorrectly
   - Presents same Card objects multiple times; counts each presentation in statistics
   - Does not create duplicate Card objects

2. **Simple & Predictable**
   - Linear flow: initial → review (if needed) → end
   - Review phases continue until all incorrect cards answered correctly
   - No complex weighting, spaced repetition, or probabilistic logic

3. **Testable**
   - Deterministic behavior given same input
   - Shuffle can be seeded for tests
   - Separation of logic: card shuffling, presentation, comparison, statistics

---

## 7. DATA FORMATS

### JSON Format 1: Array (glossary.json)
```json
[
  {"front": "API", "back": "Application Programming Interface"},
  {"front": "CDN", "back": "Content Delivery Network"}
]
```

### JSON Format 2: Object with Cards Key (python_basics.json)
```json
{
  "cards": [
    {"front": "Which keyword defines a function?", "back": "def"},
    {"front": "Which built-in function returns the length of a list?", "back": "len"}
  ]
}
```

**Validation Requirements:**
- Both formats must be supported equally
- Each card MUST have both `front` and `back` keys
- Both `front` and `back` must be non-empty strings
- Provide card index/position in error messages for debugging
- Normalize both formats to consistent internal structure (List[Dict[str, str]])

---

## 8. TESTING EXPECTATIONS

### Coverage Target
- **Goal:** >80% coverage
- **Minimum:** 70% (for passing)
- Coverage reports: HTML and terminal

### Test Categories Required

#### Unit Tests
- **File Handler Tests** (test_flashcard_loader.py, 10+ tests)
  - Load from array format
  - Load from object format with "cards" key
  - Missing file error handling
  - Invalid JSON error handling
  - Missing card field error (missing 'front' or 'back')
  - Non-empty string validation
  - Empty deck handling

- **Answer Comparison Tests** (test_quiz_modes.py, 5+ tests)
  - Case-insensitive matching
  - Whitespace trimming
  - Exact match detection
  - Mismatch detection
  - Edge cases (empty strings, special characters)

- **Sequential Mode Tests** (test_quiz_modes.py, 5+ tests)
  - Cards presented in order
  - Correct card count
  - Score calculation
  - Statistics structure

- **Random Mode Tests** (test_quiz_modes.py, 5+ tests)
  - Cards shuffled (not in original order)
  - All cards presented exactly once
  - Score calculation
  - Statistics structure

- **Adaptive Mode Tests** (test_quiz_modes.py, 10+ tests)
  - Initial presentation matches shuffle
  - Review queue contains only incorrect cards
  - Session terminates when all cards correct
  - Missed terms list accuracy
  - Statistics calculation (questions vs unique cards)
  - Early exit handling (via "exit" command)
  - Multiple review phases
  - Repeat incorrectly answered cards until correct

- **Factory Tests** (test_strategy_factory.py, 5+ tests)
  - Factory creates SequentialMode for 'sequential'
  - Factory creates RandomMode for 'random'
  - Factory creates AdaptiveMode for 'adaptive'
  - Case-insensitive mode handling
  - ValueError for invalid modes
  - Proper error messages

- **CLI Tests** (5+ tests)
  - Help flag displays correctly
  - Required arguments enforced
  - Invalid mode rejected
  - Invalid file rejected
  - Exit command handled gracefully
  - Ctrl+C handled gracefully

#### Integration Tests (3+ tests)
- Full quiz flow end-to-end (sequential mode)
- Full quiz flow end-to-end (adaptive mode with incorrect answers)
- Different deck sizes (single card, many cards)

---

## 9. DELIVERABLES

### Code Deliverables
1. **main.py** - CLI entry point
   - Argument parsing with argparse (--mode, --file, --help)
   - Load flashcards via file_handler
   - Create quiz mode via factory
   - Execute quiz and handle results
   - Handle graceful exit (Ctrl+C, "exit" command)
   
2. **utils/** modules:
   - `file_handler.py` - Load, validate, normalize flashcards
   - `quiz_engine.py` - Quiz mode implementations (ABC + 3 concrete classes)
   - `strategy_factory.py` - QuizModeFactory class
   
3. **tests/** - Comprehensive pytest suite (>80% coverage)
   - `test_flashcard_loader.py`
   - `test_quiz_modes.py`
   - `test_strategy_factory.py`
   - `test_integration.py`
   - `conftest.py` (fixtures)

### Documentation Deliverables
1. **docs/ai_edit_log.md** - Minimum 5 AI interaction entries documenting:
   - Each interaction following the template
   - Specific changes made and reasoning
   - Lessons learned

2. **docs/report_template.md** (expanded to final report)
   - 1,000-1,500 words
   - Sections as specified in template

3. **Updated README.md**
   - Project description
   - Feature list
   - Setup and usage instructions

### Code Quality Standards
- All Python files pass: `black`, `flake8`, `mypy`
- No type checking errors
- Proper docstrings (Google-style)
- >80% test coverage

---

## 10. PROPOSED MODULAR ARCHITECTURE

### High-Level Architecture

**Separation of Concerns:**
```
┌──────────────────────────────────────────────────────────────┐
│                   main.py (CLI + User I/O)                   │
│  - Parse arguments with argparse (--mode, --file)            │
│  - Display cards (card front)                                │
│  - Get user input (handle "exit" and Ctrl+C)                 │
│  - Display feedback (green/red + correct answer)             │
│  - Display final statistics                                  │
└────────────────────┬─────────────────────────────────────────┘
                     │
        ┌────────────┴──────────────┐
        │                           │
   ┌────▼──────────────┐       ┌────▼──────────────────┐
   │  file_handler.py  │       │  strategy_factory.py │
   │  - Load JSON      │       │  - Create quiz mode  │
   │  - Validate       │       │  - Validate mode     │
   │  - Normalize      │       └────┬─────────────────┘
   └───────────────────┘            │
                              ┌─────▼────────────────────────┐
                              │  quiz_engine.py              │
                              │  (Business Logic Only)       │
                              │  - QuizMode (ABC)            │
                              │  - SequentialMode            │
                              │  - RandomMode                │
                              │  - AdaptiveMode              │
                              │  - Determine card order      │
                              │  - Track scores              │
                              │  - Handle adaptive review    │
                              │  - Return statistics         │
                              │  (NO user I/O)               │
                              └──────────────────────────────┘
```

**Key Principle:** 
- **CLI Layer (main.py):** Handles all user interaction and display
- **Business Logic Layer (quiz_engine):** Handles algorithm, card order, scoring
- **Support Layers (file_handler, factory):** Handle data loading and mode instantiation

### Module Responsibilities

#### **main.py** (Entry Point / CLI Handler)
**Responsibilities:**
- Parse CLI arguments using argparse
- Load flashcards via file_handler
- Create quiz mode via factory
- Orchestrate quiz session:
  - Display card front
  - Get user input (handle "exit" command)
  - Catch and handle KeyboardInterrupt gracefully
  - Call quiz mode's answer comparison (if separate method)
  - Display feedback (green/red)
  - Reveal correct answer if needed
- Display final statistics using data from quiz mode's return value

**Key Principle:** main.py handles ALL user interaction and display. Quiz modes receive cards and return results; they never interact with the user directly.

#### **utils/file_handler.py**
- Define `FlashcardLoadError` exception
- Implement `load_flashcards(filepath: str) -> List[Dict[str, str]]` function
- Support both JSON formats (array and {cards: array})
- Validate card structure
- Normalize to consistent format
- Clear error messages with card indices

#### **utils/quiz_engine.py** (Strategy Logic, No I/O)
**Responsibilities:**
- Define `QuizMode` abstract base class
- Implement `SequentialMode` class
- Implement `RandomMode` class
- Implement `AdaptiveMode` class
- Each mode **determines card order and adaptive behavior**, NOT user interaction
- Define helper functions:
  - `compare_answers(user_answer: str, correct_answer: str) -> bool` (case-insensitive, utility)
  - Internal methods for tracking state and determining next card
- Each mode tracks: correct_count, total_count, missed_terms
- Return Dict format: `{'correct': int, 'total': int, 'accuracy': float, 'missed_terms': List}`

**Key Principle:** Modes are "business logic only" - they receive cards, determine which to present and when, compare answers, and return statistics. They do NOT print to console, get user input, or handle display. All user interaction happens in main.py.

#### **utils/strategy_factory.py**
- Define `QuizStrategyFactory` class with static method
- `create_strategy(mode: str) -> QuizStrategy`
- Handle case-insensitive mode input
- Raise `ValueError` with helpful message for invalid modes

#### **tests/** (Test Suite)
- `test_data_loader.py` - 10+ unit tests
- `test_quiz_strategies.py` - 20+ unit tests
- `test_strategy_factory.py` - 5+ unit tests
- `test_integration.py` - 5+ integration/CLI tests
- `conftest.py` - pytest fixtures (sample flashcard data, mock input)

---

## 11. IMPLEMENTATION DETAILS

### Answer Comparison Logic
```python
def compare_answers(user_answer: str, correct_answer: str) -> bool:
    """
    Compare user answer with correct answer (case-insensitive).
    
    Args:
        user_answer: User's typed answer
        correct_answer: Correct answer from flashcard
        
    Returns:
        True if answers match (case-insensitive), False otherwise
    """
    return user_answer.strip().lower() == correct_answer.strip().lower()
```

### Color Feedback (Terminal Output)
- Use ANSI color codes or standard library like `colorama` (if added to requirements)
- Green (correct): `\033[92m` or similar
- Red (incorrect): `\033[91m` or similar
- Reset: `\033[0m`
- Fallback: If colors unavailable, use text indicators like "[✓]" and "[✗]"

### Graceful Exit Handling
- Wrap main quiz loop in try-except to catch `KeyboardInterrupt`
- Support "exit" command: check each user input, exit cleanly if "exit"
- Display "Goodbye!" message on exit
- No traceback should appear for user exit

### Data Model
```python
# Flashcard representation: Dict[str, str] with keys 'front' and 'back'
# or optional dataclass for type safety:
@dataclass
class Flashcard:
    front: str
    back: str

# Quiz Result representation:
QuizResult = {
    'correct': int,
    'total': int,
    'accuracy': float,  # percentage 0-100
    'missed_terms': List[Dict[str, str]]  # [{front, back}, ...]
}
```

---

## 12. IMPLEMENTATION CHALLENGES & RISKS

### Challenge 1: Dual JSON Format Support
**Risk:** Easy to forget one format or handle inconsistently  
**Mitigation:**
- Create normalized internal format immediately after loading
- Write tests for both formats separately
- Use fixtures with both JSON files in conftest.py

### Challenge 2: Type Hints + Dynamic JSON Data
**Risk:** mypy may flag type errors when loading JSON (which is untyped)  
**Solution:**
- Use `typing.TypedDict` or dataclasses for Flashcard structure
- Use `type: ignore` comments strategically (sparingly)
- Define explicit return types: `List[Dict[str, str]]`

### Challenge 3: Adaptive Algorithm Correctness
**Risk:** Complexity in tracking incorrect cards and multiple review phases  
**Mitigation:**
- Write tests first (TDD approach)
- Clear data structures for tracking: set of incorrect card indices, review queues
- Explicit termination condition in tests

### Challenge 4: Answer Comparison Edge Cases
**Risk:** String comparison might not handle all cases correctly  
**Mitigation:**
- Strip whitespace before and after comparison
- Convert to lowercase for case-insensitive matching
- Test edge cases: extra spaces, punctuation, special characters
- Document any limitations in docstrings

### Challenge 5: Testing Interactive Components
**Risk:** `input()` calls make testing difficult  
**Mitigation:**
- Separate business logic (quiz) from CLI (main.py)
- Inject input as parameter (file-like object) in tests
- Use mocking in tests: `unittest.mock.patch('builtins.input')`

### Challenge 6: Graceful Exit Handling
**Risk:** Ctrl+C raises KeyboardInterrupt, displaying ugly traceback  
**Mitigation:**
- Wrap main quiz loop in try-except to catch KeyboardInterrupt
- Suppress traceback, display friendly message
- Test without actual Ctrl+C using mock

### Challenge 7: Statistics Accuracy
**Risk:** Confusion between "total questions" vs "unique cards" in adaptive mode  
**Mitigation:**
- Explicitly track: each presentation is a question
- Document clearly: "accuracy = (correct / total_questions) × 100"
- Include test case with adaptive mode showing repeated card counts correctly

---

## 13. ARCHITECTURE STRENGTHS

1. **Separation of Concerns**
   - Data loading isolated from quiz logic
   - Quiz strategies independent of CLI
   - Factory decouples strategy creation from usage
   - Business logic separate from interactive I/O

2. **Extensibility**
   - New modes can be added by implementing `QuizStrategy`
   - New loaders can support additional formats
   - Factory updates easily with new modes
   - Answer comparison logic isolated for easy modification

3. **Testability**
   - Each module independently testable
   - Strategies can be tested in isolation with mock data
   - CLI can be tested with mocked input/output
   - Deterministic adaptive algorithm facilitates testing

4. **Maintainability**
   - Clear module responsibilities
   - Type hints aid IDE support and catch bugs
   - Design patterns make code self-documenting
   - Well-defined data structures for quiz results

---

## 14. EXACT IMPLEMENTATION MILESTONES

### Milestone 1: Data Loading Foundation
**Duration:** ~40% of project time  
**Deliverable:** utils/file_handler.py + tests/test_flashcard_loader.py

Tasks:
- [ ] Define `FlashcardLoadError` exception class
- [ ] Implement `load_flashcards(filepath)` function
  - [ ] Parse JSON file (handle FileNotFoundError, JSONDecodeError)
  - [ ] Support array format: `[{front, back}, ...]`
  - [ ] Support object format: `{cards: [{front, back}, ...]}`
  - [ ] Normalize both to: `List[Dict[str, str]]`
  - [ ] Validate each card has 'front' and 'back' keys
  - [ ] Validate both are non-empty strings
  - [ ] Include card index in error messages
- [ ] Write comprehensive unit tests (10+ tests)
  - [ ] Array format loading
  - [ ] Object format loading
  - [ ] File not found
  - [ ] Invalid JSON
  - [ ] Missing fields
  - [ ] Non-empty string validation
  - [ ] Edge cases (empty deck, single card)
- [ ] Achieve >80% coverage for file_handler.py
- [ ] Pass: black, flake8, mypy

### Milestone 2: Quiz Engine (Strategy Pattern)
**Duration:** ~30% of project time  
**Deliverable:** utils/quiz_engine.py + tests/test_quiz_modes.py

Tasks:
- [ ] Define `QuizMode` abstract base class
  - [ ] Abstract methods: `get_next_card()`, `process_answer(is_correct)`, `get_results()`
  - [ ] Type hints and docstrings
- [ ] Define answer comparison helper function
  - [ ] `compare_answers(user_answer, correct_answer) -> bool`
  - [ ] Case-insensitive, whitespace-trimmed comparison
  - [ ] Unit tests for edge cases
- [ ] Implement `SequentialMode`
  - [ ] Present cards in original order
  - [ ] Track correct/incorrect answers
  - [ ] Return statistics
  - [ ] Unit tests (5+ tests)
- [ ] Implement `RandomMode`
  - [ ] Shuffle cards at start
  - [ ] Present shuffled deck
  - [ ] Track correct/incorrect answers
  - [ ] Return statistics
  - [ ] Unit tests (5+ tests)
- [ ] Implement `AdaptiveMode`
  - [ ] Initial shuffle and presentation
  - [ ] Track incorrect cards
  - [ ] Review phase with incorrect card queue
  - [ ] Repeat incorrectly answered cards until correct
  - [ ] Multiple review phases until all correct
  - [ ] Session termination when all correct
  - [ ] Return statistics with accuracy calculation
  - [ ] Unit tests (10+ tests)
    - [ ] Initial phase correctness
    - [ ] Review phase with incorrect cards
    - [ ] Multiple review iterations
    - [ ] Session termination
    - [ ] Missed terms tracking
    - [ ] Statistics calculation
    - [ ] Early exit
    - [ ] Repeat until correct behavior
- [ ] Achieve >80% coverage for quiz_engine.py
- [ ] Pass: black, flake8, mypy

### Milestone 3: Factory Pattern & CLI
**Duration:** ~20% of project time  
**Deliverable:** utils/strategy_factory.py + main.py + tests/test_strategy_factory.py + tests/test_integration.py

Tasks:
- [ ] Implement `QuizModeFactory` class
  - [ ] Static method: `create_mode(mode: str) -> QuizMode`
  - [ ] Map 'sequential', 'random', 'adaptive' to mode classes
  - [ ] Case-insensitive mode handling
  - [ ] Raise ValueError for invalid modes
  - [ ] Clear error messages
  - [ ] Type hints and docstrings
  - [ ] Unit tests (5+ tests)
- [ ] Implement main.py CLI
  - [ ] Parse arguments with argparse: --mode, --file (and short forms -m, -f)
  - [ ] --help displays usage
  - [ ] Validate required arguments
  - [ ] Load flashcards via file_handler
  - [ ] Create quiz mode via factory
  - [ ] Quiz loop:
    - [ ] Get current card from mode via get_next_card()
    - [ ] Display card front as prompt
    - [ ] Get user input (handle "exit" and Ctrl+C)
    - [ ] Compare answer (case-insensitive, strip whitespace)
    - [ ] Call mode.process_answer(is_correct)
    - [ ] Display color feedback (green/red)
    - [ ] Show correct answer if incorrect
    - [ ] Continue to next card or end when mode.get_next_card() returns None
  - [ ] Display final statistics via mode.get_results():
    - [ ] Total questions answered
    - [ ] Accuracy percentage
    - [ ] List of missed terms (front and back)
  - [ ] Integration tests (5+ tests)
- [ ] Achieve >80% coverage for main.py and factory
- [ ] Pass: black, flake8, mypy

### Milestone 4: Polish, Documentation & Testing
**Duration:** ~10% of project time  
**Deliverable:** Final code + documentation + coverage report

Tasks:
- [ ] Review and optimize code
  - [ ] Remove any dead code
  - [ ] Ensure consistent style
  - [ ] Review docstrings (Google-style)
- [ ] Code formatting and quality
  - [ ] Run: `python -m black .` (auto-format)
  - [ ] Run: `python -m flake8 .` (zero issues)
  - [ ] Run: `python -m mypy .` (zero type errors)
  - [ ] Run: `python -m isort .` (import organization)
- [ ] Testing and coverage
  - [ ] Run: `python -m pytest --cov=. --cov-report=html`
  - [ ] Verify: >80% coverage
  - [ ] All tests passing
  - [ ] No skipped tests
- [ ] Documentation
  - [ ] ai_edit_log.md: 5+ detailed entries
  - [ ] Updated README.md
  - [ ] Final project report
- [ ] Final verification
  - [ ] CLI commands work as expected
  - [ ] All quality checks pass
  - [ ] No external errors or warnings

---

## 15. SUMMARY TABLE

| Aspect | Requirement | Implementation |
|--------|-------------|-----------------|
| **Language** | Python 3.10+ | Type hints required |
| **CLI Framework** | argparse | Standard library, no external deps |
| **JSON Formats** | 2 formats (array, object) | Normalize internally |
| **Quiz Modes** | Sequential, Random, Adaptive | Strategy pattern (3 concrete modes) |
| **Core Modules** | file_handler, quiz_engine, strategy_factory | Clear separation of concerns |
| **Answer Validation** | Auto-compare, case-insensitive | Strip whitespace, lowercase |
| **User Feedback** | Color output | Green (correct), Red (incorrect) |
| **Exit Handling** | "exit" command + Ctrl+C | Graceful, no traceback |
| **Statistics** | Total, Accuracy, Missed terms | Calculated from mode result |
| **Design Patterns** | Strategy + Factory | Required and enforced |
| **Testing** | >80% coverage | pytest + pytest-cov |
| **Code Quality** | black, flake8, mypy | All must pass |
| **Documentation** | AI log + Report | 5+ entries, 1-1.5k words |
| **Deliverables** | Code + Tests + Docs | Complete + clean |

---

## 16. CONFIRMATION CHECKLIST

Before implementation begins, confirm:

- [ ] **Adaptive algorithm** is clear and implementable
- [ ] **Session termination** condition is explicit (all cards answered correctly)
- [ ] **Statistics** calculation properly handles repeated questions
- [ ] **Strategy/Factory patterns** responsibilities are well-defined
- [ ] **Answer comparison** logic (case-insensitive, whitespace-trimmed) is approved
- [ ] **Color feedback** and graceful exit requirements are understood
- [ ] **Implementation milestones** are achievable and correctly sequenced
- [ ] Any questions about ambiguities have been addressed

---

**Analysis Complete.** Awaiting your confirmation before proceeding to implementation phase.
