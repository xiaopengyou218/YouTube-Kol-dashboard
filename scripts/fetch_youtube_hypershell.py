#!/usr/bin/env python3
import os
import sys
import time
import re
import json
import urllib.parse
import urllib.request
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
from datetime import datetime, timezone

try:
    from openpyxl import Workbook
    from openpyxl.styles import Border, Side, PatternFill, Alignment, Font, Protection
    from openpyxl.chart import LineChart, BarChart, Reference
    from collections import defaultdict
except Exception:
    print("Missing openpyxl. Install with: python3 -m pip install openpyxl", file=sys.stderr)
    raise

DEFAULT_KEY_FILE = os.environ.get("YT_API_KEY_FILE", ".yt_api_key")


def load_api_key():
    env_key = os.environ.get("YT_API_KEY", "").strip()
    if env_key:
        return env_key
    key_path = Path(DEFAULT_KEY_FILE)
    if key_path.exists():
        key = key_path.read_text(encoding="utf-8").strip()
        if key:
            return key
    print(
        "API key not found. Set YT_API_KEY or put it in a file (default: .yt_api_key).",
        file=sys.stderr,
    )
    sys.exit(1)


API_KEY = load_api_key()

BASE = "https://www.googleapis.com/youtube/v3"

DEFAULT_QUERIES = [
    "hypershell",
    "hypershell exoskeleton",
    "hypershell pro x",
    "hypershell carbon x",
    "hypershell outdoor exoskeleton",
]

DEFAULT_TARGET_COUNT = 100

# Optional: caption keyword filtering (requires youtube-transcript-api)
CAPTION_FILTER = os.environ.get("YT_CAPTION_FILTER", "").strip().lower() in ("1", "true", "yes", "on")

try:
    from youtube_transcript_api import YouTubeTranscriptApi  # type: ignore
except Exception:
    YouTubeTranscriptApi = None


def api_get(path, params):
    params["key"] = API_KEY
    url = f"{BASE}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url) as resp:
        data = resp.read().decode("utf-8")
    return json.loads(data)


def text_contains_keywords(text, keywords):
    t = (text or "").lower()
    return any(k.lower() in t for k in keywords if k.strip())


def snippet_contains_keywords(snippet, keywords):
    text = f"{snippet.get('title','')} {snippet.get('description','')} {snippet.get('channelTitle','')}"
    return text_contains_keywords(text, keywords)


def fetch_video_ids(queries, target_count, filter_keywords):
    ids = []
    seen = set()
    for q in queries:
        page_token = None
        for _ in range(6):
            params = {
                "part": "snippet",
                "q": q,
                "type": "video",
                "maxResults": 50,
                "order": "relevance",
            }
            if page_token:
                params["pageToken"] = page_token
            data = api_get("search", params)
            for item in data.get("items", []):
                vid = item.get("id", {}).get("videoId")
                if not vid or vid in seen:
                    continue
                # When caption filter is enabled, defer keyword filtering to caption stage
                if filter_keywords and not CAPTION_FILTER:
                    if not snippet_contains_keywords(item.get("snippet", {}), filter_keywords):
                        continue
                seen.add(vid)
                ids.append(vid)
                if len(ids) >= target_count:
                    return ids
            page_token = data.get("nextPageToken")
            if not page_token:
                break
            time.sleep(0.1)
    return ids


def chunked(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i : i + n]


def fetch_video_details(video_ids):
    rows = []
    channel_ids = set()
    for chunk in chunked(video_ids, 50):
        data = api_get("videos", {
            "part": "snippet,statistics",
            "id": ",".join(chunk)
        })
        for item in data.get("items", []):
            snippet = item.get("snippet", {})
            stats = item.get("statistics", {})
            title = snippet.get("title", "")
            channel_title = snippet.get("channelTitle", "")
            channel_id = snippet.get("channelId", "")
            published_at = snippet.get("publishedAt", "")
            video_id = item.get("id", "")
            if channel_id:
                channel_ids.add(channel_id)
            rows.append({
                "Platform": "YouTube",
                "KOL Name": channel_title,
                "Channel Link": f"https://www.youtube.com/channel/{channel_id}" if channel_id else "",
                "Video Title": title,
                "Video Link": f"https://www.youtube.com/watch?v={video_id}" if video_id else "",
                "Views": int(stats.get("viewCount", 0)) if stats.get("viewCount") else "",
                "Likes": int(stats.get("likeCount", 0)) if stats.get("likeCount") else "",
                "Published At": published_at,
                "Channel Subscribers": "",
                "Source": f"https://www.youtube.com/watch?v={video_id}" if video_id else "",
            })
        time.sleep(0.1)
    channel_subs = fetch_channel_subscribers(list(channel_ids))
    for r in rows:
        ch_link = r.get("Channel Link", "")
        if ch_link:
            ch_id = ch_link.rsplit("/", 1)[-1]
            r["Channel Subscribers"] = channel_subs.get(ch_id, "")
    return rows


def fetch_channel_subscribers(channel_ids):
    subs = {}
    if not channel_ids:
        return subs
    for chunk in chunked(channel_ids, 50):
        data = api_get("channels", {
            "part": "statistics",
            "id": ",".join(chunk)
        })
        for item in data.get("items", []):
            ch_id = item.get("id", "")
            stats = item.get("statistics", {})
            sub_count = stats.get("subscriberCount")
            subs[ch_id] = int(sub_count) if sub_count else ""
        time.sleep(0.1)
    return subs


def dedupe_latest_by_channel(rows):
    latest = {}
    for r in rows:
        ch = r.get("Channel Link", "")
        published = r.get("Published At", "")
        try:
            dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
        except Exception:
            dt = datetime.min.replace(tzinfo=timezone.utc)
        if ch not in latest or dt > latest[ch][0]:
            latest[ch] = (dt, r)
    return [v[1] for v in latest.values()]


def transcript_contains_keyword(video_id, keywords):
    if not YouTubeTranscriptApi:
        return False
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
    except Exception:
        return False
    text = " ".join([t.get("text", "") for t in transcript]).lower()
    return any(k.lower() in text for k in keywords if k.strip())


def filter_by_caption(rows, keywords):
    if not CAPTION_FILTER:
        return rows
    filtered = []
    for r in rows:
        title = (r.get("Video Title", "") or "").lower()
        if any(k.lower() in title for k in keywords if k.strip()):
            filtered.append(r)
            continue
        vid_link = r.get("Video Link", "")
        if not vid_link:
            continue
        vid = vid_link.split("v=")[-1]
        if transcript_contains_keyword(vid, keywords):
            filtered.append(r)
    return filtered


def build_dashboard(ws_data, wb, query, filter_keywords):
    if "Dashboard" in wb.sheetnames:
        wb.remove(wb["Dashboard"])
    ws_dash = wb.create_sheet("Dashboard", 0)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=12)
    section_font = Font(bold=True, size=11)
    thin = Side(border_style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    rows = list(ws_data.iter_rows(min_row=2, values_only=True))
    headers = [c.value for c in ws_data[1]]
    idx = {h: i for i, h in enumerate(headers)}

    name_to_channel = {}
    name_to_subs = {}
    title_to_video = {}
    for r in rows:
        name = r[idx["KOL Name"]]
        ch = r[idx["Channel Link"]]
        title = r[idx["Video Title"]]
        vlink = r[idx["Video Link"]]
        if name and ch:
            name_to_channel[name] = ch
        if name and r[idx["Channel Subscribers"]]:
            name_to_subs[name] = r[idx["Channel Subscribers"]]
        if title and vlink:
            title_to_video[title] = vlink

    kol_names = [r[idx["KOL Name"]] for r in rows if r[idx["KOL Name"]] is not None]
    video_count = len(rows)
    kol_count = len(set(kol_names))

    views = [r[idx["Views"]] for r in rows if isinstance(r[idx["Views"]], (int, float))]
    likes = [r[idx["Likes"]] for r in rows if isinstance(r[idx["Likes"]], (int, float))]
    total_views = int(sum(views)) if views else 0
    total_likes = int(sum(likes)) if likes else 0
    avg_like_rate = (total_likes / total_views) if total_views else 0

    ws_dash["A1"] = "KOL Dashboard"
    ws_dash["A1"].font = Font(size=16, bold=True)

    ws_dash["A3"] = "Summary"
    ws_dash["A3"].font = section_font
    summary = [
        ("Total Videos", video_count),
        ("Total KOLs", kol_count),
        ("Total Views", total_views),
        ("Total Likes", total_likes),
        ("Avg Like Rate", avg_like_rate),
    ]
    for i, (label, value) in enumerate(summary):
        r = 4 + i
        ws_dash[f"A{r}"] = label
        ws_dash[f"B{r}"] = value
        ws_dash[f"A{r}"].font = Font(bold=True)
        ws_dash[f"A{r}"].border = border
        ws_dash[f"B{r}"].border = border
    ws_dash["B8"].number_format = "0.00%"

    ws_dash["D3"] = "Top 10 KOLs by Views"
    ws_dash["D3"].font = section_font
    kol_views = defaultdict(int)
    kol_likes = defaultdict(int)
    for r in rows:
        name = r[idx["KOL Name"]]
        v = r[idx["Views"]] if isinstance(r[idx["Views"]], (int, float)) else 0
        l = r[idx["Likes"]] if isinstance(r[idx["Likes"]], (int, float)) else 0
        if name:
            kol_views[name] += v
            kol_likes[name] += l
    top_kols = sorted(kol_views.items(), key=lambda x: x[1], reverse=True)[:10]
    ws_dash["D4"] = "KOL"
    ws_dash["E4"] = "Views"
    for cell in ("D4", "E4"):
        ws_dash[cell].font = header_font
        ws_dash[cell].fill = header_fill
    for i, (name, v) in enumerate(top_kols, start=5):
        subs = name_to_subs.get(name)
        label = f"{name} ({subs:,})" if isinstance(subs, (int, float)) and subs else name
        ws_dash[f"D{i}"] = label
        ws_dash[f"E{i}"] = v

    # Top 10 KOLs by Like Rate
    ws_dash["D16"] = "Top 10 KOLs by Like Rate"
    ws_dash["D16"].font = section_font
    ws_dash["D17"] = "KOL"
    ws_dash["E17"] = "Like Rate"
    for cell in ("D17", "E17"):
        ws_dash[cell].font = header_font
        ws_dash[cell].fill = header_fill
    kol_like_rate = []
    for name, v in kol_views.items():
        l = kol_likes.get(name, 0)
        if v:
            kol_like_rate.append((name, l / v))
    for i, (name, lr) in enumerate(sorted(kol_like_rate, key=lambda x: x[1], reverse=True)[:10], start=18):
        subs = name_to_subs.get(name)
        label = f"{name} ({subs:,})" if isinstance(subs, (int, float)) and subs else name
        ws_dash[f"D{i}"] = label
        ws_dash[f"E{i}"] = lr
        ws_dash[f"E{i}"].number_format = "0.00%"

    ws_dash["G3"] = "Top 10 Videos by Views"
    ws_dash["G3"].font = section_font
    ws_dash["G4"] = "Video Title"
    ws_dash["H4"] = "Views"
    for cell in ("G4", "H4"):
        ws_dash[cell].font = header_font
        ws_dash[cell].fill = header_fill
    videos_sorted = sorted(
        rows, key=lambda r: r[idx["Views"]] if isinstance(r[idx["Views"]], (int, float)) else 0, reverse=True
    )[:10]
    for i, r in enumerate(videos_sorted, start=5):
        ws_dash[f"G{i}"] = r[idx["Video Title"]]
        ws_dash[f"H{i}"] = r[idx["Views"]]

    ws_dash["J3"] = "Top 10 Videos by Like Rate"
    ws_dash["J3"].font = section_font
    ws_dash["J4"] = "Video Title"
    ws_dash["K4"] = "Like Rate"
    for cell in ("J4", "K4"):
        ws_dash[cell].font = header_font
        ws_dash[cell].fill = header_fill
    videos_like_rate = []
    for r in rows:
        v = r[idx["Views"]] if isinstance(r[idx["Views"]], (int, float)) else 0
        l = r[idx["Likes"]] if isinstance(r[idx["Likes"]], (int, float)) else 0
        if v:
            videos_like_rate.append((r[idx["Video Title"]], l / v))
    for i, (title, lr) in enumerate(sorted(videos_like_rate, key=lambda x: x[1], reverse=True)[:10], start=5):
        ws_dash[f"J{i}"] = title
        ws_dash[f"K{i}"] = lr
        ws_dash[f"K{i}"].number_format = "0.00%"

    ws_dash["A11"] = "Monthly Publish Trend"
    ws_dash["A11"].font = section_font
    trend = defaultdict(int)
    for r in rows:
        val = r[idx["Published At"]]
        if isinstance(val, datetime):
            key = val.strftime("%Y-%m")
        elif isinstance(val, str) and val:
            try:
                dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
                key = dt.strftime("%Y-%m")
            except Exception:
                continue
        else:
            continue
        trend[key] += 1
    trend_items = sorted(trend.items())
    ws_dash["A12"] = "Month"
    ws_dash["B12"] = "Videos"
    for cell in ("A12", "B12"):
        ws_dash[cell].font = header_font
        ws_dash[cell].fill = header_fill
    for i, (m, c) in enumerate(trend_items, start=13):
        ws_dash[f"A{i}"] = m
        ws_dash[f"B{i}"] = c
    if trend_items:
        chart = LineChart()
        chart.title = "Monthly Publish Trend"
        chart.y_axis.title = "Videos"
        chart.x_axis.title = "Month"
        data_ref = Reference(ws_dash, min_col=2, min_row=12, max_row=12 + len(trend_items))
        cats_ref = Reference(ws_dash, min_col=1, min_row=13, max_row=12 + len(trend_items))
        chart.add_data(data_ref, titles_from_data=True)
        chart.set_categories(cats_ref)
        chart.height = 7
        chart.width = 16
        ws_dash.add_chart(chart, "D11")

    ws_dash["A22"] = "KOL Subscriber Tiers"
    ws_dash["A22"].font = section_font
    bins = [0, 10000, 100000, 1000000, 10000000]
    labels = ["<10k", "10k-100k", "100k-1M", "1M-10M"]
    counts = [0, 0, 0, 0]
    for r in rows:
        subs = r[idx["Channel Subscribers"]] if isinstance(r[idx["Channel Subscribers"]], (int, float)) else 0
        for i in range(len(bins) - 1):
            if bins[i] <= subs < bins[i + 1]:
                counts[i] += 1
                break
    ws_dash["A23"] = "Tier"
    ws_dash["B23"] = "KOL Count"
    for cell in ("A23", "B23"):
        ws_dash[cell].font = header_font
        ws_dash[cell].fill = header_fill
    for i, (label, cnt) in enumerate(zip(labels, counts), start=24):
        ws_dash[f"A{i}"] = label
        ws_dash[f"B{i}"] = cnt
    chart2 = BarChart()
    chart2.title = "KOL Subscriber Tiers"
    chart2.y_axis.title = "KOL Count"
    chart2.x_axis.title = "Tier"
    cats = Reference(ws_dash, min_col=1, min_row=24, max_row=24 + len(labels) - 1)
    data = Reference(ws_dash, min_col=2, min_row=23, max_row=23 + len(labels))
    chart2.add_data(data, titles_from_data=True)
    chart2.set_categories(cats)
    chart2.height = 7
    chart2.width = 12
    ws_dash.add_chart(chart2, "D22")

    ws_dash["G22"] = "Keyword Coverage"
    ws_dash["G22"].font = section_font
    keywords = []
    if filter_keywords:
        keywords = filter_keywords
    elif query:
        keywords = [q.strip() for q in query.split(",") if q.strip()]
    if not keywords:
        keywords = ["hypershell", "exoskeleton", "robot", "wearable"]
    kw_counts = defaultdict(int)
    for r in rows:
        title = (r[idx["Video Title"]] or "")
        t = str(title).lower()
        for k in keywords:
            if k.lower() in t:
                kw_counts[k] += 1
    ws_dash["G23"] = "Keyword"
    ws_dash["H23"] = "Videos"
    for cell in ("G23", "H23"):
        ws_dash[cell].font = header_font
        ws_dash[cell].fill = header_fill
    for i, k in enumerate(keywords, start=24):
        ws_dash[f"G{i}"] = k
        ws_dash[f"H{i}"] = kw_counts.get(k, 0)

    # Apply hyperlinks in dashboard
    for i in range(5, 15):
        cell = ws_dash[f"D{i}"]
        if cell.value:
            base = str(cell.value).split(" (", 1)[0]
            if base in name_to_channel:
                cell.hyperlink = name_to_channel[base]
                cell.hyperlink.tooltip = name_to_channel[base]
                cell.style = "Hyperlink"
    for i in range(18, 28):
        cell = ws_dash[f"D{i}"]
        if cell.value:
            base = str(cell.value).split(" (", 1)[0]
            if base in name_to_channel:
                cell.hyperlink = name_to_channel[base]
                cell.hyperlink.tooltip = name_to_channel[base]
                cell.style = "Hyperlink"
    for i in range(5, 15):
        cell = ws_dash[f"G{i}"]
        if cell.value and cell.value in title_to_video:
            cell.hyperlink = title_to_video[cell.value]
            cell.hyperlink.tooltip = title_to_video[cell.value]
            cell.style = "Hyperlink"
    for i in range(5, 15):
        cell = ws_dash[f"J{i}"]
        if cell.value and cell.value in title_to_video:
            cell.hyperlink = title_to_video[cell.value]
            cell.hyperlink.tooltip = title_to_video[cell.value]
            cell.style = "Hyperlink"
    for col in ["A", "B", "D", "E", "G", "H", "J", "K"]:
        ws_dash.column_dimensions[col].width = 24


def write_excel(rows, out_path, query=None, filter_keywords=None, include_dashboard=True):
    headers = [
        "Platform",
        "KOL Name",
        "Channel Link",
        "Video Title",
        "Video Link",
        "Views",
        "Likes",
        "Published At",
        "Channel Subscribers",
        "Source",
    ]
    wb = Workbook()
    ws = wb.active
    ws.title = "Hypershell KOLs"
    ws.append(headers)
    for r in rows:
        ws.append([r.get(h, "") for h in headers])

    thin = Side(border_style='thin', color='000000')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
        for cell in row:
            cell.border = border

    for r in range(1, ws.max_row + 1):
        ws.row_dimensions[r].height = 20

    for col in ws.columns:
        col_letter = col[0].column_letter
        max_len = 0
        for cell in col:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        width = min(max_len + 4, 60)
        ws.column_dimensions[col_letter].width = max(12, width)

    header_colors = ['F94144','F3722C','F8961E','F9C74F','90BE6D','43AA8B','577590','277DA1']
    for c in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=c)
        fill = PatternFill(start_color=header_colors[(c-1) % len(header_colors)],
                           end_color=header_colors[(c-1) % len(header_colors)],
                           fill_type='solid')
        cell.fill = fill
        cell.font = Font(bold=True, color='FFFFFF')
        cell.alignment = Alignment(vertical='center', horizontal='center', wrap_text=True)

    # Make URL cells clickable
    header_index = {h: i + 1 for i, h in enumerate(headers)}
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for h in ["Channel Link", "Video Link", "Source"]:
            col = header_index[h]
            cell = row[col - 1]
            val = cell.value
            if isinstance(val, str) and val.startswith("http"):
                cell.hyperlink = val
                cell.style = "Hyperlink"

    for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
        for cell in row:
            cell.protection = Protection(locked=(cell.column == 1))

    ws.protection.sheet = True
    ws.protection.enable()

    if include_dashboard:
        build_dashboard(ws, wb, query, filter_keywords)
    wb.save(out_path)


def parse_args(argv):
    query = None
    filter_keywords = None
    target_count = DEFAULT_TARGET_COUNT
    out_path = str(PROJECT_ROOT / "dashboard_output.xlsx")
    for arg in argv[1:]:
        if arg.startswith("--query="):
            query = arg.split("=", 1)[1].strip()
        elif arg.startswith("--filter="):
            filter_keywords = arg.split("=", 1)[1].strip()
        elif arg.startswith("--count="):
            target_count = int(arg.split("=", 1)[1].strip())
        elif arg.startswith("--out="):
            out_path = arg.split("=", 1)[1].strip()
        elif arg == "--caption-filter":
            os.environ["YT_CAPTION_FILTER"] = "1"
    return query, filter_keywords, target_count, out_path


def sanitize_keyword(s):
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9_-]+", "_", s)
    return s.strip("_") or "query"


def make_output_path(query):
    now = datetime.now().strftime("%Y-%m-%d_%H%M")
    raw_keys = [k.strip() for k in (query or "query").split(",") if k.strip()]
    raw_keys = raw_keys[:2]
    keyword = "_".join([re.sub(r"[^a-zA-Z0-9_-]+", "_", k) for k in raw_keys]) or "query"
    return str(PROJECT_ROOT / f"dashboard_{keyword}_{now}.xlsx")


def build_queries(query):
    if not query:
        return DEFAULT_QUERIES
    base = query.strip()
    if "," in base:
        return [q.strip() for q in base.split(",") if q.strip()]
    return [
        base,
        f"{base} exoskeleton",
        f"{base} pro x",
        f"{base} carbon x",
        f"{base} outdoor exoskeleton",
    ]


def main():
    query, filter_kw_raw, target_count, out_path_str = parse_args(sys.argv)
    queries = build_queries(query)
    filter_keywords = None
    if filter_kw_raw:
        filter_keywords = [q.strip() for q in filter_kw_raw.split(",") if q.strip()]

    print("Fetching video IDs...")
    video_ids = fetch_video_ids(queries, target_count, filter_keywords)
    label = query if query else "Hypershell"
    print(f"Found {len(video_ids)} {label}-related videos.")

    rows = fetch_video_details(video_ids)
    # Optional: filter by captions containing keywords
    if filter_keywords:
        rows = filter_by_caption(rows, filter_keywords)
    rows = dedupe_latest_by_channel(rows)

    if out_path_str and ("{keyword}" in out_path_str or "{datetime}" in out_path_str):
        out_path_str = make_output_path(query)
    elif out_path_str and out_path_str.endswith(".xlsx") and "_" not in Path(out_path_str).stem:
        # if no timestamp present, append one
        now = datetime.now().strftime("%Y-%m-%d_%H%M")
        base = out_path_str[:-5]
        out_path_str = f"{base}_{now}.xlsx"
    out_path = Path(out_path_str)
    write_excel(rows, out_path, query=query, filter_keywords=filter_keywords, include_dashboard=True)
    print(f"Wrote {len(rows)} rows to {out_path}")

    # Also generate database list file without Dashboard
    db_path = str(out_path)
    if "dashboard_" in db_path:
        db_path = db_path.replace("dashboard_", "database_", 1)
    else:
        base = out_path.stem
        db_path = str(out_path.with_name(f"database_{base}.xlsx"))
    db_path = Path(db_path)
    write_excel(rows, db_path, query=query, filter_keywords=filter_keywords, include_dashboard=False)
    print(f"Wrote {len(rows)} rows to {db_path}")


if __name__ == "__main__":
    main()
