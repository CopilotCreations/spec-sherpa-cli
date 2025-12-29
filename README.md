# Spec Whisperer

[![CI](https://github.com/your-org/spec-whisperer/actions/workflows/ci.yml/badge.svg)](https://github.com/your-org/spec-whisperer/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Turn vague product ideas into structured engineering specifications through interactive questioning.**

Spec Whisperer is a Python console application that helps you transform a brief product idea into a comprehensive engineering specification by asking strategic clarifying questions.

## Features

- 🎯 **Strategic Questioning**: Asks the right questions to uncover requirements
- 📊 **Progress Tracking**: Visual progress bars show specification completeness
- 🎨 **Beautiful CLI**: ANSI color-coded output for better readability
- 📄 **Markdown Export**: Save specifications as structured Markdown documents
- 🤖 **Optional LLM Integration**: Enhanced features with OpenAI (optional)
- ✅ **Deterministic Core**: Works fully without any external AI services

## Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd spec-sherpa-cli

# Install dependencies
pip install -r requirements.txt

# Run the application
python run.py
```

## Example Session

```
  ____                   __        ___     _                          
 / ___| _ __   ___  ___  \ \      / / |__ (_)___ _ __   ___ _ __ ___ _ __ 
 \___ \| '_ \ / _ \/ __|  \ \ /\ / /| '_ \| / __| '_ \ / _ \ '__/ _ \ '__|
  ___) | |_) |  __/ (__    \ V  V / | | | | \__ \ |_) |  __/ | |  __/ |   
 |____/| .__/ \___|\___|    \_/\_/  |_| |_|_|___/ .__/ \___|_|  \___|_|   
       |_|                                      |_|                      

  Turn vague ideas into structured specs

Describe your product idea in 1-3 sentences:
> A mobile app that helps people track their water intake and stay hydrated

Question 1:
Who is the primary user of this product?

> Health-conscious adults who want to improve their hydration habits

----------------------------------------
Specification Progress:
  Users               : [████████████░░░]  80%
  Use Cases           : [░░░░░░░░░░░░░░░]   0%
  ...
```

## Usage

```bash
# Basic usage
python run.py

# Save to Markdown file
python run.py -o specification.md

# Limit number of questions
python run.py --max-questions 10

# Disable colors
python run.py --no-color

# Enable LLM features (requires OPENAI_API_KEY)
python run.py --use-llm
```

## Documentation

- [Usage Guide](docs/USAGE.md) - Detailed usage instructions
- [Architecture](docs/ARCHITECTURE.md) - Technical architecture overview
- [Suggestions](docs/SUGGESTIONS.md) - Future improvement ideas

## Project Structure

```
spec-sherpa-cli/
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
├── .env.example              # Example environment file
├── .gitignore                # Git ignore patterns
├── .github/workflows/        # CI/CD configuration
│   └── ci.yml
├── src/                      # Source code
│   ├── __init__.py
│   ├── main.py               # CLI entrypoint
│   ├── engine.py             # Interrogation loop
│   ├── question_bank.py      # Question repository
│   ├── scoring.py            # Ambiguity tracking
│   ├── models.py             # Data structures
│   ├── formatter.py          # Output rendering
│   └── llm.py                # Optional LLM interface
├── tests/                    # Unit tests
│   ├── test_models.py
│   ├── test_question_bank.py
│   ├── test_scoring.py
│   ├── test_formatter.py
│   ├── test_llm.py
│   ├── test_engine.py
│   └── test_main.py
└── docs/                     # Documentation
    ├── ARCHITECTURE.md
    ├── USAGE.md
    └── SUGGESTIONS.md
```

## Specification Dimensions

Spec Whisperer covers five key specification dimensions:

1. **Users** - Who will use this product?
2. **Core Use Cases** - What will users do with it?
3. **Functional Requirements** - What features are needed?
4. **Non-Functional Requirements** - Performance, security, reliability
5. **Assumptions & Scope** - What's in/out of scope?

## Development

### Setup Development Environment

```bash
# Install all dependencies (including dev)
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ --cov=src --cov-report=term-missing

# Type checking
mypy src/

# Linting
ruff check src/ tests/
```

### Running Tests

```bash
# All tests
pytest

# With coverage report
pytest --cov=src --cov-report=html

# Specific test file
pytest tests/test_engine.py -v
```

## LLM Integration (Optional)

To enable LLM-enhanced features:

1. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY=your_key_here
   ```

2. Run with LLM enabled:
   ```bash
   python run.py --use-llm
   ```

The application works fully without LLM integration. LLM features are optional enhancements.

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Acknowledgments

Built with Python 3.10+ using only standard library for core functionality.
