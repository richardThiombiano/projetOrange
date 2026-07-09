"""Factory for creating LLM provider instances."""

from typing import Any, Literal

from loguru import logger

from src.app.llm_model.base import BaseLLMProvider


class LLMFactory:
    """Factory class for creating and managing LLM providers."""

    _provider: BaseLLMProvider | None = None

    @classmethod
    def _get_provider(cls) -> BaseLLMProvider:
        """
        Get or create the on-premises LLM provider.

        Returns:
        BaseLLMProvider: Configured LLM provider instance.
        """

        from src.app.llm_model.on_prem_llm_model_provider import OnPremLLMProvider

        logger.info("Initializing On-Premises LLM provider (init_chat_model)")
        cls._provider = OnPremLLMProvider()

        return cls._provider

    @classmethod
    def get_llm(
        cls,
        reasoning: bool = False,
    ) -> Any:
        """
        Get a chat model instance.

        Parameters:
        model_size (str): Size/type of the model (nano, mini, large, large_context).
        reasoning (bool): Whether reasoning mode should be enabled for the chat model.

        Returns:
        Any: LangChain-compatible chat model instance.
        """
        provider = cls._get_provider()
        return provider.get_chat_model(reasoning=reasoning)

    @classmethod
    def get_embeddings(cls) -> Any:
        """Get an embeddings model instance."""
        provider = cls._get_provider()
        return provider.get_embeddings_model()

    @classmethod
    def reset(cls) -> None:
        """Reset the factory state (useful for testing)."""
        cls._provider = None
