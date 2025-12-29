"""Tests for question_bank module."""

import pytest
from src.models import Question, SpecDimension
from src.question_bank import QuestionBank, QUESTIONS


class TestQuestionBank:
    """Tests for QuestionBank class."""
    
    def test_default_initialization(self):
        """Test initialization with default questions."""
        bank = QuestionBank()
        
        assert len(bank.get_all_questions()) == len(QUESTIONS)
    
    def test_custom_initialization(self):
        """Test initialization with custom questions."""
        custom_questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS, priority=5),
            Question(id="q2", text="Q2", dimension=SpecDimension.CORE_USE_CASES, priority=3),
        ]
        
        bank = QuestionBank(questions=custom_questions)
        
        assert len(bank.get_all_questions()) == 2
    
    def test_get_by_dimension(self):
        """Test getting questions by dimension."""
        bank = QuestionBank()
        
        users_questions = bank.get_by_dimension(SpecDimension.USERS)
        
        assert len(users_questions) > 0
        assert all(q.dimension == SpecDimension.USERS for q in users_questions)
    
    def test_get_by_dimension_sorted_by_priority(self):
        """Test that questions are sorted by priority (high to low)."""
        custom_questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS, priority=3),
            Question(id="q2", text="Q2", dimension=SpecDimension.USERS, priority=10),
            Question(id="q3", text="Q3", dimension=SpecDimension.USERS, priority=5),
        ]
        
        bank = QuestionBank(questions=custom_questions)
        users_questions = bank.get_by_dimension(SpecDimension.USERS)
        
        assert users_questions[0].id == "q2"  # priority 10
        assert users_questions[1].id == "q3"  # priority 5
        assert users_questions[2].id == "q1"  # priority 3
    
    def test_get_by_id(self):
        """Test getting question by ID."""
        bank = QuestionBank()
        
        question = bank.get_by_id("users_primary")
        
        assert question is not None
        assert question.id == "users_primary"
    
    def test_get_by_id_not_found(self):
        """Test getting non-existent question by ID."""
        bank = QuestionBank()
        
        question = bank.get_by_id("nonexistent_id")
        
        assert question is None
    
    def test_get_next_question(self):
        """Test getting next best question."""
        custom_questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS, priority=10),
            Question(id="q2", text="Q2", dimension=SpecDimension.CORE_USE_CASES, priority=5),
        ]
        
        bank = QuestionBank(questions=custom_questions)
        
        dimension_scores = {dim: 0.0 for dim in SpecDimension}
        asked_ids: set[str] = set()
        
        question = bank.get_next_question(asked_ids, dimension_scores)
        
        assert question is not None
        assert question.id in ["q1", "q2"]
    
    def test_get_next_question_skips_asked(self):
        """Test that asked questions are skipped."""
        custom_questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS, priority=10),
            Question(id="q2", text="Q2", dimension=SpecDimension.USERS, priority=5),
        ]
        
        bank = QuestionBank(questions=custom_questions)
        
        dimension_scores = {dim: 0.0 for dim in SpecDimension}
        asked_ids = {"q1"}
        
        question = bank.get_next_question(asked_ids, dimension_scores)
        
        assert question is not None
        assert question.id == "q2"
    
    def test_get_next_question_prioritizes_incomplete_dimensions(self):
        """Test that incomplete dimensions are prioritized."""
        custom_questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS, priority=10),
            Question(id="q2", text="Q2", dimension=SpecDimension.CORE_USE_CASES, priority=10),
        ]
        
        bank = QuestionBank(questions=custom_questions)
        
        # Users is complete, core use cases is not
        dimension_scores = {dim: 0.0 for dim in SpecDimension}
        dimension_scores[SpecDimension.USERS] = 0.8  # Complete
        dimension_scores[SpecDimension.CORE_USE_CASES] = 0.2  # Incomplete
        
        asked_ids: set[str] = set()
        
        question = bank.get_next_question(asked_ids, dimension_scores)
        
        # Should pick from incomplete dimension
        assert question is not None
        assert question.id == "q2"
    
    def test_get_next_question_returns_none_when_exhausted(self):
        """Test that None is returned when all questions asked."""
        custom_questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS),
        ]
        
        bank = QuestionBank(questions=custom_questions)
        
        dimension_scores = {dim: 0.0 for dim in SpecDimension}
        asked_ids = {"q1"}
        
        question = bank.get_next_question(asked_ids, dimension_scores)
        
        assert question is None
    
    def test_count_by_dimension(self):
        """Test counting questions by dimension."""
        bank = QuestionBank()
        
        users_count = bank.count_by_dimension(SpecDimension.USERS)
        
        assert users_count > 0
    
    def test_get_by_dimension_empty(self):
        """Test getting from empty dimension."""
        custom_questions = [
            Question(id="q1", text="Q1", dimension=SpecDimension.USERS),
        ]
        
        bank = QuestionBank(questions=custom_questions)
        
        # No questions for this dimension
        result = bank.get_by_dimension(SpecDimension.CORE_USE_CASES)
        
        assert result == []


class TestDefaultQuestions:
    """Tests for default question set."""
    
    def test_all_dimensions_have_questions(self):
        """Verify all dimensions have at least one question."""
        bank = QuestionBank()
        
        for dim in SpecDimension:
            questions = bank.get_by_dimension(dim)
            assert len(questions) > 0, f"No questions for dimension {dim}"
    
    def test_all_questions_have_valid_ids(self):
        """Verify all questions have non-empty IDs."""
        for q in QUESTIONS:
            assert q.id, f"Question has empty ID: {q}"
            assert len(q.id) > 0
    
    def test_all_questions_have_valid_text(self):
        """Verify all questions have non-empty text."""
        for q in QUESTIONS:
            assert q.text, f"Question has empty text: {q.id}"
            assert len(q.text) > 0
    
    def test_question_ids_are_unique(self):
        """Verify all question IDs are unique."""
        ids = [q.id for q in QUESTIONS]
        
        assert len(ids) == len(set(ids)), "Duplicate question IDs found"
