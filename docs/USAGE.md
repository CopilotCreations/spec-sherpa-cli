# Spec Whisperer - User Guide

Spec Whisperer is a command-line tool that transforms vague product ideas into structured engineering specifications through an interactive questioning process.

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [How It Works](#how-it-works)
4. [Command-Line Options](#command-line-options)
5. [Interactive Session](#interactive-session)
6. [Output Formats](#output-formats)
7. [Tips for Better Specifications](#tips-for-better-specifications)
8. [LLM Integration](#llm-integration)
9. [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. Clone or download the repository:
   ```bash
   git clone <repository-url>
   cd spec-sherpa-cli
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. (Optional) For LLM features, copy the environment file and add your API key:
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

## Quick Start

Run the application:

```bash
python run.py
```

You'll see a banner and a prompt to enter your product idea. Type a brief description (1-3 sentences) and press Enter:

```
Describe your product idea in 1-3 sentences:
> A mobile app that helps people track their daily water intake and reminds them to stay hydrated
```

The system will then ask you clarifying questions to build out the specification.

## How It Works

Spec Whisperer uses a structured interrogation approach:

1. **You provide an initial idea** - A brief description of what you want to build

2. **System asks strategic questions** - Questions are organized into five dimensions:
   - **Users**: Who will use this product?
   - **Core Use Cases**: What will users do with it?
   - **Functional Requirements**: What features are needed?
   - **Non-Functional Requirements**: Performance, security, reliability needs
   - **Assumptions & Scope**: What's in/out of scope?

3. **Progress is tracked** - A visual progress bar shows how complete each dimension is

4. **Specification is generated** - Once sufficient information is gathered, a structured spec is produced

## Command-Line Options

```bash
python run.py [OPTIONS]
```

| Option | Description |
|--------|-------------|
| `-o FILE`, `--output FILE` | Save specification to a Markdown file |
| `--no-color` | Disable ANSI color output |
| `--max-questions N` | Maximum number of questions to ask (default: 15) |
| `--use-llm` | Enable LLM features (requires API key) |
| `-v`, `--version` | Show version number |
| `-h`, `--help` | Show help message |

### Examples

Save output to a file:
```bash
python run.py -o my-spec.md
```

Quick session with fewer questions:
```bash
python run.py --max-questions 8
```

Disable colors (for piping or non-color terminals):
```bash
python run.py --no-color
```

## Interactive Session

During the session, you'll see:

### Progress Display
```
Specification Progress:
  Users               : [████████░░░░░░░]  53%
  Use Cases           : [████░░░░░░░░░░░]  27%
  Functional Req.     : [░░░░░░░░░░░░░░░]   0%
  Non-Functional      : [░░░░░░░░░░░░░░░]   0%
  Scope & Assumptions : [░░░░░░░░░░░░░░░]   0%
```

### Question Prompt
```
Question 3:
What features are absolutely essential for the first version (MVP)?

> 
```

### Available Actions

- **Answer the question**: Type your response and press Enter
- **Skip a question**: Press Enter without typing to skip
- **Early completion**: Type `done` when prompted to finish early

## Output Formats

### Console Output

The specification is displayed in the terminal with colored sections:

```
============================================================
  GENERATED SPECIFICATION  
============================================================

📋 ORIGINAL IDEA:
   A mobile app for tracking water intake

👥 TARGET USERS:
   • Health-conscious adults
   • Athletes tracking hydration

🎯 CORE USE CASES:
   • Log water consumption
   • Receive hydration reminders

⚙️  FUNCTIONAL REQUIREMENTS:
   • Water intake logging with quantity
   • Customizable reminder schedule

🔒 NON-FUNCTIONAL REQUIREMENTS:
   • App should load within 2 seconds

📐 ASSUMPTIONS & SCOPE:
   • Mobile-only for MVP
```

### Markdown Output

When using `-o` flag, a Markdown file is generated:

```markdown
# Engineering Specification

*Generated: 2024-01-15 14:30:00*

---

## Original Idea

A mobile app for tracking water intake

---

## Target Users

- Health-conscious adults
- Athletes tracking hydration

## Core Use Cases

1. Log water consumption
2. Receive hydration reminders

## Functional Requirements

- [ ] Water intake logging with quantity
- [ ] Customizable reminder schedule

...
```

## Tips for Better Specifications

### Provide Detailed Answers

The more detail you provide, the better the specification:

❌ **Too brief**: "Developers"  
✅ **Better**: "Software developers in enterprise companies who need to manage complex projects with multiple team members"

### Use Specific Examples

When describing features or use cases:

❌ **Vague**: "Users can manage tasks"  
✅ **Specific**: "Users can create tasks with due dates, assign them to team members, and track progress through customizable status workflows"

### Think About Edge Cases

Consider:
- What happens when things go wrong?
- How should the system behave under load?
- What security considerations exist?

### Define Clear Boundaries

Be explicit about what's NOT included:

"The MVP will not include: integrations with external calendars, mobile app version, or multi-language support"

## LLM Integration

Enable LLM features for enhanced functionality:

1. Set your OpenAI API key:
   ```bash
   export OPENAI_API_KEY=your_key_here
   ```
   Or add it to your `.env` file.

2. Run with LLM enabled:
   ```bash
   python run.py --use-llm
   ```

LLM features include:
- Context-aware question rephrasing
- Answer summarization
- Executive summary generation

**Note**: The application works fully without LLM integration. LLM is optional enhancement only.

## Troubleshooting

### "No module named 'src'"

Make sure you're running from the project root directory:
```bash
cd spec-sherpa-cli
python run.py
```

### Colors not displaying correctly

Use the `--no-color` flag:
```bash
python run.py --no-color
```

Or ensure your terminal supports ANSI colors.

### Session ends too quickly

Increase the maximum questions:
```bash
python run.py --max-questions 20
```

### LLM features not working

1. Verify your API key is set:
   ```bash
   echo $OPENAI_API_KEY
   ```

2. Install the openai package:
   ```bash
   pip install openai
   ```

3. Ensure you're using the `--use-llm` flag

### Empty specification output

Make sure to provide substantive answers. Single-word or very brief answers result in lower completeness scores.

## Support

For issues or feature requests, please open an issue in the repository.
