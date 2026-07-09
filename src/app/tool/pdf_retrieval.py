import functools
import hashlib
from pathlib import Path

from langchain_community.document_loaders import PyMuPDFLoader
from langchain_core.tools import tool
from langchain_qdrant import QdrantVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from loguru import logger

from src.app.llm_model.llm_model_factory import LLMFactory
from src.config import settings

CHUNK_SIZE = 512
CHUNK_OVERLAP = 50


def _compute_pdf_hash(pdf_dir: Path) -> str:
    pdfs = sorted(pdf_dir.glob("*.pdf"))
    if not pdfs:
        raise FileNotFoundError(f"No PDFs found in {pdf_dir}")
    hasher = hashlib.sha256()
    for pdf in pdfs:
        hasher.update(pdf.read_bytes())
    return hasher.hexdigest()


def _load_pdfs(pdf_dir: Path) -> list:
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    pdfs = sorted(pdf_dir.glob("*.pdf"))
    docs = []
    for pdf_path in pdfs:
        logger.info(f"Loading PDF: {pdf_path.name}")
        pages = PyMuPDFLoader(str(pdf_path)).load()
        for doc in pages:
            doc.metadata = {"source": pdf_path.name, "page": doc.metadata.get("page", 0)}
        docs.extend(text_splitter.split_documents(pages))
    if not docs:
        raise RuntimeError("No pages loaded from PDFs")
    return docs


@functools.lru_cache(maxsize=1)
def _build_or_load_vectorstore() -> QdrantVectorStore:
    pdf_dir = Path(settings.files_to_index_dir)
    qdrant_path = settings.qdrant_path
    qdrant_path.mkdir(parents=True, exist_ok=True)
    index_hash_file = qdrant_path / "index_hash.txt"

    current_hash = _compute_pdf_hash(pdf_dir)

    if index_hash_file.exists() and index_hash_file.read_text().strip() == current_hash:
        logger.info("PDF already indexed, loading existing collection.")
        try:
            return QdrantVectorStore.from_existing_collection(
                embedding=LLMFactory.get_embeddings(),
                path=str(qdrant_path),
                collection_name=settings.collection_name,
            )
        except Exception:
            logger.warning("Qdrant storage missing or corrupt, re-indexing.")

    docs = _load_pdfs(pdf_dir)
    logger.info(f"Indexing {len(docs)} docs into Qdrant at {qdrant_path}")
    vectorstore = QdrantVectorStore.from_documents(
        documents=docs,
        embedding=LLMFactory.get_embeddings(),
        path=str(qdrant_path),
        collection_name=settings.collection_name,
    )
    index_hash_file.write_text(current_hash)
    logger.info("Indexing complete.")
    return vectorstore


def _format_results(docs: list) -> str:
    if not docs:
        return "No relevant content found."
    parts = []
    for doc in docs:
        page = doc.metadata.get("page", "?")
        source = doc.metadata.get("source", "?")
        parts.append(f"[Source: {source}, Page {page}]\n{doc.page_content.strip()}")
    return "\n\n---\n\n".join(parts)


@tool(infer_schema=False)
def retrieve_pdf_content(query: str) -> str:
    """Retrieve relevant content from the EU AI Act PDF using vector search.

    Args:
        query: The question or topic to search for in the AI Act document
        (e.g., 'what are prohibited AI practices under Article 5')
    """
    try:
        vectorstore = _build_or_load_vectorstore()
    except Exception as e:
        return f"Error indexing AI Act document: {e}"

    try:
        retriever = vectorstore.as_retriever(search_kwargs={"k": settings.retrieval_k})
        docs = retriever.invoke(query)
        return _format_results(docs)
    except Exception as e:
        return f"Error during retrieval: {e}"
