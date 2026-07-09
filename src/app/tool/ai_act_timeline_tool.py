import base64
import functools
from pathlib import Path

from langchain.messages import HumanMessage
from langchain_core.tools import tool
from loguru import logger

from src.app.llm_model.llm_model_factory import LLMFactory
from src.config import settings


def _encode_image(image_path: Path) -> str:
    """Encode image to base64 string for API transmission."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


@functools.lru_cache(maxsize=1)
def _get_timeline_image_base64() -> str:
    """Load and encode timeline image once at startup."""
    image_path = Path(settings.ai_act_timeline_image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Timeline image not found at {image_path}")

    logger.info(f"Loading and encoding timeline image: {image_path.name}")
    return _encode_image(image_path)


def _get_vqa_llm():
    """Get LLM instance for VQA tasks."""
    llm_factory = LLMFactory()
    return llm_factory.get_llm()


@tool
def ai_act_timeline_vqa(question: str) -> str:
    """
    Perform Visual Question Answering (VQA) on the AI Act implementation timeline image.

    This tool allows you to ask questions about the AI Act implementation timeline image,
    such as key dates, applications, and requirements for different years and dates.

    Args:
        question: The question to ask about the timeline image (e.g.,
                 "What is the AI Act implementation timeline for 2024?",
                 "What are the key requirements for the first date mentioned?")

    Returns:
        The answer to the question based on the timeline image content.

    Example:
        >>> ai_act_timeline_vqa("What are the key dates in 2024 for AI Act implementation?")
        "The timeline shows..."
    """
    try:
        logger.debug(f"Question: {question}")

        # Get cached base64-encoded image
        base64_image = _get_timeline_image_base64()

        # Get LLM instance
        llm = _get_vqa_llm()

        # Create message with image and question
        message = HumanMessage(
            content=[
                {"type": "text", "text": question},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{base64_image}"},
                },
            ]
        )

        # Invoke LLM with vision capability
        response = llm.invoke([message])

        logger.debug(f"VQA response received: {len(response.content)} characters")

        return response.content

    except FileNotFoundError as e:
        error_msg = f"Error: Timeline image not found - {str(e)}"
        logger.error(error_msg)
        raise
    except Exception as e:
        error_msg = f"Error performing VQA on timeline image: {str(e)}"
        logger.error(error_msg)
        raise


__all__ = ["ai_act_timeline_vqa"]
