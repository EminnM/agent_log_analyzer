import unittest
import json
import os
from analyzer import analyze_logs

class TestAnalyzer(unittest.TestCase):
    def setUp(self):
        # Run analyzer to ensure output exists
        analyze_logs()
        self.results_path = "analysis_results.json"
        self.report_path = "analysis_report.md"

    def test_files_generated(self):
        self.assertTrue(os.path.exists(self.results_path), "analysis_results.json must be generated")
        self.assertTrue(os.path.exists(self.report_path), "analysis_report.md must be generated")

    def test_json_contents(self):
        with open(self.results_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        self.assertIn("total_trajectories", data)
        self.assertIn("success_rate_percent", data)
        self.assertIn("tool_frequencies", data)
        self.assertIn("common_errors", data)
        self.assertIn("anomalies", data)
        
        self.assertEqual(data["total_trajectories"], 10)
        self.assertEqual(type(data["anomalies"]), list)

    def test_markdown_report_contents(self):
        with open(self.report_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        self.assertIn("# AI Agent Behavior Analysis Report", content)
        self.assertIn("Tool Usage Frequencies", content)
        self.assertIn("Common Errors Encountered", content)
        self.assertIn("Anomalies & Unusual Behaviors", content)

if __name__ == "__main__":
    unittest.main()
