"""CLI entrypoint for Spec Whisperer.

This module provides the command-line interface for the application.
"""

import argparse
import sys
from pathlib import Path

from src.engine import create_engine, DEFAULT_MAX_QUESTIONS
from src.formatter import Colors, colorize, SpecificationFormatter


def parse_args(args: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments.
    
    Args:
        args: Optional list of arguments. Uses sys.argv if None.
        
    Returns:
        Parsed arguments namespace.
    """
    parser = argparse.ArgumentParser(
        prog="spec-whisperer",
        description="Turn vague product ideas into structured engineering specifications.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  spec-whisperer
  spec-whisperer --no-color
  spec-whisperer --output spec.md
  spec-whisperer --max-questions 10
        """,
    )
    
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Save specification to Markdown file",
        metavar="FILE",
    )
    
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI colors in output",
    )
    
    parser.add_argument(
        "--max-questions",
        type=int,
        default=DEFAULT_MAX_QUESTIONS,
        help=f"Maximum questions to ask (default: {DEFAULT_MAX_QUESTIONS})",
        metavar="N",
    )
    
    parser.add_argument(
        "--use-llm",
        action="store_true",
        help="Enable LLM features (requires OPENAI_API_KEY)",
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )
    
    return parser.parse_args(args)


def print_banner(use_colors: bool = True) -> None:
    """Print the application banner.
    
    Args:
        use_colors: Whether to use ANSI colors.
    """
    banner = r"""
  ____                   __        ___     _                          
 / ___| _ __   ___  ___  \ \      / / |__ (_)___ _ __   ___ _ __ ___ _ __ 
 \___ \| '_ \ / _ \/ __|  \ \ /\ / /| '_ \| / __| '_ \ / _ \ '__/ _ \ '__|
  ___) | |_) |  __/ (__    \ V  V / | | | | \__ \ |_) |  __/ | |  __/ |   
 |____/| .__/ \___|\___|    \_/\_/  |_| |_|_|___/ .__/ \___|_|  \___|_|   
       |_|                                      |_|                      
    """
    
    if use_colors:
        print(colorize(banner, Colors.CYAN, Colors.BOLD))
        print(colorize("  Turn vague ideas into structured specs\n", Colors.DIM))
    else:
        print(banner)
        print("  Turn vague ideas into structured specs\n")


def get_initial_idea(use_colors: bool = True) -> str:
    """Prompt user for their initial product idea.
    
    Args:
        use_colors: Whether to use ANSI colors.
        
    Returns:
        The user's product idea.
    """
    prompt = "Describe your product idea in 1-3 sentences:"
    
    if use_colors:
        print(colorize(prompt, Colors.BOLD, Colors.YELLOW))
        print(colorize("> ", Colors.GREEN), end="")
    else:
        print(prompt)
        print("> ", end="")
    
    sys.stdout.flush()
    
    try:
        idea = input()
    except (EOFError, KeyboardInterrupt):
        print("\n")
        sys.exit(0)
    
    return idea.strip()


def main(args: list[str] | None = None) -> int:
    """Main entry point for the CLI.
    
    Args:
        args: Optional list of command-line arguments.
        
    Returns:
        Exit code (0 for success).
    """
    parsed = parse_args(args)
    use_colors = not parsed.no_color
    
    # Print banner
    print_banner(use_colors)
    
    # Get initial idea
    idea = get_initial_idea(use_colors)
    
    if not idea:
        error = "Error: Please provide a product idea."
        if use_colors:
            print(colorize(error, Colors.RED))
        else:
            print(error)
        return 1
    
    # Create and run engine
    engine = create_engine(
        use_colors=use_colors,
        use_llm=parsed.use_llm,
        max_questions=parsed.max_questions,
    )
    
    spec = engine.run_interactive(idea)
    
    # Save to file if requested
    if parsed.output and spec:
        formatter = SpecificationFormatter(use_colors=False)
        output_path = formatter.save_markdown(spec, parsed.output)
        
        msg = f"\n✅ Specification saved to: {output_path}"
        if use_colors:
            print(colorize(msg, Colors.GREEN))
        else:
            print(msg)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
