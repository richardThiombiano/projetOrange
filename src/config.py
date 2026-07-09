from pathlib import Path
from typing import Optional

from loguru import logger
from pydantic import Field
from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).resolve().parent.parent

logger.debug(f"Project root resolved to: {PROJECT_ROOT}")

_DEFAULT_AI_USECASE_PATH = PROJECT_ROOT / "local_data" / "ai_usecase_en.json"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Local LLM configuration
    local_llm_base_url: str = Field(
        default="",
        description="Base URL for local LLM endpoint (e.g., Ollama, LM Studio)",
    )
    local_model_name: str = Field(
        default="",
        description="Model name for local LLM (e.g., gemma-4-26B-A4B-it-MXFP4_MOE.gguf)",
    )

    # On-premises LLM configuration
    on_prem_llm_url: Optional[str] = Field(
        default=None,
        description="Base URL for on-premises LLM endpoint (OpenAI-compatible API)",
    )
    on_prem_llm_name: Optional[str] = Field(
        default=None,
        description="Model name for on-premises LLM",
    )
    on_prem_embedding_name: Optional[str] = Field(
        default=None,
        description="Embedding model name for on-premises provider",
    )
    on_prem_llm_key: Optional[str] = Field(
        default=None,
        description="API key for on-premises LLM provider",
    )

    # External service keys
    firecrawl_api_key: Optional[str] = Field(
        default=None,
        description="Firecrawl API key for web scraping and search",
    )

    # Flowchart for risk classification
    flowchart_path: Path = Field(
        default=PROJECT_ROOT / "local_data" / "AI-Act-Compliance-Checker-Flowchart-v1.0_compressed.pdf",
        description="Path to the AI Act compliance flowchart PDF for VQA-based risk classification",
    )

    # Model cache directory
    model_cache_dir: Path = Field(
        default=PROJECT_ROOT / "work" / "models",
        description="Directory to cache downloaded models (HF, sentence-transformers)",
    )

    # Workspace root used by agents and file-backed tools
    work_folder: Path = Field(
        default=PROJECT_ROOT / "work_folder",
        description="Directory that contains agent skills and other workspace assets",
    )

    # Qdrant vector store configuration
    qdrant_path: Path = Field(
        default=PROJECT_ROOT / "work" / "qdrant",
        description="Directory for Qdrant local vector store persistence",
    )
    collection_name: str = Field(
        default="ai_act",
        description="Qdrant collection name for AI Act document chunks",
    )
    retrieval_k: int = Field(
        default=5,
        description="Number of document chunks to retrieve per query",
    )

    # Local data directory
    local_data_dir: Path = Field(
        default=PROJECT_ROOT / "local_data",
        description="Directory for local data files (use cases, PDFs, etc.)",
    )

    # AI Act PDF configuration (auto-resolved relative to local_data_dir)
    files_to_index_dir: Path = Field(
        default=PROJECT_ROOT / "local_data" / "files_to_index",
        description="Directory containing AI Act PDF documents",
    )
    ai_usecase_path: Path = Field(
        default=_DEFAULT_AI_USECASE_PATH,
        description="Path to AI use cases JSON file",
    )
    ai_act_timeline_image_path: Path = Field(
        default=PROJECT_ROOT / "local_data" / "AIA-Implementation-Timeline-1-August-2024-v2.png",
        description="Path to AI Act implementation timeline image for VQA",
    )

    model_config = {
        "env_prefix": "",
        "env_file": str(PROJECT_ROOT / "config.env"),
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "env_nested_delimiter": "__",
    }


settings = Settings()

__all__ = ["Settings", "settings", "PROJECT_ROOT"]
