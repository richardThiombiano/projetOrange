"""On-premises LLM provider implementation using ChatOpenAI."""

from typing import Any

import torch
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from loguru import logger

from src.app.llm_model.base import BaseLLMProvider
from src.config import settings


class OnPremLLMProvider(BaseLLMProvider):
    """LLM provider for on-premises hosted models using OpenAI-compatible API.

    Uses a single model/url/key configured in settings.
    """

    def __init__(self):
        """
        Initialize the on-premises LLM provider.

        Parameters:
        settings (Settings): Application settings instance.
        """
        self.settings = settings

    @staticmethod
    def _normalized(value: str | None) -> str:
        return (value or "").strip()

    def get_chat_model(self, reasoning: bool = False) -> Any:
        """
        Get a chat model instance using on-premises OpenAI-compatible API.

        Parameters:
        model_size (str, optional): Accepted for API compatibility and ignored.
        reasoning (bool): Whether reasoning mode should be enabled for the chat model.

        Returns:
        Any: Configured LangChain chat model instance pointing to on-premises model.
        """

        api_key = settings.on_prem_llm_key
        api_url = settings.on_prem_llm_url
        model_name = settings.on_prem_llm_name

        logger.debug(f"Using on-premises model: {model_name} at {api_url}")

        chat_model = ChatOpenAI(
            model=model_name,
            temperature=0.2,
            openai_api_key=api_key,
            openai_api_base=api_url,
            extra_body={
                "top_k": 20,
                "chat_template_kwargs": {"enable_thinking": reasoning},
            },
        )

        return chat_model

    def get_embeddings_model(self) -> Any:
        """
        Get a local HuggingFace embeddings model instance.

        Returns:
        Any: Configured HuggingFaceEmbeddings instance.
        """
        # TODO: Make the model name configurable via settings if needed, currently hardcoded for simplicity
        model_name = "BAAI/bge-small-en-v1.5"
        settings.model_cache_dir.mkdir(parents=True, exist_ok=True)
        logger.debug(f"Using local embeddings model: {model_name} (cache: {settings.model_cache_dir})")

        device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")

        logger.debug(f"Selected device for embeddings: {device}")

        return HuggingFaceEmbeddings(
            model_name=model_name,
            cache_folder=str(settings.model_cache_dir),
            model_kwargs={"device": str(device)},
            encode_kwargs={"normalize_embeddings": True},
        )
