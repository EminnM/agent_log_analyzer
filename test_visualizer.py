import re
import unittest

class TestVisualizerAlignment(unittest.TestCase):
    def setUp(self):
        self.html_path = "visualizer.html"
        with open(self.html_path, "r", encoding="utf-8") as f:
            self.content = f.read()

    def test_observation_content_alignment(self):
        # Assert strict left-alignment on observation content
        match_align = re.search(r"\.observation-content\s*\{[^}]*text-align\s*:\s*left\s*!important", self.content)
        self.assertIsNotNone(match_align, "CSS must enforce strict left-alignment on .observation-content")

    def test_all_inner_elements_left_aligned(self):
        # Assert strict left-alignment on all child elements inside observations/thoughts
        match_wildcard = re.search(r"\.observation-content\s*\*\s*,\s*\.thought-content\s*\*\s*\{[^}]*text-align\s*:\s*left\s*!important", self.content)
        self.assertIsNotNone(match_wildcard, "CSS must enforce strict left-alignment on all child elements (*)")

    def test_sanitize_terminal_output_js(self):
        # Assert sanitizeTerminalOutput function is defined in JS
        self.assertIn("function sanitizeTerminalOutput", self.content, "JavaScript must implement sanitizeTerminalOutput to strip padded lines")

if __name__ == "__main__":
    unittest.main()
