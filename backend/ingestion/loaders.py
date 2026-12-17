
from pathlib import Path

from langchain_core.documents import Document
from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
)


def load_document(file_path: str) -> list[Document]:
    """
    Load a supported document and return LangChain Documents.
    Supported formats: PDF, DOCX, TXT, MD, PNG.
    """
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        loader = PyPDFLoader(file_path)
        raw_docs = loader.load()

    elif extension == ".docx":
        loader = Docx2txtLoader(file_path)
        raw_docs = loader.load()

    elif extension in {".txt", ".md"}:
        loader = TextLoader(file_path, encoding="utf-8")
        raw_docs = loader.load()

    elif extension == ".png":
        from PIL import Image
        import pytesseract

        with Image.open(file_path) as image:
            text = pytesseract.image_to_string(image)

        if not text.strip():
            raise ValueError(
                "OCR could not extract readable text from the image"
            )

        raw_docs = [
            Document(
                page_content=text,
                metadata={}
            )
        ]

    else:
        raise ValueError(f"Unsupported file type: {extension}")

    return raw_docs
