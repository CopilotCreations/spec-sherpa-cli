"""Tests for LLM module."""

import pytest
from unittest.mock import MagicMock, patch

from src.llm import (
    LLMInterface,
    LLMProvider,
    MockLLMProvider,
    OpenAIProvider,
    create_llm_interface,
)
from src.models import Answer, Question, SpecDimension, Specification


class TestMockLLMProvider:
    """Tests for MockLLMProvider."""
    
    @pytest.fixture
    def provider(self):
        """Create mock provider."""
        return MockLLMProvider()
    
    def test_rephrase_question_returns_original(self, provider):
        """Test rephrase returns original text."""
        question = Question(
            id="q1",
            text="What is your idea?",
            dimension=SpecDimension.USERS,
        )
        
        result = provider.rephrase_question(question, "Some context")
        
        assert result == "What is your idea?"
    
    def test_summarize_answer_returns_original(self, provider):
        """Test summarize returns original text."""
        answer = Answer(
            question_id="q1",
            text="This is my answer",
            dimension=SpecDimension.USERS,
        )
        
        result = provider.summarize_answer(answer)
        
        assert result == "This is my answer"
    
    def test_generate_spec_summary(self, provider):
        """Test spec summary generation."""
        spec = Specification(idea="Build a todo app")
        
        result = provider.generate_spec_summary(spec)
        
        assert "Build a todo app" in result


class TestLLMInterface:
    """Tests for LLMInterface."""
    
    @pytest.fixture
    def interface(self):
        """Create interface with mock provider."""
        return LLMInterface(MockLLMProvider())
    
    def test_default_provider_is_mock(self):
        """Test default provider is MockLLMProvider."""
        interface = LLMInterface()
        
        assert isinstance(interface.provider, MockLLMProvider)
    
    def test_set_provider(self, interface):
        """Test setting a new provider."""
        new_provider = MockLLMProvider()
        
        interface.set_provider(new_provider)
        
        assert interface.provider is new_provider
    
    def test_rephrase_question(self, interface):
        """Test question rephrasing."""
        question = Question(
            id="q1",
            text="Original question",
            dimension=SpecDimension.USERS,
        )
        
        result = interface.rephrase_question(question, "context")
        
        assert result == "Original question"
    
    def test_rephrase_question_handles_exception(self):
        """Test graceful handling of provider exception."""
        mock_provider = MagicMock(spec=LLMProvider)
        mock_provider.rephrase_question.side_effect = Exception("API Error")
        
        interface = LLMInterface(mock_provider)
        question = Question(id="q1", text="Test", dimension=SpecDimension.USERS)
        
        result = interface.rephrase_question(question)
        
        assert result == "Test"
    
    def test_summarize_answer(self, interface):
        """Test answer summarization."""
        answer = Answer(
            question_id="q1",
            text="My answer",
            dimension=SpecDimension.USERS,
        )
        
        result = interface.summarize_answer(answer)
        
        assert result == "My answer"
    
    def test_summarize_answer_handles_exception(self):
        """Test graceful handling of provider exception."""
        mock_provider = MagicMock(spec=LLMProvider)
        mock_provider.summarize_answer.side_effect = Exception("API Error")
        
        interface = LLMInterface(mock_provider)
        answer = Answer(question_id="q1", text="Answer", dimension=SpecDimension.USERS)
        
        result = interface.summarize_answer(answer)
        
        assert result == "Answer"
    
    def test_generate_spec_summary(self, interface):
        """Test spec summary generation."""
        spec = Specification(idea="Test idea")
        
        result = interface.generate_spec_summary(spec)
        
        assert "Test idea" in result
    
    def test_generate_spec_summary_handles_exception(self):
        """Test graceful handling of provider exception."""
        mock_provider = MagicMock(spec=LLMProvider)
        mock_provider.generate_spec_summary.side_effect = Exception("API Error")
        
        interface = LLMInterface(mock_provider)
        spec = Specification(idea="My idea")
        
        result = interface.generate_spec_summary(spec)
        
        assert "My idea" in result


class TestOpenAIProvider:
    """Tests for OpenAIProvider."""
    
    def test_init_without_api_key(self):
        """Test initialization without API key."""
        with patch.dict("os.environ", {}, clear=True):
            provider = OpenAIProvider(api_key=None)
            assert provider.api_key is None
    
    def test_init_with_api_key(self):
        """Test initialization with API key."""
        provider = OpenAIProvider(api_key="test-key")
        
        assert provider.api_key == "test-key"
    
    def test_rephrase_without_api_key(self):
        """Test rephrase returns original without API key."""
        provider = OpenAIProvider(api_key=None)
        question = Question(id="q1", text="Original", dimension=SpecDimension.USERS)
        
        result = provider.rephrase_question(question, "context")
        
        assert result == "Original"
    
    def test_summarize_without_api_key(self):
        """Test summarize returns original without API key."""
        provider = OpenAIProvider(api_key=None)
        answer = Answer(question_id="q1", text="Short", dimension=SpecDimension.USERS)
        
        result = provider.summarize_answer(answer)
        
        assert result == "Short"
    
    def test_generate_summary_without_api_key(self):
        """Test summary generation without API key."""
        provider = OpenAIProvider(api_key=None)
        spec = Specification(idea="Test")
        
        result = provider.generate_spec_summary(spec)
        
        assert "Test" in result


class TestCreateLLMInterface:
    """Tests for create_llm_interface factory."""
    
    def test_create_without_openai(self):
        """Test creation without OpenAI."""
        interface = create_llm_interface(use_openai=False)
        
        assert isinstance(interface.provider, MockLLMProvider)
    
    def test_create_with_openai_no_key(self):
        """Test creation with OpenAI but no API key."""
        with patch.dict("os.environ", {}, clear=True):
            interface = create_llm_interface(use_openai=True)
            
            # Should fall back to mock
            assert isinstance(interface.provider, MockLLMProvider)
