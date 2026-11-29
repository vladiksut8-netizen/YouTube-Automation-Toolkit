#!/usr/bin/env python3
"""Analyze recent public videos from a YouTube channel using the official Data API v3."""

import argparse
import csv
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

API_BASE = "https://www.googleapis.com/youtube/v3"
CSV_FIELDS = ("title", "published_at", "views", "likes", "comments", "video_url")


def api_get(resource, params, api_key):
    """Call the YouTube API without exposing the API key in error messages."""
    query = urlencode({**params, "key": api_key})
    url = f"{API_BASE}/{resource}?{query}"
    try:
        with urlopen(url, timeout=20) as response:
            try:
                return json.loads(response.read().decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise RuntimeError("YouTube API returned invalid JSON.") from exc
    except HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        details = details.replace(api_key, "[REDACTED]") if api_key else details
        raise RuntimeError(f"YouTube API error ({exc.code}): {details}") from exc
    except URLError as exc:
        reason = str(exc.reason)
        reason = reason.replace(api_key, "[REDACTED]") if api_key else reason
        raise RuntimeError(f"Network error: {reason}") from exc


def get_channel(channel_input, api_key):
    params = {"part": "snippet,contentDetails"}
    if channel_input.startswith("@"):
        params["forHandle"] = channel_input
    else:
        params["id"] = channel_input

    data = api_get("channels", params, api_key)
    items = data.get("items", [])
    if not items:
        raise RuntimeError("Channel not found. Check the channel ID or @handle.")
    try:
        channel = items[0]
        return {
            "title": channel["snippet"]["title"],
            "uploads_playlist": channel["contentDetails"]["relatedPlaylists"]["uploads"],
        }
    except (KeyError, TypeError) as exc:
        raise RuntimeError("YouTube API returned an incomplete channel response.") from exc


def get_recent_video_ids(playlist_id, api_key, limit):
    data = api_get(
        "playlistItems",
        {
            "part": "contentDetails",
            "playlistId": playlist_id,
            "maxResults": min(limit, 50),
        },
        api_key,
    )
    return [
        item["contentDetails"]["videoId"]
        for item in data.get("items", [])
        if item.get("contentDetails", {}).get("videoId")
    ]


def _count_or_zero(value):
    """Convert an optional public statistic to an integer."""
    if value in (None, ""):
        return 0
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise RuntimeError("YouTube API returned a non-numeric video statistic.") from exc


def get_video_stats(video_ids, api_key):
    if not video_ids:
        return []
    data = api_get(
        "videos",
        {
            "part": "snippet,statistics",
            "id": ",".join(video_ids),
        },
        api_key,
    )
    rows = []
    for video in data.get("items", []):
        snippet = video.get("snippet", {})
        stats = video.get("statistics", {})
        try:
            rows.append({
                "title": snippet.get("title", ""),
                "published_at": snippet.get("publishedAt", ""),
                "views": _count_or_zero(stats.get("viewCount")),
                "likes": _count_or_zero(stats.get("likeCount")),
                "comments": _count_or_zero(stats.get("commentCount")),
                "video_url": f"https://www.youtube.com/watch?v={video['id']}",
            })
        except (KeyError, TypeError) as exc:
            raise RuntimeError("YouTube API returned an incomplete video response.") from exc
    return sorted(rows, key=lambda row: row["views"], reverse=True)


def spreadsheet_safe_value(value):
    """Prefix formula-like CSV cells so spreadsheet apps treat them as text."""
    if not isinstance(value, str) or not value:
        return value
    first_visible = value.lstrip(" \t\r\n")
    if first_visible.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def write_csv_report(output_path, videos):
    """Write a spreadsheet-safe CSV report."""
    with open(output_path, "w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for video in videos:
            writer.writerow({
                key: spreadsheet_safe_value(video.get(key, ""))
                for key in CSV_FIELDS
            })


def main():
    parser = argparse.ArgumentParser(
        description="Rank a YouTube channel's recent public videos by views."
    )
    parser.add_argument("channel", help="YouTube channel ID or handle, for example @Google")
    parser.add_argument("--limit", type=int, default=50, help="Number of recent videos to inspect (1-50)")
    parser.add_argument("--output", default="youtube_report.csv", help="CSV report filename")
    args = parser.parse_args()

    if not args.channel.strip():
        parser.error("channel must not be empty")
    if not 1 <= args.limit <= 50:
        parser.error("--limit must be between 1 and 50")

    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        print("Missing YOUTUBE_API_KEY environment variable. See README.md.", file=sys.stderr)
        return 2

    try:
        channel = get_channel(args.channel.strip(), api_key)
        video_ids = get_recent_video_ids(channel["uploads_playlist"], api_key, args.limit)
        videos = get_video_stats(video_ids, api_key)
        if not videos:
            print("No public videos were returned for this channel.")
            return 0

        write_csv_report(args.output, videos)

        print(f"Channel: {channel['title']}")
        print(f"Videos analyzed: {len(videos)}")
        print("\nTop videos by views:")
        for index, video in enumerate(videos[:10], start=1):
            print(f"{index:>2}. {video['views']:>12,} views | {video['title']}")
        print(f"\nCSV report saved to: {args.output}")
        return 0
    except (RuntimeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
