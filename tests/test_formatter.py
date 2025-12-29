"""Tests for formatter module."""

import pytest
from io import StringIO
from pathlib import Path
import tempfile

from src.formatter import Colors, colorize, SpecificationFormatter
from src.models import Answer, SessionState, SpecDimension, Specification


class TestColorize:
    """Tests for colorize function."""
    
    def test_colorize_single_code(self):
        """Test colorizing with single color code."""
        result = colorize("Hello", Colors.RED)
        
        assert Colors.RED in result
        assert "Hello" in result
        assert Colors.RESET in result
    
    def test_colorize_multiple_codes(self):
        """Test colorizing with multiple color codes."""
        result = colorize("Bold Red", Colors.BOLD, Colors.RED)
        
        assert Colors.BOLD in result
        assert Colors.RED in result
        assert "Bold Red" in result
        assert Colors.RESET in result


class TestSpecificationFormatter:
    """Tests for SpecificationFormatter class."""
    
    @pytest.fixture
    def formatter(self):
        """Create formatter with colors."""
        return SpecificationFormatter(use_colors=True)
    
    @pytest.fixture
    def formatter_no_color(self):
        """Create formatter without colors."""
        return SpecificationFormatter(use_colors=False)
    
    @pytest.fixture
    def sample_session(self):
        """Create a sample session with answers."""
        session = SessionState(idea="Build a task manager")
        
        answers = [
            Answer("q1", "Software developers", SpecDimension.USERS),
            Answer("q2", "Create and manage tasks", SpecDimension.CORE_USE_CASES),
            Answer("q3", "Task CRUD operations", SpecDimension.FUNCTIONAL_REQUIREMENTS),
        ]
        
        for answer in answers:
            session.add_answer(answer)
            session.dimension_scores[answer.dimension].score = 0.5
        
        return session
    
    @pytest.fixture
    def sample_spec(self):
        """Create a sample specification."""
        return Specification(
            idea="Build a task manager",
            users=["Software developers", "Project managers"],
            core_use_cases=["Create tasks", "Track progress"],
            functional_requirements=["Task CRUD", "User authentication"],
            non_functional_requirements=["Response time < 200ms"],
            assumptions_and_scope=["Web-based application"],
        )
    
    def test_build_specification(self, formatter, sample_session):
        """Test building specification from session."""
        spec = formatter.build_specification(sample_session)
        
        assert spec.idea == "Build a task manager"
        assert "Software developers" in spec.users
        assert "Create and manage tasks" in spec.core_use_cases
        assert "Task CRUD operations" in spec.functional_requirements
    
    def test_build_specification_skips_empty_answers(self, formatter):
        """Test that empty answers are skipped."""
        session = SessionState(idea="Test")
        session.add_answer(Answer("q1", "", SpecDimension.USERS))
        session.add_answer(Answer("q2", "Valid answer", SpecDimension.USERS))
        
        spec = formatter.build_specification(session)
        
        assert len(spec.users) == 1
        assert spec.users[0] == "Valid answer"
    
    def test_format_progress_bar(self, formatter):
        """Test progress bar formatting."""
        bar = formatter.format_progress_bar(0.5, width=10, label="Test")
        
        assert "Test" in bar
        assert "50%" in bar
        assert "█" in bar
        assert "░" in bar
    
    def test_format_progress_bar_empty(self, formatter):
        """Test progress bar at 0%."""
        bar = formatter.format_progress_bar(0.0, width=10)
        
        assert "0%" in bar
    
    def test_format_progress_bar_full(self, formatter):
        """Test progress bar at 100%."""
        bar = formatter.format_progress_bar(1.0, width=10)
        
        assert "100%" in bar
    
    def test_format_dimension_status(self, formatter, sample_session):
        """Test dimension status formatting."""
        status = formatter.format_dimension_status(sample_session)
        
        assert "Progress" in status
        assert "Users" in status
        assert "Use Cases" in status
    
    def test_format_question(self, formatter):
        """Test question formatting."""
        formatted = formatter.format_question("What is your idea?", 1)
        
        assert "Question 1" in formatted
        assert "What is your idea?" in formatted
    
    def test_format_console_spec(self, formatter, sample_spec):
        """Test console specification formatting."""
        output = formatter.format_console_spec(sample_spec)
        
        assert "SPECIFICATION" in output
        assert "Build a task manager" in output
        assert "Software developers" in output
        assert "Create tasks" in output
        assert "Task CRUD" in output
        assert "Response time" in output
        assert "Web-based" in output
    
    def test_format_console_spec_empty_sections(self, formatter):
        """Test console formatting with empty sections."""
        spec = Specification(idea="Test idea")
        
        output = formatter.format_console_spec(spec)
        
        assert "Not specified" in output
    
    def test_format_markdown(self, formatter, sample_spec):
        """Test Markdown formatting."""
        md = formatter.format_markdown(sample_spec)
        
        assert "# Engineering Specification" in md
        assert "## Target Users" in md
        assert "## Core Use Cases" in md
        assert "## Functional Requirements" in md
        assert "## Non-Functional Requirements" in md
        assert "## Assumptions & Scope" in md
        assert "Build a task manager" in md
        assert "Software developers" in md
        assert "- [ ] Task CRUD" in md  # Checkboxes for requirements
    
    def test_format_markdown_empty_sections(self, formatter):
        """Test Markdown formatting with empty sections."""
        spec = Specification(idea="Test")
        
        md = formatter.format_markdown(spec)
        
        assert "*Not specified*" in md
    
    def test_save_markdown(self, formatter, sample_spec):
        """Test saving Markdown to file."""
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False) as f:
            filepath = f.name
        
        try:
            result_path = formatter.save_markdown(sample_spec, filepath)
            
            assert result_path.exists()
            content = result_path.read_text()
            assert "Engineering Specification" in content
        finally:
            Path(filepath).unlink(missing_ok=True)
    
    def test_print_spec(self, formatter, sample_spec):
        """Test printing specification to stream."""
        output = StringIO()
        
        formatter.print_spec(sample_spec, output)
        
        result = output.getvalue()
        assert "SPECIFICATION" in result
    
    def test_no_colors(self, formatter_no_color, sample_spec):
        """Test output without colors."""
        output = formatter_no_color.format_console_spec(sample_spec)
        
        # Should not contain ANSI codes
        assert "\033[" not in output


class TestColors:
    """Tests for Colors constants."""
    
    def test_reset_code(self):
        """Test reset code format."""
        assert Colors.RESET == "\033[0m"
    
    def test_color_codes_are_strings(self):
        """Test all color codes are strings."""
        assert isinstance(Colors.RED, str)
        assert isinstance(Colors.GREEN, str)
        assert isinstance(Colors.BLUE, str)
        assert isinstance(Colors.BOLD, str)
