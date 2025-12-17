import unittest
from unittest.mock import MagicMock, patch
from document_processor import DocumentProcessor

class TestDocumentProcessor(unittest.TestCase):

    def setUp(self):
        self.processor = DocumentProcessor()

    @patch('document_processor.PdfReader')
    def test_load_pdf_fallback(self, mock_pdf_reader):
        # Mocking generic pypdf behavior if langchain fails/not used
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "Page text"
        mock_pdf_reader.return_value.pages = [mock_page]
        
        # Force check_langchain to false for this test to test fallback
        with patch.object(self.processor, '_check_langchain_docs', return_value=False):
            text = self.processor.load_pdf_text("dummy.pdf")
            self.assertEqual(text, "Page text")

    def test_load_unsupported(self):
        with self.assertRaises(ValueError):
            self.processor.load("image.png")

if __name__ == '__main__':
    unittest.main()
