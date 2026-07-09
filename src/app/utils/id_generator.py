from blake3 import blake3


def blake3_id(text: str) -> str:
    return blake3(text.encode("utf-8")).hexdigest()[:16]  # shorter id
