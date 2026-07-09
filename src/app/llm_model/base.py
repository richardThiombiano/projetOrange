"""Base classes for LLM providers."""

from abc import ABC, abstractmethod
from typing import Any


class BaseLLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def get_chat_model(self, reasoning: bool = False) -> Any:
        """
        Get a chat model instance.

        Parameters:
        reasoning (bool): Whether reasoning mode should be enabled for the chat model.

        Returns:
        Any: LangChain-compatible chat model instance.
        """
        pass

    @abstractmethod
    def get_embeddings_model(self) -> Any:
        """
        Get an embeddings model instance.

        Returns:
        Any: LangChain-compatible embeddings model instance.
        """
        pass
