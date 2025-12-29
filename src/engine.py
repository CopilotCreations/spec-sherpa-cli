"""Interrogation engine for Spec Whisperer.

This module contains the core interrogation loop that asks questions
and collects answers to build the specification.
"""

from typing import Callable, Optional, TextIO
import sys

from src.formatter import Colors, SpecificationFormatter, colorize
from src.llm import LLMInterface, create_llm_interface
from src.models import Answer, Question, SessionState, SpecDimension, Specification
from src.question_bank import QuestionBank
from src.scoring import AmbiguityTracker


# Default maximum questions before forcing completion
DEFAULT_MAX_QUESTIONS = 15

# Minimum questions before allowing early completion
MIN_QUESTIONS_BEFORE_COMPLETE = 3


class InterrogationEngine:
    """Core engine for the specification interrogation process.
    
    Manages the question-answer loop, tracks progress, and determines
    when the specification is complete.
    """
    
    def __init__(
        self,
        question_bank: QuestionBank | None = None,
        tracker: AmbiguityTracker | None = None,
        formatter: SpecificationFormatter | None = None,
        llm: LLMInterface | None = None,
        max_questions: int = DEFAULT_MAX_QUESTIONS,
        use_colors: bool = True,
    ) -> None:
        """Initialize the interrogation engine.
        
        Args:
            question_bank: Question bank to use. Creates default if None.
            tracker: Ambiguity tracker to use. Creates default if None.
            formatter: Formatter to use. Creates default if None.
            llm: LLM interface to use. Creates default if None.
            max_questions: Maximum questions to ask before completion.
            use_colors: Whether to use ANSI colors.
        """
        self.question_bank = question_bank or QuestionBank()
        self.tracker = tracker or AmbiguityTracker()
        self.formatter = formatter or SpecificationFormatter(use_colors=use_colors)
        self.llm = llm or create_llm_interface()
        self.max_questions = max_questions
        self.use_colors = use_colors
        
        self._session: Optional[SessionState] = None
        self._question_count = 0
    
    def _colorize(self, text: str, *codes: str) -> str:
        """Conditionally colorize text.
        
        Args:
            text: Text to colorize.
            *codes: Color codes to apply.
            
        Returns:
            Colorized text if colors enabled.
        """
        if self.use_colors:
            return colorize(text, *codes)
        return text
    
    def start_session(self, idea: str) -> SessionState:
        """Start a new interrogation session.
        
        Args:
            idea: The initial product idea from the user.
            
        Returns:
            The initialized session state.
        """
        self._session = SessionState(idea=idea)
        self._question_count = 0
        return self._session
    
    def get_session(self) -> Optional[SessionState]:
        """Get the current session state.
        
        Returns:
            Current session or None if not started.
        """
        return self._session
    
    def get_next_question(self) -> Optional[Question]:
        """Get the next question to ask.
        
        Returns:
            Next question or None if interrogation complete.
        """
        if self._session is None:
            return None
        
        # Check if we've hit the max questions
        if self._question_count >= self.max_questions:
            return None
        
        # Get dimension scores for question selection
        dimension_scores = {
            dim: self._session.dimension_scores[dim].score
            for dim in SpecDimension
        }
        
        question = self.question_bank.get_next_question(
            asked_ids=self._session.asked_questions,
            dimension_scores=dimension_scores,
        )
        
        if question:
            self._session.current_question = question
        
        return question
    
    def process_answer(self, answer_text: str) -> Answer | None:
        """Process a user's answer to the current question.
        
        Args:
            answer_text: The user's response text.
            
        Returns:
            The processed Answer object, or None if no current question.
        """
        if self._session is None or self._session.current_question is None:
            return None
        
        question = self._session.current_question
        
        # Create answer object
        answer = Answer(
            question_id=question.id,
            text=answer_text.strip(),
            dimension=question.dimension,
        )
        
        # Update session
        self._session.add_answer(answer)
        self._session.asked_questions.add(question.id)
        self._question_count += 1
        
        # Update dimension score
        self.tracker.update_dimension_score(self._session, answer)
        
        # Clear current question
        self._session.current_question = None
        
        return answer
    
    def should_continue(self) -> bool:
        """Check if the interrogation should continue.
        
        Returns:
            True if more questions should be asked.
        """
        if self._session is None:
            return False
        
        # Check maximum questions
        if self._question_count >= self.max_questions:
            return False
        
        # Check if we have more questions
        if self.get_next_question() is None:
            return False
        
        # Allow early completion if enough coverage
        if (self._question_count >= MIN_QUESTIONS_BEFORE_COMPLETE and
                self.tracker.is_ready_to_complete(self._session)):
            return False
        
        return True
    
    def can_complete_early(self) -> bool:
        """Check if user can choose to complete early.
        
        Returns:
            True if early completion is allowed.
        """
        if self._session is None:
            return False
        
        return (self._question_count >= MIN_QUESTIONS_BEFORE_COMPLETE and
                self.tracker.is_ready_to_complete(self._session, minimum_overall=0.4))
    
    def build_specification(self) -> Specification | None:
        """Build the final specification from session answers.
        
        Returns:
            The built Specification, or None if no session.
        """
        if self._session is None:
            return None
        
        return self.formatter.build_specification(self._session)
    
    def get_progress_display(self) -> str:
        """Get a formatted progress display.
        
        Returns:
            Formatted progress string.
        """
        if self._session is None:
            return ""
        
        return self.formatter.format_dimension_status(self._session)
    
    def run_interactive(
        self,
        idea: str,
        input_func: Callable[[], str] | None = None,
        output: TextIO | None = None,
    ) -> Specification:
        """Run the full interactive interrogation loop.
        
        Args:
            idea: The initial product idea.
            input_func: Function to get user input. Defaults to input().
            output: Output stream. Defaults to stdout.
            
        Returns:
            The completed Specification.
        """
        get_input = input_func or input
        out = output or sys.stdout
        
        # Start session
        self.start_session(idea)
        
        print(
            self._colorize("\n🚀 Starting specification process...\n", Colors.BOLD, Colors.CYAN),
            file=out,
        )
        print(f"Idea: {idea}\n", file=out)
        
        while self.should_continue():
            question = self.get_next_question()
            if question is None:
                break
            
            # Display progress
            print("\n" + "-" * 40, file=out)
            print(self.get_progress_display(), file=out)
            print("-" * 40, file=out)
            
            # Display question
            formatted_question = self.formatter.format_question(
                question.text,
                self._question_count + 1,
            )
            print(formatted_question, file=out)
            
            # Show early completion option
            if self.can_complete_early():
                hint = self._colorize(
                    "(Type 'done' to finish early)",
                    Colors.DIM,
                )
                print(hint, file=out)
            
            # Get answer
            print(self._colorize("\n> ", Colors.GREEN), end="", file=out)
            out.flush()
            
            try:
                answer_text = get_input()
            except (EOFError, KeyboardInterrupt):
                print("\n", file=out)
                break
            
            # Handle early completion
            if answer_text.strip().lower() == "done" and self.can_complete_early():
                break
            
            # Handle empty input
            if not answer_text.strip():
                print(
                    self._colorize("(Skipping this question)", Colors.DIM),
                    file=out,
                )
                self._session.asked_questions.add(question.id)  # type: ignore
                self._question_count += 1
                continue
            
            # Process answer
            self.process_answer(answer_text)
        
        # Build and display final specification
        spec = self.build_specification()
        if spec:
            print(self.formatter.format_console_spec(spec), file=out)
        
        return spec  # type: ignore


def create_engine(
    use_colors: bool = True,
    use_llm: bool = False,
    max_questions: int = DEFAULT_MAX_QUESTIONS,
) -> InterrogationEngine:
    """Factory function to create a configured engine.
    
    Args:
        use_colors: Whether to use ANSI colors.
        use_llm: Whether to enable LLM features.
        max_questions: Maximum questions to ask.
        
    Returns:
        Configured InterrogationEngine instance.
    """
    llm = create_llm_interface(use_openai=use_llm)
    formatter = SpecificationFormatter(use_colors=use_colors)
    
    return InterrogationEngine(
        formatter=formatter,
        llm=llm,
        max_questions=max_questions,
        use_colors=use_colors,
    )
