"""Unit tests for the YouTube channel analyzer (no API key or network needed)."""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import youtube_analyzer


class CsvSafetyTests(unittest.TestCase):
    def test_formula_prefixes_are_neutralized(self):
        for value in ("=1+1", "+1+1", "-1+1", "@SUM(A1:A2)", "  =1+1"):
            with self.subTest(value=value):
                self.assertEqual(youtube_analyzer.safe_csv_cell(value), "'" + value)

    def test_leading_control_characters_are_neutralized(self):
        for value in ("\\t=1+1", "\\r=1+1", "\\n=1+1"):
            with self.subTest(value=repr(value)):
                self.assertEqual(youtube_analyzer.safe_csv_cell(value), "'" + value)

    def test_normal_text_and_numbers_are_unchanged(self):
        self.assertEqual(youtube_analyzer.safe_csv_cell("A normal title"), "A normal title")
        self.assertEqual(youtube_analyzer.safe_csv_cell(123), 123)

    def test_write_report_sanitizes_text_and_keeps_columns(self):
        rows = [{
            "title": "=HYPERLINK(\"https://example.invalid\",\"click\")",
            "published_at": "2026-11-30T12:00:00Z",
            "views": 42,
            "likes": 3,
            "comments": 1,
            "video_url": "https://www.youtube.com/watch?v=example",
        }]
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "report.csv"
            youtube_analyzer.write_report(rows, output)
            with output.open(newline="", encoding="utf-8-sig") as csv_file:
                reader = csv.DictReader(csv_file)
                self.assertEqual(
                    reader.fieldnames,
                    list(youtube_analyzer.CSV_FIELDS),
                )
                saved_row = next(reader)

        self.assertTrue(saved_row["title"].startswith("'="))
        self.assertEqual(saved_row["views"], "42")


class ApiParsingTests(unittest.TestCase):
    @patch("youtube_analyzer.api_get")
    def test_video_stats_are_sorted_by_views(self, mocked_api_get):
        mocked_api_get.return_value = {
            "items": [
                {
                    "id": "low",
                    "snippet": {"title": "Low", "publishedAt": "2026-01-01"},
                    "statistics": {"viewCount": "10", "likeCount": "1", "commentCount": "0"},
                },
                {
                    "id": "high",
                    "snippet": {"title": "High", "publishedAt": "2026-01-02"},
                    "statistics": {"viewCount": "100", "likeCount": "5", "commentCount": "2"},
                },
            ]
        }

        rows = youtube_analyzer.get_video_stats(["low", "high"], "fake-key")

        self.assertEqual([row["title"] for row in rows], ["High", "Low"])
        self.assertEqual([row["views"] for row in rows], [100, 10])

    @patch("youtube_analyzer.api_get")
    def test_empty_video_list_does_not_call_api(self, mocked_api_get):
        self.assertEqual(youtube_analyzer.get_video_stats([], "fake-key"), [])
        mocked_api_get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
