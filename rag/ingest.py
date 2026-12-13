
from pathlib import Path

from pypdf import PdfReader

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.vector_store import get_vector_store


# Project document folder
BASE_DIR = Path(__file__).resolve().parent.parent

HR_DOCUMENTS_PATH = BASE_DIR / "data" / "hr_documents"


def ingest_pdf(pdf_path):

    pdf_path = Path(pdf_path)

    # Read PDF
    reader = PdfReader(str(pdf_path))

    documents = []

    # Extract text page by page
    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():

            document = Document(
                page_content=text,
                metadata={
                    "source": pdf_path.name,
                    "page": page_number
                }
            )

            documents.append(document)

    if not documents:

        raise ValueError(
            "No readable text found in this PDF. "
            "It may be a scanned PDF requiring OCR."
        )

    print("Total PDF pages with text:", len(documents))

    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150
    )

    chunks = text_splitter.split_documents(documents)

    print("Total chunks created:", len(chunks))

    # Initialize ChromaDB
    vector_store = get_vector_store()

    # Remove previous chunks for the same filename
    # before adding the updated document
    vector_store.delete(
        where={"source": pdf_path.name}
    )

    # Store chunks and generate embeddings
    vector_store.add_documents(chunks)

    print("PDF successfully stored in ChromaDB!")

    return len(chunks)
