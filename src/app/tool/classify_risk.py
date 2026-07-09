import base64
import functools
from pathlib import Path

import pymupdf
from langchain.messages import HumanMessage
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.tools import tool
from loguru import logger

from src.app.llm_model.llm_model_factory import LLMFactory
from src.config import settings


@functools.lru_cache(maxsize=1)
def _load_flowchart_pdf_pages() -> tuple:
    """Load and cache flowchart PDF pages as base64 images at startup (once only)."""
    flowchart_path = Path(settings.flowchart_path)

    if not flowchart_path.exists():
        raise FileNotFoundError(f"Flowchart PDF not found at {flowchart_path}")

    logger.info(f"Loading flowchart PDF: {flowchart_path.name}")

    # Open PDF with PyMuPDF for rendering to images
    pdf_document = pymupdf.open(str(flowchart_path))
    base64_pages = []

    for page_num, page in enumerate(pdf_document):
        # Render page to image
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))  # 2x zoom for better quality
        image_bytes = pix.tobytes("png")
        base64_image = base64.b64encode(image_bytes).decode("utf-8")
        base64_pages.append(base64_image)
        logger.debug(f"Encoded flowchart page {page_num + 1}")

    pdf_document.close()

    if not base64_pages:
        raise RuntimeError(f"No pages loaded from {flowchart_path.name}")

    logger.info(f"Loaded and encoded {len(base64_pages)} pages from flowchart")
    return tuple(base64_pages)


def _get_vqa_llm():
    """Get LLM instance for VQA tasks."""
    llm_factory = LLMFactory()
    return llm_factory.get_llm()


@tool
def classify_risk(use_case_description: str) -> str:
    """
    Classify AI use case risk level using the AI Act Compliance Flowchart.

    This tool analyzes an AI use case against the AI Act compliance flowchart
    to determine the risk classification (prohibited, high-risk, limited-risk, or minimal-risk).
    The LLM reads the flowchart PDF directly to determine the risk level.

    If you are unable to classify the risk level based on the flowchart, respond with "UNKNOWN" and explain why it cannot be classified.

    Args:
        use_case_description: Description of the AI use case to classify, including:
                            - Purpose of the AI system
                            - Application domain
                            - Affected users/stakeholders
                            - Key functionalities
                            - Data types used

    Returns:
        Risk classification and detailed reasoning based on the flowchart,
        including specific AI Act regulations that apply.

    Example:
        >>> classify_risk("A facial recognition system used for law enforcement surveillance")
        "HIGH-RISK: This is a high-risk AI system under Article 6(2) of the AI Act..."
    """
    try:
        logger.debug(f"Classifying risk for use case: {use_case_description[:100]}...")

        # Load cached flowchart PDF pages (as base64 images)
        flowchart_pages = _load_flowchart_pdf_pages()

        # Get LLM instance
        llm = _get_vqa_llm()

        # Build message content with flowchart images and question
        content = [
            {
                "type": "text",
                "text": f"""You are an AI Act compliance expert. Please read the AI Act Compliance Flowchart provided below 
and classify the risk level of the following AI use case.

AI Use Case to Classify:
{use_case_description}

Provide a structured response with:
1. Risk Classification: (PROHIBITED | HIGH-RISK | LIMITED-RISK | MINIMAL-RISK)
2. Reasoning: Explain which specific AI Act rules or criteria from the flowchart apply
3. Key Concerns: Identify potential compliance issues
4. Recommendations: Suggest mitigation steps if needed
""",
            }
        ]

        # Add flowchart pages as images
        for page_idx, base64_page in enumerate(flowchart_pages):
            content.append({"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_page}"}})

        # Create message with flowchart images
        message = HumanMessage(content=content)

        # Invoke LLM to analyze use case against flowchart
        response = llm.invoke([message])

        logger.debug(f"Risk classification completed: {len(response.content)} characters")

        return response.content

    except FileNotFoundError as e:
        error_msg = f"Error: Flowchart PDF not found - {str(e)}"
        logger.error(error_msg)
        raise
    except Exception as e:
        error_msg = f"Error classifying risk: {str(e)}"
        logger.error(error_msg)
        raise


__all__ = ["classify_risk"]
