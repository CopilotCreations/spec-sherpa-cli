"""Optional LLM interface for enhanced functionality.

This module provides an interface for LLM integration to rephrase questions
or summarize answers. The core logic works without an LLM.
"""

import os
from abc import ABC, abstractmethod
from typing import Optional

from src.models import Answer, Question, Specification


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def rephrase_question(self, question: Question, context: str) -> str:
        """Rephrase a question based on context.
        
        Args:
            question: The original question.
            context: Context from previous answers.
            
        Returns:
            Rephrased question text.
        """
        pass
    
    @abstractmethod
    def summarize_answer(self, answer: Answer) -> str:
        """Summarize a user's answer.
        
        Args:
            answer: The answer to summarize.
            
        Returns:
            Summarized answer text.
        """
        pass
    
    @abstractmethod
    def generate_spec_summary(self, spec: Specification) -> str:
        """Generate an executive summary of the specification.
        
        Args:
            spec: The specification to summarize.
            
        Returns:
            Executive summary text.
        """
        pass


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing and fallback.
    
    Returns the original content with minimal transformation.
    """
    
    def rephrase_question(self, question: Question, context: str) -> str:
        """Return the original question text without modification.

        Args:
            question: The original question.
            context: Context from previous answers (unused in mock).

        Returns:
            The original question text unchanged.
        """
        return question.text

    def summarize_answer(self, answer: Answer) -> str:
        """Return the original answer text without modification.

        Args:
            answer: The answer to summarize.

        Returns:
            The original answer text unchanged.
        """
        return answer.text

    def generate_spec_summary(self, spec: Specification) -> str:
        """Generate a simple summary from the specification.

        Args:
            spec: The specification to summarize.

        Returns:
            A basic summary string containing the idea.
        """
        return f"Specification for: {spec.idea}"


class OpenAIProvider(LLMProvider):
    """OpenAI API provider for LLM functionality.
    
    Requires OPENAI_API_KEY environment variable.
    """
    
    def __init__(self, api_key: str | None = None, model: str = "gpt-3.5-turbo") -> None:
        """Initialize the OpenAI provider.
        
        Args:
            api_key: OpenAI API key. If None, reads from OPENAI_API_KEY env var.
            model: Model to use for completions.
        """
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model
        self._client: Optional[object] = None
    
    def _get_client(self) -> object:
        """Get or create the OpenAI client.

        Returns:
            The OpenAI client instance.

        Raises:
            ImportError: If the openai package is not installed.
        """
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("openai package required. Install with: pip install openai")
        return self._client
    
    def _complete(self, prompt: str, max_tokens: int = 150) -> str:
        """Make a completion request to OpenAI.
        
        Args:
            prompt: The prompt to complete.
            max_tokens: Maximum tokens in response.
            
        Returns:
            Completion text.
        """
        client = self._get_client()
        response = client.chat.completions.create(  # type: ignore
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.7,
        )
        return response.choices[0].message.content.strip()  # type: ignore
    
    def rephrase_question(self, question: Question, context: str) -> str:
        """Rephrase a question using OpenAI.

        Args:
            question: The original question to rephrase.
            context: Context from previous answers to inform rephrasing.

        Returns:
            Rephrased question text, or original text if API unavailable.
        """
        if not self.api_key:
            return question.text
        
        prompt = f"""Given this context about a product idea:
{context}

Rephrase this question to be more specific and relevant:
Original: {question.text}

Provide only the rephrased question, nothing else."""
        
        try:
            return self._complete(prompt)
        except Exception:
            return question.text
    
    def summarize_answer(self, answer: Answer) -> str:
        """Summarize an answer using OpenAI.

        Args:
            answer: The answer to summarize.

        Returns:
            Summarized answer text, or original if too short or API unavailable.
        """
        if not self.api_key or len(answer.text) < 50:
            return answer.text
        
        prompt = f"""Summarize this answer concisely while preserving key details:
{answer.text}

Provide only the summary, nothing else."""
        
        try:
            return self._complete(prompt)
        except Exception:
            return answer.text
    
    def generate_spec_summary(self, spec: Specification) -> str:
        """Generate a specification summary using OpenAI.

        Args:
            spec: The specification to summarize.

        Returns:
            Executive summary text, or basic summary if API unavailable.
        """
        if not self.api_key:
            return f"Specification for: {spec.idea}"
        
        prompt = f"""Generate a brief executive summary for this product specification:

Idea: {spec.idea}
Users: {', '.join(spec.users) if spec.users else 'Not specified'}
Core Use Cases: {', '.join(spec.core_use_cases) if spec.core_use_cases else 'Not specified'}
Key Requirements: {', '.join(spec.functional_requirements[:3]) if spec.functional_requirements else 'Not specified'}

Write 2-3 sentences summarizing the product vision."""
        
        try:
            return self._complete(prompt, max_tokens=200)
        except Exception:
            return f"Specification for: {spec.idea}"


class LLMInterface:
    """High-level interface for LLM operations.
    
    Provides a unified API that gracefully falls back to non-LLM behavior.
    """
    
    def __init__(self, provider: LLMProvider | None = None) -> None:
        """Initialize the LLM interface.
        
        Args:
            provider: LLM provider to use. If None, uses MockLLMProvider.
        """
        self._provider = provider or MockLLMProvider()
    
    @property
    def provider(self) -> LLMProvider:
        """Get the current LLM provider.

        Returns:
            The current LLM provider instance.
        """
        return self._provider
    
    def set_provider(self, provider: LLMProvider) -> None:
        """Set the LLM provider.
        
        Args:
            provider: The new provider to use.
        """
        self._provider = provider
    
    def rephrase_question(self, question: Question, context: str = "") -> str:
        """Rephrase a question for better context.
        
        Args:
            question: The question to rephrase.
            context: Optional context from previous answers.
            
        Returns:
            Rephrased question text.
        """
        try:
            return self._provider.rephrase_question(question, context)
        except Exception:
            return question.text
    
    def summarize_answer(self, answer: Answer) -> str:
        """Summarize a user's answer.
        
        Args:
            answer: The answer to summarize.
            
        Returns:
            Summarized answer text.
        """
        try:
            return self._provider.summarize_answer(answer)
        except Exception:
            return answer.text
    
    def generate_spec_summary(self, spec: Specification) -> str:
        """Generate an executive summary.
        
        Args:
            spec: The specification to summarize.
            
        Returns:
            Executive summary text.
        """
        try:
            return self._provider.generate_spec_summary(spec)
        except Exception:
            return f"Specification for: {spec.idea}"


def create_llm_interface(use_openai: bool = False) -> LLMInterface:
    """Factory function to create an LLM interface.
    
    Args:
        use_openai: Whether to attempt using OpenAI provider.
        
    Returns:
        Configured LLMInterface instance.
    """
    if use_openai and os.environ.get("OPENAI_API_KEY"):
        try:
            provider = OpenAIProvider()
            return LLMInterface(provider)
        except Exception:
            pass
    
    return LLMInterface(MockLLMProvider())
