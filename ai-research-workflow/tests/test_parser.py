import unittest

from ai_research_workflow.paper_parser import analyze_paper


class TestPaperParser(unittest.TestCase):
    def test_analyze_paper_extracts_title_and_keywords(self):
        text = """
Adaptive Window Scheduling

Abstract
This paper studies adaptive scheduling and window adjustment.

1. Method
Input: n and w.
Step 1: compute rho = n / w.
Output: adjusted window.
"""
        analysis = analyze_paper(text)
        self.assertIn("Adaptive Window", analysis.title)
        self.assertTrue(len(analysis.keywords) > 0)
        self.assertTrue(any("rho" in eq for eq in analysis.equations))
        self.assertTrue(len(analysis.algorithm_clues) > 0)


if __name__ == "__main__":
    unittest.main()
