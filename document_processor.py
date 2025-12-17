# document_processor.py
from typing import List, Tuple, Any, Dict, Optional
from pathlib import Path
import logging
import tempfile
import os
import shutil

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

class DocumentProcessor:
    """
    Robust document loader for Windows and other platforms.

    Methods:
    - load(path) -> (text, type)
    - load_documents(path) -> list of Document-like objects (langchain Documents if available)
    - load_and_chunk(path, chunk_size=1000, chunk_overlap=200) -> list of text chunks
    - process_resume(source) -> convenience staticmethod to accept file-path or file-like object and return parsed data
    """

    def __init__(self):
        self._langchain_docs_available: Optional[bool] = None
        self._PyPDFLoader = None
        self._Docx2txtLoader = None

    def _check_langchain_docs(self) -> bool:
        if self._langchain_docs_available is not None:
            return self._langchain_docs_available
        try:
            # import inside try to avoid Windows-only import errors
            from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader  # type: ignore
            self._PyPDFLoader = PyPDFLoader
            self._Docx2txtLoader = Docx2txtLoader
            self._langchain_docs_available = True
            logger.info("Using langchain_community loaders.")
        except Exception as e:
            logger.warning("langchain_community loaders unavailable: %s", e)
            self._PyPDFLoader = None
            self._Docx2txtLoader = None
            self._langchain_docs_available = False
        return self._langchain_docs_available

    def load_pdf_text(self, path: str) -> str:
        if self._check_langchain_docs() and self._PyPDFLoader:
            loader = self._PyPDFLoader(path)
            docs = loader.load()
            return "\n\n".join(getattr(d, "page_content", str(d)) for d in docs)

        try:
            from pypdf import PdfReader
        except Exception as e:
            raise RuntimeError(
                "No safe PDF loader available. Install pypdf (`pip install pypdf`) or enable langchain_community."
            ) from e

        reader = PdfReader(path)
        texts = []
        for page in reader.pages:
            texts.append(page.extract_text() or "")
        return "\n\n".join(texts)

    def load_docx_text(self, path: str) -> str:
        if self._check_langchain_docs() and self._Docx2txtLoader:
            loader = self._Docx2txtLoader(path)
            docs = loader.load()
            return "\n\n".join(getattr(d, "page_content", str(d)) for d in docs)

        try:
            import docx2txt
        except Exception as e:
            raise RuntimeError(
                "No safe DOCX loader available. Install docx2txt (`pip install docx2txt`) or enable langchain_community."
            ) from e

        return docx2txt.process(path)

    def load(self, path: str) -> Tuple[str, str]:
        path = str(path)
        lower = path.lower()
        if lower.endswith(".pdf"):
            return self.load_pdf_text(path), "pdf"
        if lower.endswith(".docx"):
            return self.load_docx_text(path), "docx"
        raise ValueError("Unsupported file type. Provide .pdf or .docx")

    def load_documents(self, path: str) -> List[Any]:
        path = str(path)
        if path.lower().endswith(".pdf"):
            if self._check_langchain_docs() and self._PyPDFLoader:
                loader = self._PyPDFLoader(path)
                return loader.load()
            text = self.load_pdf_text(path)
            pages = text.split("\n\n")
            return [{"page_content": p, "metadata": {"source": path, "page": i}} for i, p in enumerate(pages)]
        elif path.lower().endswith(".docx"):
            if self._check_langchain_docs() and self._Docx2txtLoader:
                loader = self._Docx2txtLoader(path)
                return loader.load()
            text = self.load_docx_text(path)
            parts = [p for p in text.split("\n\n") if p.strip()]
            return [{"page_content": p, "metadata": {"source": path, "part": i}} for i, p in enumerate(parts)]
        else:
            raise ValueError("Unsupported file type. Provide .pdf or .docx")

    def load_and_chunk(self, path: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> List[str]:
        text, _ = self.load(path)
        words = text.split()
        if not words:
            return []
        chunks = []
        i = 0
        while i < len(words):
            chunk_words = words[i:i + chunk_size]
            chunks.append(" ".join(chunk_words))
            i += chunk_size - chunk_overlap
        return chunks

    # ---------------------------------------------------------------------
    # Convenience staticmethod expected by the app: process_resume
    # Accepts:
    #  - a string file path (path to .pdf or .docx)
    #  - OR a file-like object (e.g., Streamlit UploadedFile) with .read() and .name
    # Returns a dict with keys: text, file_type, chunks, documents
    # ---------------------------------------------------------------------
    @staticmethod
    def process_resume(source: Any, chunk_size: int = 1000, chunk_overlap: int = 200) -> Dict[str, Any]:
        """
        source: either a path string or a file-like object (with .read() and .name)
        """
        dp = DocumentProcessor()

        # Helper: write UploadedFile or bytes to a temp file if needed
        def _to_tempfile(file_like, suffix: str) -> str:
            tmp_dir = tempfile.mkdtemp(prefix="docproc_")
            tmp_path = os.path.join(tmp_dir, "upload" + suffix)
            # file_like may be bytes or have .read()
            if isinstance(file_like, (bytes, bytearray)):
                with open(tmp_path, "wb") as f:
                    f.write(file_like)
            else:
                # assume file-like with read()
                content = file_like.read()
                # some file-like return str, ensure bytes
                mode = "wb"
                if isinstance(content, str):
                    content = content.encode("utf-8")
                with open(tmp_path, "wb") as f:
                    f.write(content)
            return tmp_path

        # Determine how to handle 'source'
        if isinstance(source, str):
            path = source
            temp_written = False
        else:
            # try to obtain a filename and contents
            filename = getattr(source, "name", None) or getattr(source, "filename", None) or "upload.pdf"
            filename = str(filename)
            suffix = Path(filename).suffix or ".pdf"
            path = _to_tempfile(source, suffix)
            temp_written = True

        try:
            text, file_type = dp.load(path)
            documents = dp.load_documents(path)
            chunks = dp.load_and_chunk(path, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
            result = {
                "text": text,
                "file_type": file_type,
                "chunks": chunks,
                "documents": documents,
                "source_path": path,
            }
            return result
        finally:
            # cleanup any temp dir we created (if so, remove parent dir)
            if not isinstance(source, str) and temp_written:
                tmp_dir = os.path.dirname(path)
                try:
                    shutil.rmtree(tmp_dir)
                except Exception:
                    pass
