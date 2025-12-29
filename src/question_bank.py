"""Question bank containing canonical questions and metadata.

This module provides the set of clarifying questions organized by spec dimension.
"""

from src.models import Question, SpecDimension


# Canonical questions organized by dimension
QUESTIONS: list[Question] = [
    # Users dimension
    Question(
        id="users_primary",
        text="Who is the primary user of this product?",
        dimension=SpecDimension.USERS,
        priority=10,
        follow_up_keywords=["developer", "admin", "customer", "user"],
    ),
    Question(
        id="users_secondary",
        text="Are there any secondary users or stakeholders who will interact with this system?",
        dimension=SpecDimension.USERS,
        priority=7,
        follow_up_keywords=["admin", "manager", "support"],
    ),
    Question(
        id="users_technical_level",
        text="What is the technical expertise level of your target users?",
        dimension=SpecDimension.USERS,
        priority=5,
        follow_up_keywords=["technical", "non-technical", "developer"],
    ),
    Question(
        id="users_scale",
        text="How many users do you expect to use this product?",
        dimension=SpecDimension.USERS,
        priority=4,
    ),
    
    # Core use cases dimension
    Question(
        id="use_case_primary",
        text="What is the single most important thing a user should be able to do with this product?",
        dimension=SpecDimension.CORE_USE_CASES,
        priority=10,
    ),
    Question(
        id="use_case_workflow",
        text="Can you describe a typical workflow or user journey from start to finish?",
        dimension=SpecDimension.CORE_USE_CASES,
        priority=8,
    ),
    Question(
        id="use_case_frequency",
        text="What actions will users perform most frequently?",
        dimension=SpecDimension.CORE_USE_CASES,
        priority=6,
    ),
    Question(
        id="use_case_trigger",
        text="What triggers a user to start using this product?",
        dimension=SpecDimension.CORE_USE_CASES,
        priority=5,
    ),
    
    # Functional requirements dimension
    Question(
        id="func_must_have",
        text="What features are absolutely essential for the first version (MVP)?",
        dimension=SpecDimension.FUNCTIONAL_REQUIREMENTS,
        priority=10,
    ),
    Question(
        id="func_data",
        text="What data does the system need to store, process, or display?",
        dimension=SpecDimension.FUNCTIONAL_REQUIREMENTS,
        priority=8,
    ),
    Question(
        id="func_integrations",
        text="Does this product need to integrate with any external systems or APIs?",
        dimension=SpecDimension.FUNCTIONAL_REQUIREMENTS,
        priority=7,
        follow_up_keywords=["api", "database", "service"],
    ),
    Question(
        id="func_input_output",
        text="What inputs will the system accept and what outputs will it produce?",
        dimension=SpecDimension.FUNCTIONAL_REQUIREMENTS,
        priority=6,
    ),
    Question(
        id="func_nice_to_have",
        text="What features would be nice to have but aren't critical for launch?",
        dimension=SpecDimension.FUNCTIONAL_REQUIREMENTS,
        priority=4,
    ),
    
    # Non-functional requirements dimension
    Question(
        id="nfr_performance",
        text="What are your performance expectations (response time, throughput)?",
        dimension=SpecDimension.NON_FUNCTIONAL_REQUIREMENTS,
        priority=7,
    ),
    Question(
        id="nfr_availability",
        text="What availability or uptime requirements do you have?",
        dimension=SpecDimension.NON_FUNCTIONAL_REQUIREMENTS,
        priority=6,
    ),
    Question(
        id="nfr_security",
        text="What security requirements or compliance standards must be met?",
        dimension=SpecDimension.NON_FUNCTIONAL_REQUIREMENTS,
        priority=8,
        follow_up_keywords=["auth", "encryption", "compliance", "gdpr"],
    ),
    Question(
        id="nfr_scalability",
        text="How should the system scale as usage grows?",
        dimension=SpecDimension.NON_FUNCTIONAL_REQUIREMENTS,
        priority=5,
    ),
    
    # Assumptions and scope dimension
    Question(
        id="scope_out",
        text="What is explicitly out of scope for this project?",
        dimension=SpecDimension.ASSUMPTIONS_AND_SCOPE,
        priority=8,
    ),
    Question(
        id="scope_constraints",
        text="Are there any technical, budget, or timeline constraints?",
        dimension=SpecDimension.ASSUMPTIONS_AND_SCOPE,
        priority=7,
    ),
    Question(
        id="scope_assumptions",
        text="What assumptions are you making about the environment or users?",
        dimension=SpecDimension.ASSUMPTIONS_AND_SCOPE,
        priority=6,
    ),
    Question(
        id="scope_dependencies",
        text="Are there any external dependencies or prerequisites for this project?",
        dimension=SpecDimension.ASSUMPTIONS_AND_SCOPE,
        priority=5,
    ),
]


class QuestionBank:
    """Manages the collection of clarifying questions.
    
    Provides methods to retrieve questions based on dimension, priority,
    and whether they've been asked already.
    """
    
    def __init__(self, questions: list[Question] | None = None) -> None:
        """Initialize the question bank.
        
        Args:
            questions: Optional custom list of questions. Uses default if None.
        """
        self._questions = questions if questions is not None else QUESTIONS.copy()
        self._by_dimension: dict[SpecDimension, list[Question]] = {}
        self._by_id: dict[str, Question] = {}
        self._organize_questions()
    
    def _organize_questions(self) -> None:
        """Organize questions by dimension and ID for quick lookup."""
        for dim in SpecDimension:
            self._by_dimension[dim] = []
        
        for q in self._questions:
            self._by_dimension[q.dimension].append(q)
            self._by_id[q.id] = q
        
        # Sort by priority within each dimension
        for dim in SpecDimension:
            self._by_dimension[dim].sort(key=lambda x: x.priority, reverse=True)
    
    def get_by_dimension(self, dimension: SpecDimension) -> list[Question]:
        """Get all questions for a specific dimension, sorted by priority.
        
        Args:
            dimension: The spec dimension to get questions for.
            
        Returns:
            List of questions for the dimension, sorted by priority (high to low).
        """
        return self._by_dimension.get(dimension, [])
    
    def get_by_id(self, question_id: str) -> Question | None:
        """Get a question by its ID.
        
        Args:
            question_id: The unique ID of the question.
            
        Returns:
            The question if found, None otherwise.
        """
        return self._by_id.get(question_id)
    
    def get_next_question(
        self,
        asked_ids: set[str],
        dimension_scores: dict[SpecDimension, float],
    ) -> Question | None:
        """Get the next best question to ask.
        
        Selects a question from the least complete dimension that hasn't been asked.
        
        Args:
            asked_ids: Set of question IDs already asked.
            dimension_scores: Current completeness scores by dimension.
            
        Returns:
            The next question to ask, or None if all questions exhausted.
        """
        # Sort dimensions by score (lowest first) to prioritize incomplete ones
        sorted_dims = sorted(
            dimension_scores.items(),
            key=lambda x: (x[1], x[0].value),  # Sort by score, then name for stability
        )
        
        for dim, score in sorted_dims:
            if score >= 0.6:  # Skip dimensions that are complete enough
                continue
            
            for question in self._by_dimension.get(dim, []):
                if question.id not in asked_ids:
                    return question
        
        # If all priority dimensions are complete, check for any remaining questions
        for question in self._questions:
            if question.id not in asked_ids:
                return question
        
        return None
    
    def get_all_questions(self) -> list[Question]:
        """Get all questions in the bank.
        
        Returns:
            List of all questions.
        """
        return self._questions.copy()
    
    def count_by_dimension(self, dimension: SpecDimension) -> int:
        """Count questions for a dimension.
        
        Args:
            dimension: The spec dimension.
            
        Returns:
            Number of questions for the dimension.
        """
        return len(self._by_dimension.get(dimension, []))
