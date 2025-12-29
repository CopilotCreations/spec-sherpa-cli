"""Tests for main module (CLI)."""

import pytest
from io import StringIO
from unittest.mock import patch, MagicMock
import sys

from src.main import parse_args, print_banner, get_initial_idea, main


class TestParseArgs:
    """Tests for argument parsing."""
    
    def test_default_args(self):
        """Test default argument values."""
        args = parse_args([])
        
        assert args.output is None
        assert args.no_color is False
        assert args.max_questions == 15
        assert args.use_llm is False
    
    def test_output_flag(self):
        """Test output flag parsing."""
        args = parse_args(["-o", "spec.md"])
        assert args.output == "spec.md"
        
        args = parse_args(["--output", "output.md"])
        assert args.output == "output.md"
    
    def test_no_color_flag(self):
        """Test no-color flag parsing."""
        args = parse_args(["--no-color"])
        
        assert args.no_color is True
    
    def test_max_questions_flag(self):
        """Test max-questions flag parsing."""
        args = parse_args(["--max-questions", "10"])
        
        assert args.max_questions == 10
    
    def test_use_llm_flag(self):
        """Test use-llm flag parsing."""
        args = parse_args(["--use-llm"])
        
        assert args.use_llm is True
    
    def test_combined_args(self):
        """Test multiple arguments together."""
        args = parse_args([
            "-o", "output.md",
            "--no-color",
            "--max-questions", "20",
            "--use-llm",
        ])
        
        assert args.output == "output.md"
        assert args.no_color is True
        assert args.max_questions == 20
        assert args.use_llm is True


class TestPrintBanner:
    """Tests for banner printing."""
    
    def test_print_banner_with_colors(self, capsys):
        """Test banner prints with colors."""
        print_banner(use_colors=True)
        
        captured = capsys.readouterr()
        assert "vague ideas" in captured.out
        assert "specs" in captured.out
    
    def test_print_banner_without_colors(self, capsys):
        """Test banner prints without colors."""
        print_banner(use_colors=False)
        
        captured = capsys.readouterr()
        assert "vague ideas" in captured.out
        assert "\033[" not in captured.out  # No ANSI codes


class TestGetInitialIdea:
    """Tests for getting initial idea."""
    
    def test_get_idea_returns_input(self):
        """Test getting idea from input."""
        with patch("builtins.input", return_value="Build a todo app"):
            idea = get_initial_idea(use_colors=False)
        
        assert idea == "Build a todo app"
    
    def test_get_idea_strips_whitespace(self):
        """Test idea is stripped of whitespace."""
        with patch("builtins.input", return_value="  Build a todo app  "):
            idea = get_initial_idea(use_colors=False)
        
        assert idea == "Build a todo app"


class TestMain:
    """Tests for main entry point."""
    
    def test_main_empty_idea_returns_error(self, capsys):
        """Test main returns error code for empty idea."""
        with patch("builtins.input", return_value=""):
            result = main(["--no-color"])
        
        assert result == 1
        captured = capsys.readouterr()
        assert "Error" in captured.out
    
    def test_main_runs_successfully(self, capsys, tmp_path):
        """Test main runs successfully with valid input."""
        output_file = tmp_path / "spec.md"
        
        # Mock input to provide idea and answers
        inputs = iter([
            "Build a task manager",  # Initial idea
            "Developers",            # Answer 1
            "Create tasks",          # Answer 2
            "done",                  # Early completion
        ])
        
        with patch("builtins.input", side_effect=lambda: next(inputs)):
            result = main([
                "--no-color",
                "--max-questions", "3",
                "-o", str(output_file),
            ])
        
        assert result == 0
    
    def test_main_without_output_file(self, capsys):
        """Test main runs without saving to file."""
        inputs = iter([
            "Build an app",
            "Users",
            "done",
        ])
        
        with patch("builtins.input", side_effect=lambda: next(inputs)):
            result = main([
                "--no-color",
                "--max-questions", "2",
            ])
        
        assert result == 0
