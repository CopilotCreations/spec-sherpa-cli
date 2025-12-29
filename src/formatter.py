"""Specification formatter module.

This module handles rendering the final specification in various formats.
"""

from datetime import datetime
from pathlib import Path
from typing import TextIO

from src.models import SessionState, SpecDimension, Specification


# ANSI color codes
class Colors:
    """ANSI color codes for terminal output."""
    
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_RED = "\033[41m"


def colorize(text: str, *codes: str) -> str:
    """Apply ANSI color codes to text.
    
    Args:
        text: The text to colorize.
        *codes: ANSI color codes to apply.
        
    Returns:
        Colorized text string.
    """
    return "".join(codes) + text + Colors.RESET


class SpecificationFormatter:
    """Formats specifications for console and file output."""
    
    def __init__(self, use_colors: bool = True) -> None:
        """Initialize the formatter.
        
        Args:
            use_colors: Whether to use ANSI colors in output.
        """
        self.use_colors = use_colors
    
    def _c(self, text: str, *codes: str) -> str:
        """Conditionally colorize text.
        
        Args:
            text: The text to colorize.
            *codes: ANSI color codes to apply.
            
        Returns:
            Colorized text if colors enabled, otherwise plain text.
        """
        if self.use_colors:
            return colorize(text, *codes)
        return text
    
    def build_specification(self, session: SessionState) -> Specification:
        """Build a Specification from session answers.
        
        Args:
            session: The session state with all answers.
            
        Returns:
            A structured Specification object.
        """
        spec = Specification(idea=session.idea)
        
        for answer in session.answers:
            text = answer.text.strip()
            if not text:
                continue
            
            if answer.dimension == SpecDimension.USERS:
                spec.users.append(text)
            elif answer.dimension == SpecDimension.CORE_USE_CASES:
                spec.core_use_cases.append(text)
            elif answer.dimension == SpecDimension.FUNCTIONAL_REQUIREMENTS:
                spec.functional_requirements.append(text)
            elif answer.dimension == SpecDimension.NON_FUNCTIONAL_REQUIREMENTS:
                spec.non_functional_requirements.append(text)
            elif answer.dimension == SpecDimension.ASSUMPTIONS_AND_SCOPE:
                spec.assumptions_and_scope.append(text)
        
        return spec
    
    def format_progress_bar(
        self,
        score: float,
        width: int = 20,
        label: str = "",
    ) -> str:
        """Format a progress bar for console display.
        
        Args:
            score: Score between 0.0 and 1.0.
            width: Width of the progress bar.
            label: Optional label to display.
            
        Returns:
            Formatted progress bar string.
        """
        filled = int(score * width)
        empty = width - filled
        
        bar = "█" * filled + "░" * empty
        percentage = f"{int(score * 100):3d}%"
        
        if self.use_colors:
            if score >= 0.6:
                bar = colorize(bar, Colors.GREEN)
            elif score >= 0.3:
                bar = colorize(bar, Colors.YELLOW)
            else:
                bar = colorize(bar, Colors.RED)
        
        if label:
            return f"{label}: [{bar}] {percentage}"
        return f"[{bar}] {percentage}"
    
    def format_dimension_status(
        self,
        session: SessionState,
    ) -> str:
        """Format the status of all dimensions.
        
        Args:
            session: The session state.
            
        Returns:
            Formatted string showing dimension status.
        """
        lines = [self._c("Specification Progress:", Colors.BOLD, Colors.CYAN)]
        
        dimension_labels = {
            SpecDimension.USERS: "Users",
            SpecDimension.CORE_USE_CASES: "Use Cases",
            SpecDimension.FUNCTIONAL_REQUIREMENTS: "Functional Req.",
            SpecDimension.NON_FUNCTIONAL_REQUIREMENTS: "Non-Functional",
            SpecDimension.ASSUMPTIONS_AND_SCOPE: "Scope & Assumptions",
        }
        
        for dim in SpecDimension:
            score = session.dimension_scores[dim].score
            label = f"  {dimension_labels[dim]:20}"
            lines.append(self.format_progress_bar(score, width=15, label=label))
        
        return "\n".join(lines)
    
    def format_question(self, question_text: str, question_num: int) -> str:
        """Format a question for console display.
        
        Args:
            question_text: The question to display.
            question_num: The question number.
            
        Returns:
            Formatted question string.
        """
        header = self._c(f"Question {question_num}:", Colors.BOLD, Colors.YELLOW)
        text = self._c(question_text, Colors.WHITE)
        return f"\n{header}\n{text}"
    
    def format_console_spec(self, spec: Specification) -> str:
        """Format specification for console output.
        
        Args:
            spec: The specification to format.
            
        Returns:
            Formatted specification string.
        """
        lines = [
            "",
            self._c("=" * 60, Colors.CYAN),
            self._c("  GENERATED SPECIFICATION  ", Colors.BOLD, Colors.CYAN),
            self._c("=" * 60, Colors.CYAN),
            "",
        ]
        
        # Original Idea
        lines.append(self._c("📋 ORIGINAL IDEA:", Colors.BOLD, Colors.MAGENTA))
        lines.append(f"   {spec.idea}")
        lines.append("")
        
        # Users
        lines.append(self._c("👥 TARGET USERS:", Colors.BOLD, Colors.GREEN))
        if spec.users:
            for user in spec.users:
                lines.append(f"   • {user}")
        else:
            lines.append(self._c("   (Not specified)", Colors.DIM))
        lines.append("")
        
        # Core Use Cases
        lines.append(self._c("🎯 CORE USE CASES:", Colors.BOLD, Colors.BLUE))
        if spec.core_use_cases:
            for uc in spec.core_use_cases:
                lines.append(f"   • {uc}")
        else:
            lines.append(self._c("   (Not specified)", Colors.DIM))
        lines.append("")
        
        # Functional Requirements
        lines.append(self._c("⚙️  FUNCTIONAL REQUIREMENTS:", Colors.BOLD, Colors.YELLOW))
        if spec.functional_requirements:
            for req in spec.functional_requirements:
                lines.append(f"   • {req}")
        else:
            lines.append(self._c("   (Not specified)", Colors.DIM))
        lines.append("")
        
        # Non-Functional Requirements
        lines.append(self._c("🔒 NON-FUNCTIONAL REQUIREMENTS:", Colors.BOLD, Colors.CYAN))
        if spec.non_functional_requirements:
            for req in spec.non_functional_requirements:
                lines.append(f"   • {req}")
        else:
            lines.append(self._c("   (Not specified)", Colors.DIM))
        lines.append("")
        
        # Assumptions and Scope
        lines.append(self._c("📐 ASSUMPTIONS & SCOPE:", Colors.BOLD, Colors.WHITE))
        if spec.assumptions_and_scope:
            for item in spec.assumptions_and_scope:
                lines.append(f"   • {item}")
        else:
            lines.append(self._c("   (Not specified)", Colors.DIM))
        
        lines.append("")
        lines.append(self._c("=" * 60, Colors.CYAN))
        
        return "\n".join(lines)
    
    def format_markdown(self, spec: Specification) -> str:
        """Format specification as Markdown.
        
        Args:
            spec: The specification to format.
            
        Returns:
            Markdown formatted string.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        lines = [
            "# Engineering Specification",
            "",
            f"*Generated: {timestamp}*",
            "",
            "---",
            "",
            "## Original Idea",
            "",
            spec.idea,
            "",
            "---",
            "",
            "## Target Users",
            "",
        ]
        
        if spec.users:
            for user in spec.users:
                lines.append(f"- {user}")
        else:
            lines.append("*Not specified*")
        
        lines.extend([
            "",
            "## Core Use Cases",
            "",
        ])
        
        if spec.core_use_cases:
            for i, uc in enumerate(spec.core_use_cases, 1):
                lines.append(f"{i}. {uc}")
        else:
            lines.append("*Not specified*")
        
        lines.extend([
            "",
            "## Functional Requirements",
            "",
        ])
        
        if spec.functional_requirements:
            for req in spec.functional_requirements:
                lines.append(f"- [ ] {req}")
        else:
            lines.append("*Not specified*")
        
        lines.extend([
            "",
            "## Non-Functional Requirements",
            "",
        ])
        
        if spec.non_functional_requirements:
            for req in spec.non_functional_requirements:
                lines.append(f"- {req}")
        else:
            lines.append("*Not specified*")
        
        lines.extend([
            "",
            "## Assumptions & Scope",
            "",
        ])
        
        if spec.assumptions_and_scope:
            for item in spec.assumptions_and_scope:
                lines.append(f"- {item}")
        else:
            lines.append("*Not specified*")
        
        lines.extend([
            "",
            "---",
            "",
            "*Generated by Spec Whisperer*",
        ])
        
        return "\n".join(lines)
    
    def save_markdown(self, spec: Specification, filepath: str | Path) -> Path:
        """Save specification as a Markdown file.
        
        Args:
            spec: The specification to save.
            filepath: Path to save the file.
            
        Returns:
            Path to the saved file.
        """
        path = Path(filepath)
        content = self.format_markdown(spec)
        path.write_text(content, encoding="utf-8")
        return path
    
    def print_spec(self, spec: Specification, output: TextIO | None = None) -> None:
        """Print specification to console or file.
        
        Args:
            spec: The specification to print.
            output: Optional output stream (defaults to stdout).
        """
        import sys
        out = output or sys.stdout
        formatted = self.format_console_spec(spec)
        print(formatted, file=out)
