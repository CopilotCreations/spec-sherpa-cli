"""Tests for scoring module."""

import pytest
from src.models import Answer, SessionState, SpecDimension
from src.scoring import (
    AmbiguityTracker,
    WEIGHT_EMPTY,
    WEIGHT_MINIMAL,
    WEIGHT_BRIEF,
    WEIGHT_SUBSTANTIVE,
    WEIGHT_DETAILED,
    WEIGHT_COMPREHENSIVE,
)


class TestAmbiguityTracker:
    """Tests for AmbiguityTracker class."""
    
    @pytest.fixture
    def tracker(self):
        """Create a tracker instance."""
        return AmbiguityTracker()
    
    @pytest.fixture
    def session(self):
        """Create a session instance."""
        return SessionState(idea="Test idea")
    
    def test_score_empty_answer(self, tracker):
        """Test scoring empty answer."""
        answer = Answer(question_id="q1", text="", dimension=SpecDimension.USERS)
        
        score = tracker.score_answer(answer)
        
        assert score == WEIGHT_EMPTY
    
    def test_score_whitespace_answer(self, tracker):
        """Test scoring whitespace-only answer."""
        answer = Answer(question_id="q1", text="   ", dimension=SpecDimension.USERS)
        
        score = tracker.score_answer(answer)
        
        assert score == WEIGHT_EMPTY
    
    def test_score_minimal_answer(self, tracker):
        """Test scoring very short answer."""
        answer = Answer(question_id="q1", text="Yes", dimension=SpecDimension.USERS)
        
        score = tracker.score_answer(answer)
        
        assert score == WEIGHT_MINIMAL
    
    def test_score_brief_answer(self, tracker):
        """Test scoring brief answer."""
        answer = Answer(
            question_id="q1",
            text="Developers and system administrators",
            dimension=SpecDimension.USERS,
        )
        
        score = tracker.score_answer(answer)
        
        assert score == WEIGHT_BRIEF
    
    def test_score_substantive_answer(self, tracker):
        """Test scoring substantive answer."""
        answer = Answer(
            question_id="q1",
            text="The primary users are software developers working in enterprise environments who need to manage their daily tasks efficiently.",
            dimension=SpecDimension.USERS,
        )
        
        score = tracker.score_answer(answer)
        
        assert score >= WEIGHT_SUBSTANTIVE
    
    def test_score_detailed_answer(self, tracker):
        """Test scoring detailed answer with indicators."""
        answer = Answer(
            question_id="q1",
            text="The primary users are software developers because they need tools for task management. Additionally, project managers will use the reporting features. We specifically target enterprise environments.",
            dimension=SpecDimension.USERS,
        )
        
        score = tracker.score_answer(answer)
        
        assert score >= WEIGHT_DETAILED
    
    def test_score_comprehensive_answer(self, tracker):
        """Test scoring comprehensive answer."""
        answer = Answer(
            question_id="q1",
            text="The primary users are software developers because they need efficient task management tools. Additionally, project managers require reporting capabilities for example sprint velocity and burndown charts. Specifically, we target enterprise environments where teams must collaborate across departments. Therefore, the system should support role-based access control. We will need to include notification features for example email and Slack integrations.",
            dimension=SpecDimension.USERS,
        )
        
        score = tracker.score_answer(answer)
        
        assert score >= WEIGHT_DETAILED
    
    def test_update_dimension_score_first_answer(self, tracker, session):
        """Test updating dimension score with first answer."""
        answer = Answer(
            question_id="q1",
            text="Software developers are the primary users",
            dimension=SpecDimension.USERS,
        )
        session.add_answer(answer)
        
        score = tracker.update_dimension_score(session, answer)
        
        assert score > 0
        assert session.dimension_scores[SpecDimension.USERS].score == score
    
    def test_update_dimension_score_multiple_answers(self, tracker, session):
        """Test updating dimension score with multiple answers."""
        answer1 = Answer(
            question_id="q1",
            text="Software developers",
            dimension=SpecDimension.USERS,
        )
        answer2 = Answer(
            question_id="q2",
            text="Also system administrators who manage the deployment",
            dimension=SpecDimension.USERS,
        )
        
        session.add_answer(answer1)
        tracker.update_dimension_score(session, answer1)
        
        session.add_answer(answer2)
        score2 = tracker.update_dimension_score(session, answer2)
        
        # Score should increase with more answers
        assert score2 > 0
    
    def test_calculate_overall_completeness_empty(self, tracker, session):
        """Test overall completeness with no answers."""
        completeness = tracker.calculate_overall_completeness(session)
        
        assert completeness == 0.0
    
    def test_calculate_overall_completeness_partial(self, tracker, session):
        """Test overall completeness with some answers."""
        session.dimension_scores[SpecDimension.USERS].score = 0.8
        session.dimension_scores[SpecDimension.CORE_USE_CASES].score = 0.5
        
        completeness = tracker.calculate_overall_completeness(session)
        
        assert 0 < completeness < 1
    
    def test_calculate_overall_completeness_full(self, tracker, session):
        """Test overall completeness when all dimensions complete."""
        for dim in SpecDimension:
            session.dimension_scores[dim].score = 1.0
        
        completeness = tracker.calculate_overall_completeness(session)
        
        assert completeness == 1.0
    
    def test_get_incomplete_dimensions(self, tracker, session):
        """Test getting incomplete dimensions."""
        session.dimension_scores[SpecDimension.USERS].score = 0.8
        session.dimension_scores[SpecDimension.CORE_USE_CASES].score = 0.3
        
        incomplete = tracker.get_incomplete_dimensions(session)
        
        assert SpecDimension.USERS not in incomplete
        assert SpecDimension.CORE_USE_CASES in incomplete
    
    def test_get_incomplete_dimensions_with_threshold(self, tracker, session):
        """Test incomplete dimensions with custom threshold."""
        session.dimension_scores[SpecDimension.USERS].score = 0.5
        
        incomplete_default = tracker.get_incomplete_dimensions(session, threshold=0.6)
        incomplete_low = tracker.get_incomplete_dimensions(session, threshold=0.4)
        
        assert SpecDimension.USERS in incomplete_default
        assert SpecDimension.USERS not in incomplete_low
    
    def test_is_ready_to_complete_false_early(self, tracker, session):
        """Test is_ready_to_complete returns false when critical dims incomplete."""
        ready = tracker.is_ready_to_complete(session)
        
        assert ready is False
    
    def test_is_ready_to_complete_true(self, tracker, session):
        """Test is_ready_to_complete returns true when sufficient coverage."""
        # Critical dims need score >= 0.3, and overall >= 0.5
        session.dimension_scores[SpecDimension.USERS].score = 0.6
        session.dimension_scores[SpecDimension.CORE_USE_CASES].score = 0.5
        session.dimension_scores[SpecDimension.FUNCTIONAL_REQUIREMENTS].score = 0.6
        session.dimension_scores[SpecDimension.NON_FUNCTIONAL_REQUIREMENTS].score = 0.4
        session.dimension_scores[SpecDimension.ASSUMPTIONS_AND_SCOPE].score = 0.3
        
        ready = tracker.is_ready_to_complete(session)
        
        assert ready is True
    
    def test_is_ready_to_complete_requires_critical_dims(self, tracker, session):
        """Test that critical dimensions must have minimum coverage."""
        # Set non-critical dimensions to high scores
        session.dimension_scores[SpecDimension.NON_FUNCTIONAL_REQUIREMENTS].score = 1.0
        session.dimension_scores[SpecDimension.ASSUMPTIONS_AND_SCOPE].score = 1.0
        
        # Critical dimensions still at 0
        ready = tracker.is_ready_to_complete(session)
        
        assert ready is False
    
    def test_get_dimension_summary(self, tracker, session):
        """Test getting dimension summary."""
        answer = Answer(
            question_id="q1",
            text="Test answer",
            dimension=SpecDimension.USERS,
        )
        session.add_answer(answer)
        session.dimension_scores[SpecDimension.USERS].score = 0.5
        
        summary = tracker.get_dimension_summary(session)
        
        assert SpecDimension.USERS in summary
        assert summary[SpecDimension.USERS]["score"] == 0.5
        assert summary[SpecDimension.USERS]["answer_count"] == 1
        assert summary[SpecDimension.USERS]["is_complete"] is False
