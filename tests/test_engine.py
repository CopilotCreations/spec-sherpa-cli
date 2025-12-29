"""Tests for engine module."""

import pytest
from io import StringIO
from unittest.mock import MagicMock

from src.engine import InterrogationEngine, create_engine, DEFAULT_MAX_QUESTIONS
from src.formatter import SpecificationFormatter
from src.llm import LLMInterface, MockLLMProvider
from src.models import Question, SessionState, SpecDimension, Specification
from src.question_bank import QuestionBank
from src.scoring import AmbiguityTracker


class TestInterrogationEngine:
    """Tests for InterrogationEngine class."""
    
    @pytest.fixture
    def engine(self):
        """Create an engine instance."""
        return InterrogationEngine(use_colors=False)
    
    @pytest.fixture
    def custom_engine(self):
        """Create engine with custom question bank."""
        questions = [
            Question(id="q1", text="Who are users?", dimension=SpecDimension.USERS, priority=10),
            Question(id="q2", text="What do they do?", dimension=SpecDimension.CORE_USE_CASES, priority=9),
            Question(id="q3", text="What features?", dimension=SpecDimension.FUNCTIONAL_REQUIREMENTS, priority=8),
        ]
        bank = QuestionBank(questions=questions)
        return InterrogationEngine(question_bank=bank, use_colors=False, max_questions=5)
    
    def test_initialization(self, engine):
        """Test engine initialization."""
        assert engine.question_bank is not None
        assert engine.tracker is not None
        assert engine.formatter is not None
        assert engine.llm is not None
        assert engine.max_questions == DEFAULT_MAX_QUESTIONS
    
    def test_start_session(self, engine):
        """Test starting a session."""
        session = engine.start_session("Build a todo app")
        
        assert session is not None
        assert session.idea == "Build a todo app"
        assert len(session.answers) == 0
    
    def test_get_session_returns_none_before_start(self, engine):
        """Test get_session returns None before start."""
        assert engine.get_session() is None
    
    def test_get_session_returns_session_after_start(self, engine):
        """Test get_session returns session after start."""
        engine.start_session("Test")
        
        session = engine.get_session()
        
        assert session is not None
        assert session.idea == "Test"
    
    def test_get_next_question(self, custom_engine):
        """Test getting next question."""
        custom_engine.start_session("Test idea")
        
        question = custom_engine.get_next_question()
        
        assert question is not None
        assert question.id in ["q1", "q2", "q3"]
    
    def test_get_next_question_none_before_start(self, engine):
        """Test get_next_question returns None before session start."""
        question = engine.get_next_question()
        
        assert question is None
    
    def test_get_next_question_respects_max(self):
        """Test that max_questions is respected."""
        questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS),
            Question(id="q2", text="Q2", dimension=SpecDimension.USERS),
        ]
        engine = InterrogationEngine(
            question_bank=QuestionBank(questions=questions),
            max_questions=1,
            use_colors=False,
        )
        engine.start_session("Test")
        
        # Get and answer first question
        q1 = engine.get_next_question()
        engine.process_answer("Answer 1")
        
        # Should return None due to max
        q2 = engine.get_next_question()
        assert q2 is None
    
    def test_process_answer(self, custom_engine):
        """Test processing an answer."""
        custom_engine.start_session("Test")
        custom_engine.get_next_question()
        
        answer = custom_engine.process_answer("My answer text")
        
        assert answer is not None
        assert answer.text == "My answer text"
    
    def test_process_answer_none_without_question(self, engine):
        """Test process_answer returns None without current question."""
        engine.start_session("Test")
        
        answer = engine.process_answer("Answer")
        
        assert answer is None
    
    def test_process_answer_updates_session(self, custom_engine):
        """Test that processing answer updates session state."""
        custom_engine.start_session("Test")
        question = custom_engine.get_next_question()
        
        custom_engine.process_answer("My answer")
        
        session = custom_engine.get_session()
        assert len(session.answers) == 1
        assert question.id in session.asked_questions
    
    def test_should_continue_false_before_start(self, engine):
        """Test should_continue is False before session start."""
        assert engine.should_continue() is False
    
    def test_should_continue_true_at_start(self, custom_engine):
        """Test should_continue is True at session start."""
        custom_engine.start_session("Test")
        
        assert custom_engine.should_continue() is True
    
    def test_should_continue_false_when_exhausted(self):
        """Test should_continue is False when questions exhausted."""
        questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS),
        ]
        engine = InterrogationEngine(
            question_bank=QuestionBank(questions=questions),
            use_colors=False,
        )
        engine.start_session("Test")
        engine.get_next_question()
        engine.process_answer("Answer")
        
        assert engine.should_continue() is False
    
    def test_can_complete_early_false_initially(self, custom_engine):
        """Test early completion is not allowed initially."""
        custom_engine.start_session("Test")
        
        assert custom_engine.can_complete_early() is False
    
    def test_build_specification(self, custom_engine):
        """Test building specification."""
        custom_engine.start_session("Build a todo app")
        custom_engine.get_next_question()
        custom_engine.process_answer("Developers")
        custom_engine.get_next_question()
        custom_engine.process_answer("Create tasks")
        
        spec = custom_engine.build_specification()
        
        assert spec is not None
        assert spec.idea == "Build a todo app"
    
    def test_build_specification_none_without_session(self, engine):
        """Test build_specification returns None without session."""
        spec = engine.build_specification()
        
        assert spec is None
    
    def test_get_progress_display(self, custom_engine):
        """Test progress display."""
        custom_engine.start_session("Test")
        
        display = custom_engine.get_progress_display()
        
        assert "Progress" in display
    
    def test_get_progress_display_empty_without_session(self, engine):
        """Test progress display is empty without session."""
        display = engine.get_progress_display()
        
        assert display == ""
    
    def test_run_interactive(self, custom_engine):
        """Test interactive run with mock input."""
        answers = iter(["Developers", "Create tasks", "Task CRUD", "done"])
        
        def mock_input():
            return next(answers)
        
        output = StringIO()
        
        spec = custom_engine.run_interactive(
            "Build a todo app",
            input_func=mock_input,
            output=output,
        )
        
        assert spec is not None
        assert spec.idea == "Build a todo app"
    
    def test_run_interactive_handles_empty_input(self):
        """Test interactive run handles empty input."""
        questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS, priority=10),
            Question(id="q2", text="Q2", dimension=SpecDimension.USERS, priority=5),
        ]
        engine = InterrogationEngine(
            question_bank=QuestionBank(questions=questions),
            max_questions=2,
            use_colors=False,
        )
        
        answers = iter(["", "Valid answer"])
        
        def mock_input():
            return next(answers)
        
        output = StringIO()
        
        spec = engine.run_interactive("Test", input_func=mock_input, output=output)
        
        assert spec is not None
        # Only the valid answer should be in spec
        assert len(spec.users) == 1


class TestCreateEngine:
    """Tests for create_engine factory function."""
    
    def test_create_with_defaults(self):
        """Test engine creation with defaults."""
        engine = create_engine()
        
        assert engine is not None
        assert engine.use_colors is True
        assert engine.max_questions == DEFAULT_MAX_QUESTIONS
    
    def test_create_without_colors(self):
        """Test engine creation without colors."""
        engine = create_engine(use_colors=False)
        
        assert engine.use_colors is False
    
    def test_create_with_custom_max_questions(self):
        """Test engine creation with custom max questions."""
        engine = create_engine(max_questions=10)
        
        assert engine.max_questions == 10
    
    def test_create_with_llm_disabled(self):
        """Test engine creation with LLM disabled."""
        engine = create_engine(use_llm=False)
        
        assert isinstance(engine.llm.provider, MockLLMProvider)
