# Spec Whisperer Architecture

This document describes the architecture and design of Spec Whisperer, a Python console application that transforms vague product ideas into structured engineering specifications.

## Overview

Spec Whisperer uses an interrogation-based approach to gather requirements. It asks strategic questions across multiple specification dimensions, tracks completeness, and generates a structured specification document.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                          (main.py)                              │
├─────────────────────────────────────────────────────────────────┤
│                    Interrogation Engine                          │
│                        (engine.py)                               │
├──────────────┬──────────────┬────────────────┬──────────────────┤
│ Question     │   Scoring    │   Formatter    │   LLM Interface  │
│ Bank         │   Module     │   Module       │   (Optional)     │
│ (question_   │ (scoring.py) │ (formatter.py) │   (llm.py)       │
│  bank.py)    │              │                │                  │
├──────────────┴──────────────┴────────────────┴──────────────────┤
│                     Data Models (models.py)                      │
└─────────────────────────────────────────────────────────────────┘
```

## Module Descriptions

### models.py - Data Structures

Contains all typed data structures using Python dataclasses:

- **SpecDimension**: Enum defining the five specification dimensions
  - Users
  - Core Use Cases
  - Functional Requirements
  - Non-Functional Requirements
  - Assumptions & Scope

- **Question**: Represents a clarifying question with metadata
  - ID, text, dimension, priority, follow-up keywords

- **Answer**: Captures a user's response
  - Links to question ID and dimension

- **DimensionScore**: Tracks completeness of each dimension
  - Score (0.0-1.0), list of answers, completion status

- **Specification**: The final structured output
  - Organized by dimension with lists of requirements

- **SessionState**: Maintains interrogation session state
  - Tracks answers, scores, asked questions

### question_bank.py - Question Repository

Manages the collection of canonical questions:

- **QUESTIONS**: Default set of 20+ questions covering all dimensions
- **QuestionBank**: Class for question retrieval and selection
  - Get questions by dimension, ID, or priority
  - Smart selection of next best question based on:
    - Which dimensions are least complete
    - Question priority within dimension
    - Avoiding already-asked questions

### scoring.py - Ambiguity Tracking

Calculates and tracks specification completeness:

- **Answer scoring** based on:
  - Word count (empty → comprehensive)
  - Presence of detail indicators ("because", "specifically", etc.)
  - Weighted scoring (0.0 to 1.0)

- **Dimension scoring**:
  - Aggregates answer scores
  - Applies diminishing returns for multiple answers
  - Tracks overall completeness

- **Completion detection**:
  - Critical dimension thresholds
  - Early completion eligibility

### engine.py - Interrogation Loop

Core orchestrator for the specification process:

- **Session management**: Start, track, complete sessions
- **Question selection**: Delegates to QuestionBank
- **Answer processing**: Updates scores, tracks progress
- **Completion logic**: Determines when spec is ready
- **Interactive mode**: Full CLI interaction loop

### formatter.py - Output Rendering

Handles all output formatting:

- **Console output**:
  - ANSI color support
  - Progress bars
  - Formatted questions and answers
  - Final specification display

- **File output**:
  - Markdown generation
  - Structured document with sections
  - Timestamps and metadata

### llm.py - Optional LLM Integration

Provides optional LLM enhancement:

- **LLMProvider**: Abstract base class
- **MockLLMProvider**: Fallback for non-LLM operation
- **OpenAIProvider**: OpenAI API integration
- **LLMInterface**: High-level wrapper with error handling

Features when LLM enabled:
- Question rephrasing based on context
- Answer summarization
- Executive summary generation

### main.py - CLI Entrypoint

Command-line interface implementation:

- Argument parsing (argparse)
- Banner display
- Initial idea collection
- Engine orchestration
- Output file handling

## Data Flow

```
1. User provides product idea (1-3 sentences)
         │
         ▼
2. Engine starts session with idea
         │
         ▼
3. QuestionBank selects next best question
   based on dimension scores
         │
         ▼
4. User provides answer
         │
         ▼
5. Scoring module evaluates answer quality
   and updates dimension scores
         │
         ▼
6. Engine checks completion criteria
         │
         ├─── Continue? → Go to step 3
         │
         ▼
7. Formatter builds specification
   from session answers
         │
         ▼
8. Output to console and/or Markdown file
```

## Key Design Decisions

### 1. Deterministic Operation
The core logic operates without any external dependencies. LLM integration is strictly optional and the application functions fully without it.

### 2. Dimension-Based Tracking
Questions and answers are organized by specification dimension, enabling targeted question selection and completeness tracking.

### 3. Priority-Based Question Selection
Questions have priority scores, ensuring critical questions are asked first. The system also prioritizes incomplete dimensions.

### 4. Graceful Degradation
- Empty inputs are handled gracefully (questions can be skipped)
- LLM failures fall back to non-LLM behavior
- Early completion is allowed once minimum coverage achieved

### 5. Separation of Concerns
Each module has a single responsibility:
- Models: Data structures
- QuestionBank: Question storage and selection
- Scoring: Completeness calculation
- Engine: Orchestration
- Formatter: Presentation
- LLM: Optional enhancement

## Configuration

### Environment Variables
- `OPENAI_API_KEY`: Optional, enables LLM features

### CLI Arguments
- `--output`: Save spec to Markdown file
- `--no-color`: Disable ANSI colors
- `--max-questions`: Limit questions (default: 15)
- `--use-llm`: Enable LLM features

## Extension Points

### Adding New Questions
Add new `Question` objects to `QUESTIONS` list in `question_bank.py`.

### Custom Scoring Logic
Extend `AmbiguityTracker` in `scoring.py` to modify scoring weights or indicators.

### New Output Formats
Add methods to `SpecificationFormatter` in `formatter.py`.

### Alternative LLM Providers
Implement `LLMProvider` abstract class in `llm.py`.

## Testing Strategy

- **Unit tests**: Each module has dedicated test file
- **Coverage target**: 75%+ line coverage
- **Test categories**:
  - Model validation
  - Question bank behavior
  - Scoring calculations
  - Engine state transitions
  - Formatter output
  - CLI argument parsing

## Dependencies

### Required (Python 3.10+)
- Standard library only for core functionality

### Optional
- `openai`: For LLM features

### Development
- `pytest`: Testing framework
- `pytest-cov`: Coverage reporting
- `mypy`: Type checking
- `ruff`: Linting
