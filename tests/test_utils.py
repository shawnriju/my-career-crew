import unittest
from app import clean_output, normalize_resume_text

class TestUtils(unittest.TestCase):
    
    def test_clean_output(self):
        text = "Hello\n\n\nWorld"
        expected = "Hello\n\nWorld"
        self.assertEqual(clean_output(text), expected)
        
        text2 = "  Trim me  "
        expected2 = "Trim me"
        self.assertEqual(clean_output(text2), expected2)

    def test_normalize_resume_text(self):
        text = "This is a line\nbreak between words."
        expected = "This is a line break between words."
        self.assertEqual(normalize_resume_text(text), expected)
        
        text2 = "Some  extra    spaces."
        expected2 = "Some extra spaces."
        self.assertEqual(normalize_resume_text(text2), expected2)
        
        text3 = "Paragraph one.\n\nParagraph two."
        expected3 = "Paragraph one.\n\nParagraph two."
        self.assertEqual(normalize_resume_text(text3), expected3)

if __name__ == '__main__':
    unittest.main()
