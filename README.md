# YouTube KOL Dashboard YouTube达人数据

A lightweight tool to collect YouTube KOL data via YouTube Data API, generate Excel reports with a built‑in dashboard, and provide a friendly GUI + macOS app for non‑CLI users.
可实现对任意品牌获取其Youtube上的达人的数据，视频播放量，点赞量，前十大KOL，每个时间段达人视频数量。

## Features
- Multi‑keyword search with optional filter keywords
- Caption keyword filtering (when transcripts are available)
- Excel output with formatting and hyperlinks
- Dashboard sheet with top lists, trends, tiers, and coverage
- Web GUI (Notion‑style) + macOS .app launcher
- Automatic dependency checks and first‑run help

## Quick Start (macOS)
1. Create `.yt_api_key` in the project root (one line: your API key). See `.yt_api_key.example`.
2. Double‑click `dist/YouTubeKOLCollector.app`.
3. If prompted, run `Install_Dependencies.command`.

## CLI
```bash
cd skillwithSpreadSheet
/usr/bin/python3 scripts/fetch_youtube_hypershell.py --query="hypershell, exoskeleton" --filter="hypershell"
```

## Files
- `scripts/fetch_youtube_hypershell.py` – core data collector
- `scripts/youtube_gui.py` – GUI app
- `dist/YouTubeKOLCollector.app` – macOS launcher

## Notes
- YouTube Data API has quota limits.
- TikTok/Instagram require official APIs with restricted access.

## License
MIT (or update as needed)

## Screenshots

- Add screenshots of the GUI and Dashboard here.

## Releases

- Download the latest macOS package from GitHub Releases.

