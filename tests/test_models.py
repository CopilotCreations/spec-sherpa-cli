"""Tests for models module."""

import pytest
from src.models import (
    Answer,
    DimensionScore,
    Question,
    SessionState,
    Specification,
    SpecDimension,
)


class TestSpecDimension:
    """Tests for SpecDimension enum."""
    
    def test_all_dimensions_exist(self):
        """Verify all expected dimensions exist."""
        assert SpecDimension.USERS.value == "users"
        assert SpecDimension.CORE_USE_CASES.value == "core_use_cases"
        assert SpecDimension.FUNCTIONAL_REQUIREMENTS.value == "functional_requirements"
        assert SpecDimension.NON_FUNCTIONAL_REQUIREMENTS.value == "non_functional_requirements"
        assert SpecDimension.ASSUMPTIONS_AND_SCOPE.value == "assumptions_and_scope"
    
    def test_dimension_count(self):
        """Verify correct number of dimensions."""
        assert len(SpecDimension) == 5


class TestQuestion:
    """Tests for Question dataclass."""
    
    def test_question_creation(self):
        """Test basic question creation."""
        q = Question(
            id="test_q",
            text="What is your idea?",
            dimension=SpecDimension.USERS,
            priority=5,
        )
        assert q.id == "test_q"
        assert q.text == "What is your idea?"
        assert q.dimension == SpecDimension.USERS
        assert q.priority == 5
        assert q.follow_up_keywords == []
    
    def test_question_with_keywords(self):
        """Test question with follow-up keywords."""
        q = Question(
            id="test_q",
            text="Who uses this?",
            dimension=SpecDimension.USERS,
            follow_up_keywords=["developer", "admin"],
        )
        assert q.follow_up_keywords == ["developer", "admin"]
    
    def test_question_hash_equality(self):
        """Test question hash and equality based on ID."""
        q1 = Question(id="same_id", text="Q1", dimension=SpecDimension.USERS)
        q2 = Question(id="same_id", text="Different text", dimension=SpecDimension.CORE_USE_CASES)
        q3 = Question(id="different_id", text="Q3", dimension=SpecDimension.USERS)
        
        assert q1 == q2
        assert q1 != q3
        assert hash(q1) == hash(q2)
        assert hash(q1) != hash(q3)
    
    def test_question_not_equal_to_non_question(self):
        """Test that Question is not equal to non-Question objects."""
        q = Question(id="test", text="Q", dimension=SpecDimension.USERS)
        assert q != "test"
        assert q != 123
        assert q != None


class TestAnswer:
    """Tests for Answer dataclass."""
    
    def test_answer_creation(self):
        """Test basic answer creation."""
        a = Answer(
            question_id="q1",
            text="Developers and admins",
            dimension=SpecDimension.USERS,
        )
        assert a.question_id == "q1"
        assert a.text == "Developers and admins"
        assert a.dimension == SpecDimension.USERS


class TestDimensionScore:
    """Tests for DimensionScore dataclass."""
    
    def test_dimension_score_creation(self):
        """Test basic creation."""
        ds = DimensionScore(dimension=SpecDimension.USERS)
        assert ds.dimension == SpecDimension.USERS
        assert ds.score == 0.0
        assert ds.answers == []
    
    def test_is_complete_property(self):
        """Test is_complete property."""
        ds = DimensionScore(dimension=SpecDimension.USERS, score=0.5)
        assert ds.is_complete is False
        
        ds.score = 0.6
        assert ds.is_complete is True
        
        ds.score = 1.0
        assert ds.is_complete is True


class TestSpecification:
    """Tests for Specification dataclass."""
    
    def test_specification_creation(self):
        """Test basic specification creation."""
        spec = Specification(idea="Build a todo app")
        assert spec.idea == "Build a todo app"
        assert spec.users == []
        assert spec.core_use_cases == []
        assert spec.functional_requirements == []
        assert spec.non_functional_requirements == []
        assert spec.assumptions_and_scope == []
    
    def test_specification_is_complete(self):
        """Test is_complete method."""
        spec = Specification(idea="Test")
        assert spec.is_complete() is False
        
        spec.users = ["Developers"]
        assert spec.is_complete() is False
        
        spec.core_use_cases = ["Create tasks"]
        assert spec.is_complete() is False
        
        spec.functional_requirements = ["Task CRUD"]
        assert spec.is_complete() is True
    
    def test_specification_to_dict(self):
        """Test to_dict method."""
        spec = Specification(
            idea="Test app",
            users=["Users"],
            core_use_cases=["Use case 1"],
            functional_requirements=["Req 1"],
            non_functional_requirements=["NFR 1"],
            assumptions_and_scope=["Assumption 1"],
        )
        
        result = spec.to_dict()
        
        assert result["idea"] == "Test app"
        assert result["users"] == ["Users"]
        assert result["core_use_cases"] == ["Use case 1"]
        assert result["functional_requirements"] == ["Req 1"]
        assert result["non_functional_requirements"] == ["NFR 1"]
        assert result["assumptions_and_scope"] == ["Assumption 1"]


class TestSessionState:
    """Tests for SessionState dataclass."""
    
    def test_session_state_creation(self):
        """Test basic session creation."""
        session = SessionState(idea="Test idea")
        assert session.idea == "Test idea"
        assert session.answers == []
        assert session.asked_questions == set()
        assert session.current_question is None
    
    def test_session_initializes_dimension_scores(self):
        """Test that dimension scores are initialized."""
        session = SessionState(idea="Test")
        
        assert len(session.dimension_scores) == 5
        for dim in SpecDimension:
            assert dim in session.dimension_scores
            assert session.dimension_scores[dim].dimension == dim
            assert session.dimension_scores[dim].score == 0.0
    
    def test_add_answer(self):
        """Test adding an answer."""
        session = SessionState(idea="Test")
        answer = Answer(
            question_id="q1",
            text="Test answer",
            dimension=SpecDimension.USERS,
        )
        
        session.add_answer(answer)
        
        assert len(session.answers) == 1
        assert session.answers[0] == answer
        assert len(session.dimension_scores[SpecDimension.USERS].answers) == 1
    
    def test_is_dimension_complete(self):
        """Test is_dimension_complete method."""
        session = SessionState(idea="Test")
        
        assert session.is_dimension_complete(SpecDimension.USERS) is False
        
        session.dimension_scores[SpecDimension.USERS].score = 0.7
        assert session.is_dimension_complete(SpecDimension.USERS) is True
    
    def test_all_dimensions_complete(self):
        """Test all_dimensions_complete method."""
        session = SessionState(idea="Test")
        
        assert session.all_dimensions_complete() is False
        
        # Set critical dimensions to complete
        session.dimension_scores[SpecDimension.USERS].score = 0.7
        assert session.all_dimensions_complete() is False
        
        session.dimension_scores[SpecDimension.CORE_USE_CASES].score = 0.6
        assert session.all_dimensions_complete() is False
        
        session.dimension_scores[SpecDimension.FUNCTIONAL_REQUIREMENTS].score = 0.8
        assert session.all_dimensions_complete() is True
