from langchain_community.document_loaders import (
    PyPDFLoader,
    Docx2txtLoader,
    TextLoader,
    UnstructuredExcelLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
import tempfile


def load_document(uploaded_file):
    """Load a Streamlit UploadedFile and return raw text."""

    filename = uploaded_file.name.lower()

    # Save uploaded file to a temporary location
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded_file.read())
        temp_path = tmp.name

    # Select loader based on extension
    if filename.endswith(".pdf"):
        loader = PyPDFLoader(temp_path)
    elif filename.endswith(".docx"):
        loader = Docx2txtLoader(temp_path)
    elif filename.endswith(".txt"):
        loader = TextLoader(temp_path)
    elif filename.endswith(".xlsx") or filename.endswith(".xls"):
        loader = UnstructuredExcelLoader(temp_path)
    else:
        raise ValueError(f"Unsupported file type: {filename}")

    docs = loader.load()
    full_text = "\n\n".join([d.page_content for d in docs])
    return full_text
