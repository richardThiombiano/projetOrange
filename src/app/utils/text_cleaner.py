import re

import numpy as np
from loguru import logger


def clean_extra_whitespace(text: str) -> str:
    """Cleans extra whitespace characters that appear between words.

    Example
    -------
    ITEM 1.     BUSINESS -> ITEM 1. BUSINESS
    """
    cleaned_text = re.sub(r"[\xa0\n]", " ", text)
    cleaned_text = re.sub(r"([ ]{2,})", " ", cleaned_text)
    return cleaned_text.strip()


def clean_trailing_punctuation(text: str) -> str:
    """Clean all trailing punctuation in text

    Example
    -------
    ITEM 1.     BUSINESS. -> ITEM 1.     BUSINESS
    """
    return text.strip().rstrip(".,:;")


def remove_extra_underlines(text: str) -> str:
    """Removes extra underlines from the text.

    Example
    -------
    This is a test _______________ -> This is a test
    """
    text = text.replace("\\_", "")
    text = re.sub(r"[_]{2,}", "", text)

    return text


def compress(text: str):
    original_text_len = len(text)

    # Replace multiple spaces with a single space
    text = clean_extra_whitespace(text)

    text = clean_trailing_punctuation(text)

    text = remove_extra_underlines(text)

    # remove extra -
    text = text.replace("--", "").replace("__", "")

    # remove email addresses
    text = re.sub(r"\S+@\S+\.\S+", "", text)

    final_text_len = len(text)

    # log saved characters
    logger.info(
        f" final text is about {np.round((final_text_len / original_text_len) * 100, 1)}% of the original length"
    )

    return text.strip()
