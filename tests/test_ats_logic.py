import unittest
import re

class TestATSLogic(unittest.TestCase):
    
    def test_score_parsing(self):
        # Simulate output from the LLM
        sample_output = """
        ATS Score: 85

        ATS Suggestions:
        - Missing keyword: Python
        - Optimize header
        """
        
        # Test Regex Logic (copy-pasted/adapted from job_crew.py)
        score_match = re.search(r"ATS Score:\s*(\d+)", sample_output, re.IGNORECASE)
        self.assertTrue(score_match)
        self.assertEqual(int(score_match.group(1)), 85)
        
        # Test clean up
        feedback = re.sub(r"ATS Score:\s*\d+\s*", "", sample_output, flags=re.IGNORECASE).strip()
        feedback = re.sub(r"ATS Suggestions:\s*", "", feedback, flags=re.IGNORECASE).strip()
        
        self.assertNotIn("ATS Score: 85", feedback)
        self.assertIn("- Missing keyword: Python", feedback)

    def test_score_parsing_fallback(self):
        sample_output = "No score provided here."
        score_match = re.search(r"ATS Score:\s*(\d+)", sample_output, re.IGNORECASE)
        self.assertIsNone(score_match)

if __name__ == '__main__':
    unittest.main()
