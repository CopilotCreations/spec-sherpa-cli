"""Data models for Spec Whisperer.

This module contains typed data structures used throughout the application.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class SpecDimension(Enum):
    """Enumeration of specification dimensions to track."""
    
    USERS = "users"
    CORE_USE_CASES = "core_use_cases"
    FUNCTIONAL_REQUIREMENTS = "functional_requirements"
    NON_FUNCTIONAL_REQUIREMENTS = "non_functional_requirements"
    ASSUMPTIONS_AND_SCOPE = "assumptions_and_scope"


@dataclass
class Question:
    """Represents a clarifying question for the user.
    
    Attributes:
        id: Unique identifier for the question.
        text: The question text to display.
        dimension: Which spec dimension this question addresses.
        priority: Question priority (higher = more important).
        follow_up_keywords: Keywords that trigger follow-up questions.
    """
    
    id: str
    text: str
    dimension: SpecDimension
    priority: int = 1
    follow_up_keywords: list[str] = field(default_factory=list)
    
    def __hash__(self) -> int:
        return hash(self.id)
    
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Question):
            return False
        return self.id == other.id


@dataclass
class Answer:
    """Represents a user's answer to a question.
    
    Attributes:
        question_id: ID of the question being answered.
        text: The user's response text.
        dimension: Which spec dimension this answer addresses.
    """
    
    question_id: str
    text: str
    dimension: SpecDimension


@dataclass
class DimensionScore:
    """Tracks completeness of a specification dimension.
    
    Attributes:
        dimension: The spec dimension being tracked.
        score: Completeness score (0.0 to 1.0).
        answers: List of answers for this dimension.
        is_complete: Whether the dimension is sufficiently answered.
    """
    
    dimension: SpecDimension
    score: float = 0.0
    answers: list[Answer] = field(default_factory=list)
    
    @property
    def is_complete(self) -> bool:
        """Check if dimension is sufficiently complete (score >= 0.6)."""
        return self.score >= 0.6


@dataclass
class Specification:
    """The complete structured specification.
    
    Attributes:
        idea: The original product idea.
        users: Target users description.
        core_use_cases: Primary use cases.
        functional_requirements: Functional requirements list.
        non_functional_requirements: Non-functional requirements (performance, security, etc.).
        assumptions_and_scope: Assumptions and scope boundaries.
    """
    
    idea: str
    users: list[str] = field(default_factory=list)
    core_use_cases: list[str] = field(default_factory=list)
    functional_requirements: list[str] = field(default_factory=list)
    non_functional_requirements: list[str] = field(default_factory=list)
    assumptions_and_scope: list[str] = field(default_factory=list)
    
    def is_complete(self) -> bool:
        """Check if all critical dimensions have at least one entry."""
        return all([
            len(self.users) > 0,
            len(self.core_use_cases) > 0,
            len(self.functional_requirements) > 0,
        ])
    
    def to_dict(self) -> dict:
        """Convert specification to dictionary format."""
        return {
            "idea": self.idea,
            "users": self.users,
            "core_use_cases": self.core_use_cases,
            "functional_requirements": self.functional_requirements,
            "non_functional_requirements": self.non_functional_requirements,
            "assumptions_and_scope": self.assumptions_and_scope,
        }


@dataclass
class SessionState:
    """Tracks the state of an interrogation session.
    
    Attributes:
        idea: The original product idea.
        answers: All collected answers.
        dimension_scores: Scores for each dimension.
        asked_questions: Set of question IDs already asked.
        current_question: The current question being asked.
    """
    
    idea: str
    answers: list[Answer] = field(default_factory=list)
    dimension_scores: dict[SpecDimension, DimensionScore] = field(default_factory=dict)
    asked_questions: set[str] = field(default_factory=set)
    current_question: Optional[Question] = None
    
    def __post_init__(self) -> None:
        """Initialize dimension scores for all dimensions."""
        if not self.dimension_scores:
            for dim in SpecDimension:
                self.dimension_scores[dim] = DimensionScore(dimension=dim)
    
    def add_answer(self, answer: Answer) -> None:
        """Add an answer and update dimension score."""
        self.answers.append(answer)
        self.dimension_scores[answer.dimension].answers.append(answer)
    
    def is_dimension_complete(self, dimension: SpecDimension) -> bool:
        """Check if a specific dimension is complete."""
        return self.dimension_scores[dimension].is_complete
    
    def all_dimensions_complete(self) -> bool:
        """Check if all critical dimensions are complete."""
        critical_dimensions = [
            SpecDimension.USERS,
            SpecDimension.CORE_USE_CASES,
            SpecDimension.FUNCTIONAL_REQUIREMENTS,
        ]
        return all(
            self.dimension_scores[dim].is_complete 
            for dim in critical_dimensions
        )
