import csv
import io
import unittest
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch

import youtube_analyzer as analyzer


class AnalyzerTests(unittest.TestCase):
    def test_get_video_stats_sorts_by_views_and_handles_missing_counts(self):
        payload = {
            "items": [
                {
                    "id": "low",
                    "snippet": {"title": "Low", "publishedAt": "2026-01-01T00:00:00Z"},
                    "statistics": {"viewCount": "4", "likeCount": None},
                },
                {
                    "id": "high",
                    "snippet": {"title": "High"},
                    "statistics": {"viewCount": "100", "commentCount": "2"},
                },
            ]
        }
        with patch.object(analyzer, "api_get", return_value=payload):
            rows = analyzer.get_video_stats(["low", "high"], "test-key")

        self.assertEqual([row["video_url"].split("=")[-1] for row in rows], ["high", "low"])
        self.assertEqual(rows[0]["views"], 100)
        self.assertEqual(rows[0]["likes"], 0)
        self.assertEqual(rows[1]["comments"], 0)

    def test_get_video_stats_skips_api_call_for_empty_ids(self):
        with patch.object(analyzer, "api_get") as api:
            self.assertEqual(analyzer.get_video_stats([], "test-key"), [])
        api.assert_not_called()

    def test_get_recent_video_ids_returns_empty_for_channel_without_uploads(self):
        with patch.object(analyzer, "api_get", return_value={"items": []}):
            self.assertEqual(
                analyzer.get_recent_video_ids("empty-uploads", "test-key", 10),
                [],
            )

    def test_main_handles_empty_channel_without_creating_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "empty.csv"
            with (
                patch("sys.argv", ["youtube_analyzer.py", "@empty", "--output", str(output_path)]),
                patch.dict("os.environ", {"YOUTUBE_API_KEY": "test-key"}),
                patch.object(
                    analyzer,
                    "get_channel",
                    return_value={"title": "Empty channel", "uploads_playlist": "empty-uploads"},
                ),
                patch.object(analyzer, "get_recent_video_ids", return_value=[]),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(analyzer.main(), 0)

            self.assertFalse(output_path.exists())

    def test_main_rejects_empty_channel_and_invalid_limit(self):
        for argv in (
            ["youtube_analyzer.py", "   "],
            ["youtube_analyzer.py", "@example", "--limit", "51"],
        ):
            with self.subTest(argv=argv):
                with patch("sys.argv", argv), redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as caught:
                        analyzer.main()
                self.assertEqual(caught.exception.code, 2)

    def test_get_recent_video_ids_ignores_missing_ids(self):
        payload = {
            "items": [
                {"contentDetails": {"videoId": "one"}},
                {"contentDetails": {}},
                {},
                {"contentDetails": {"videoId": "two"}},
            ]
        }
        with patch.object(analyzer, "api_get", return_value=payload):
            result = analyzer.get_recent_video_ids("uploads", "test-key", 10)
        self.assertEqual(result, ["one", "two"])

    def test_get_channel_supports_handle_and_reports_missing_channel(self):
        channel = {
            "items": [{
                "snippet": {"title": "Example"},
                "contentDetails": {"relatedPlaylists": {"uploads": "uploads-id"}},
            }]
        }
        with patch.object(analyzer, "api_get", return_value=channel) as api:
            self.assertEqual(
                analyzer.get_channel("@example", "test-key"),
                {"title": "Example", "uploads_playlist": "uploads-id"},
            )
        self.assertEqual(api.call_args.args[1]["forHandle"], "@example")

        with patch.object(analyzer, "api_get", return_value={"items": []}):
            with self.assertRaisesRegex(RuntimeError, "Channel not found"):
                analyzer.get_channel("@missing", "test-key")

    def test_csv_formula_prefixes_are_neutralized(self):
        dangerous = ["=1+1", "+SUM(A1:A2)", "-2+3", "@SUM(A1)", "  =1+1", "\t=1+1", "\r@SUM(A1)"]
        for value in dangerous:
            with self.subTest(value=value):
                safe = analyzer.spreadsheet_safe_value(value)
                self.assertTrue(safe.startswith("'"))

        self.assertEqual(analyzer.spreadsheet_safe_value("ordinary title"), "ordinary title")
        self.assertEqual(analyzer.spreadsheet_safe_value(""), "")

    def test_csv_writer_uses_safe_title_without_mutating_source_row(self):
        row = {
            "title": '=HYPERLINK("https://example.com")',
            "published_at": "",
            "views": 1,
            "likes": 0,
            "comments": 0,
            "video_url": "https://youtube.com/watch?v=abc",
        }
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "report.csv"
            analyzer.write_csv_report(output_path, [row])
            with output_path.open(encoding="utf-8-sig", newline="") as csv_file:
                parsed = list(csv.DictReader(csv_file))

        self.assertEqual(parsed[0]["title"], "'" + row["title"])
        self.assertEqual(row["title"], '=HYPERLINK("https://example.com")')

    def test_csv_writer_preserves_descending_view_order(self):
        rows = [
            {"title": "Most viewed", "views": 100, "likes": 10, "comments": 2, "published_at": "", "video_url": "https://youtube.com/watch?v=top"},
            {"title": "Least viewed", "views": 1, "likes": 0, "comments": 0, "published_at": "", "video_url": "https://youtube.com/watch?v=low"},
        ]
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "ordered.csv"
            analyzer.write_csv_report(output_path, rows)
            with output_path.open(encoding="utf-8-sig", newline="") as csv_file:
                parsed = list(csv.DictReader(csv_file))

        self.assertEqual([row["title"] for row in parsed], ["Most viewed", "Least viewed"])

    def test_api_error_redacts_api_key(self):
        http_error = HTTPError(
            "https://example.test", 403, "Forbidden", None,
            io.BytesIO(b'{"error":{"message":"invalid key test-secret"}}'),
        )
        with patch.object(analyzer, "urlopen", side_effect=http_error):
            with self.assertRaises(RuntimeError) as caught:
                analyzer.api_get("videos", {}, "test-secret")
        self.assertNotIn("test-secret", str(caught.exception))
        self.assertIn("[REDACTED]", str(caught.exception))

    def test_invalid_json_becomes_clear_runtime_error(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def read(self):
                return b"not-json"

        with patch.object(analyzer, "urlopen", return_value=FakeResponse()):
            with self.assertRaisesRegex(RuntimeError, "invalid JSON"):
                analyzer.api_get("videos", {}, "test-secret")


if __name__ == "__main__":
    unittest.main()
