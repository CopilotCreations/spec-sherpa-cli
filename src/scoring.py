"""Ambiguity tracking and scoring module.

This module tracks the completeness of specification dimensions
and calculates ambiguity scores based on user answers.
"""

from src.models import Answer, DimensionScore, SessionState, SpecDimension


# Minimum word count for an answer to be considered substantive
MIN_SUBSTANTIVE_WORDS = 3

# Weight multipliers for different answer qualities
WEIGHT_EMPTY = 0.0
WEIGHT_MINIMAL = 0.2
WEIGHT_BRIEF = 0.4
WEIGHT_SUBSTANTIVE = 0.6
WEIGHT_DETAILED = 0.8
WEIGHT_COMPREHENSIVE = 1.0

# Keywords that indicate comprehensive coverage
COMPREHENSIVE_INDICATORS = [
    "because", "therefore", "specifically", "including", "such as",
    "for example", "additionally", "however", "although", "must",
    "should", "will", "need", "require",
]


class AmbiguityTracker:
    """Tracks and scores the ambiguity/completeness of specifications.
    
    Calculates scores based on the quality and quantity of answers
    provided for each specification dimension.
    """
    
    def __init__(self) -> None:
        """Initialize the ambiguity tracker."""
        self._dimension_weights: dict[SpecDimension, float] = {
            SpecDimension.USERS: 1.0,
            SpecDimension.CORE_USE_CASES: 1.0,
            SpecDimension.FUNCTIONAL_REQUIREMENTS: 1.0,
            SpecDimension.NON_FUNCTIONAL_REQUIREMENTS: 0.8,
            SpecDimension.ASSUMPTIONS_AND_SCOPE: 0.6,
        }
    
    def score_answer(self, answer: Answer) -> float:
        """Calculate a quality score for a single answer.
        
        Args:
            answer: The answer to score.
            
        Returns:
            Score between 0.0 and 1.0 indicating answer quality.
        """
        text = answer.text.strip()
        
        if not text:
            return WEIGHT_EMPTY
        
        word_count = len(text.split())
        
        if word_count < MIN_SUBSTANTIVE_WORDS:
            return WEIGHT_MINIMAL
        
        if word_count < 10:
            return WEIGHT_BRIEF
        
        # Check for comprehensive indicators
        text_lower = text.lower()
        indicator_count = sum(
            1 for indicator in COMPREHENSIVE_INDICATORS
            if indicator in text_lower
        )
        
        if word_count >= 50 and indicator_count >= 2:
            return WEIGHT_COMPREHENSIVE
        
        if word_count >= 25 or indicator_count >= 1:
            return WEIGHT_DETAILED
        
        return WEIGHT_SUBSTANTIVE
    
    def update_dimension_score(
        self,
        session: SessionState,
        answer: Answer,
    ) -> float:
        """Update the score for a dimension based on a new answer.
        
        Args:
            session: The current session state.
            answer: The new answer to incorporate.
            
        Returns:
            The updated dimension score.
        """
        dimension = answer.dimension
        dim_score = session.dimension_scores[dimension]
        
        # Calculate new score based on all answers for this dimension
        if not dim_score.answers:
            new_score = self.score_answer(answer)
        else:
            # Average of all answer scores with diminishing returns
            total_score = sum(
                self.score_answer(a) for a in dim_score.answers
            )
            answer_count = len(dim_score.answers)
            # Diminishing returns: more answers help but with decreasing benefit
            new_score = min(1.0, total_score / max(answer_count, 1) + 0.1 * answer_count)
        
        dim_score.score = min(1.0, new_score)
        return dim_score.score
    
    def calculate_overall_completeness(self, session: SessionState) -> float:
        """Calculate overall specification completeness.
        
        Args:
            session: The current session state.
            
        Returns:
            Overall completeness score between 0.0 and 1.0.
        """
        weighted_sum = 0.0
        total_weight = 0.0
        
        for dim, weight in self._dimension_weights.items():
            score = session.dimension_scores[dim].score
            weighted_sum += score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def get_incomplete_dimensions(
        self,
        session: SessionState,
        threshold: float = 0.6,
    ) -> list[SpecDimension]:
        """Get list of dimensions that are below the completeness threshold.
        
        Args:
            session: The current session state.
            threshold: Minimum score to consider complete.
            
        Returns:
            List of incomplete dimensions, sorted by priority.
        """
        incomplete = []
        
        # Priority order for dimensions
        priority_order = [
            SpecDimension.USERS,
            SpecDimension.CORE_USE_CASES,
            SpecDimension.FUNCTIONAL_REQUIREMENTS,
            SpecDimension.NON_FUNCTIONAL_REQUIREMENTS,
            SpecDimension.ASSUMPTIONS_AND_SCOPE,
        ]
        
        for dim in priority_order:
            if session.dimension_scores[dim].score < threshold:
                incomplete.append(dim)
        
        return incomplete
    
    def is_ready_to_complete(
        self,
        session: SessionState,
        minimum_overall: float = 0.5,
    ) -> bool:
        """Check if the specification is ready to be finalized.
        
        Requires critical dimensions (Users, Use Cases, Functional Requirements)
        to be at least partially complete.
        
        Args:
            session: The current session state.
            minimum_overall: Minimum overall score to consider ready.
            
        Returns:
            True if ready to complete, False otherwise.
        """
        critical_dimensions = [
            SpecDimension.USERS,
            SpecDimension.CORE_USE_CASES,
            SpecDimension.FUNCTIONAL_REQUIREMENTS,
        ]
        
        # Check critical dimensions have at least some coverage
        for dim in critical_dimensions:
            if session.dimension_scores[dim].score < 0.3:
                return False
        
        # Check overall completeness
        overall = self.calculate_overall_completeness(session)
        return overall >= minimum_overall
    
    def get_dimension_summary(
        self,
        session: SessionState,
    ) -> dict[SpecDimension, dict[str, float | int | bool]]:
        """Get a summary of all dimension scores.
        
        Args:
            session: The current session state.
            
        Returns:
            Dictionary mapping dimensions to their score details.
        """
        summary = {}
        
        for dim in SpecDimension:
            dim_score = session.dimension_scores[dim]
            summary[dim] = {
                "score": dim_score.score,
                "answer_count": len(dim_score.answers),
                "is_complete": dim_score.is_complete,
            }
        
        return summary
