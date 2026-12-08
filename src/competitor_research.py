"""Studio v19.1 — Weekly Competitor Research & Content Draft Packager (`src/competitor_research.py`).

Runs weekly (via Antigravity Automation `/schedule` or manual CLI `python -m src.competitor_research`):
  1. Queries YouTube Data API v3 (`_get_youtube_service`) across 4 HabitSains niche search queries
     (quota-friendly: ~404 units total out of 10,000 daily YouTube API quota!).
  2. Fetches exact view, like, and comment counts via `videos.list`, computes engagement rate &
     breakout score, and extracts winning competitor title/hook patterns.
  3. Maps those proven audience hooks onto our 6 streamlined high-performing pillars & upcoming
     unpublished verified topics in `PILLAR_TOPIC_BANKS` (zero fabricated dalil!), checking which
     episodes still need Priority-0 Nano Banana artwork in `assets/episode_art/<slug>/act1.jpg`.
  4. Saves:
       - `output/competitor_insights.json` (consumed automatically by `src/scriptwriter.py`)
       - `output/competitor_research_weekly.md` (human-readable weekly briefing & draft queue)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.config_loader import get_project_paths, load_config, slugify
from src.ideation import PILLAR_TOPIC_BANKS, get_active_islamic_seasons, load_history
from src.media_assets import resolve_pregenerated_episode_art

WIB = timezone(timedelta(hours=7))

DEFAULT_COMPETITOR_QUERIES: tuple[str, ...] = (
    "prophetic habits sunnah brain science",
    "quran mental peace anxiety reminder",
    "islamic morning routine fajr focus",
    "sunnah fasting sleep science islam",
)


def _extract_hook_patterns(videos: list[dict[str, Any]]) -> list[str]:
    """Derive concrete, reusable title/hook patterns observed in top-performing competitor videos."""
    patterns: list[str] = []
    titles = [str(v.get("title") or "") for v in videos]
    q_count = sum(1 for t in titles if "?" in t or re.match(r"^(why|how|what)\b", t.strip(), re.I))
    num_count = sum(1 for t in titles if re.search(r"\b\d+\b", t))
    brain_count = sum(1 for t in titles if re.search(r"\b(brain|mind|anxiety|stress|calm|focus|sleep|science)\b", t, re.I))
    if q_count >= 2:
        patterns.append("Curiosity Question Hook ('Why ...?', 'What Happens When ...?') drives high click-through.")
    if num_count >= 2:
        patterns.append("Specific Number Anchor ('3 Calm Sips', '4-Word Anchor', '20-Min Rest', '14 Hours') increases saves.")
    if brain_count >= 2:
        patterns.append("Faith + Modern Brain Science Bridge (pairing Qur'an/Sunnah with calm nervous system / focus clarity).")
    if not patterns:
        patterns.append("Short, Grade-6 curiosity hook pairing one authentic Sunnah habit with immediate emotional relief.")
    return patterns


def fetch_competitor_videos(
    project_root: Path,
    queries: tuple[str, ...] = DEFAULT_COMPETITOR_QUERIES,
    lookback_days: int = 90,
    max_per_query: int = 6,
) -> list[dict[str, Any]]:
    """Query YouTube Data API v3 for top recent niche videos and enrich with exact statistics."""
    from src.publisher import _get_youtube_service

    yt_res = _get_youtube_service(project_root)
    yt = yt_res[0] if isinstance(yt_res, tuple) else yt_res
    if yt is None:
        return []

    published_after = (datetime.now(timezone.utc) - timedelta(days=lookback_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    video_ids: list[str] = []
    seen: set[str] = set()
    query_map: dict[str, str] = {}

    for q in queries:
        try:
            resp = (
                yt.search()
                .list(
                    part="id,snippet",
                    q=q,
                    type="video",
                    order="viewCount",
                    publishedAfter=published_after,
                    relevanceLanguage="en",
                    maxResults=max_per_query,
                )
                .execute()
            )
            for item in resp.get("items") or []:
                vid = (item.get("id") or {}).get("videoId")
                ch_title = str((item.get("snippet") or {}).get("channelTitle") or "")
                # Skip our own channel so this is pure competitor intelligence
                if not vid or vid in seen or "habitsains" in ch_title.lower():
                    continue
                seen.add(vid)
                video_ids.append(vid)
                query_map[vid] = q
        except Exception as exc:
            print(f"[competitor] Search '{q}' skipped: {exc}", flush=True)

    if not video_ids:
        return []

    enriched: list[dict[str, Any]] = []
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i : i + 50]
        try:
            v_resp = yt.videos().list(part="snippet,statistics,contentDetails", id=",".join(batch)).execute()
        except Exception as exc:
            print(f"[competitor] videos.list batch failed: {exc}", flush=True)
            continue
        for item in v_resp.get("items") or []:
            vid = str(item.get("id") or "")
            sn = item.get("snippet") or {}
            st = item.get("statistics") or {}
            views = int(st.get("viewCount") or 0)
            likes = int(st.get("likeCount") or 0)
            comments = int(st.get("commentCount") or 0)
            eng_pct = round(((likes + comments * 3) / max(views, 1)) * 100.0, 2)
            enriched.append({
                "video_id": vid,
                "url": f"https://www.youtube.com/watch?v={vid}",
                "title": str(sn.get("title") or "").strip(),
                "channel": str(sn.get("channelTitle") or "").strip(),
                "published_at": str(sn.get("publishedAt") or "")[:10],
                "query": query_map.get(vid, ""),
                "views": views,
                "likes": likes,
                "comments": comments,
                "engagement_pct": eng_pct,
                "score": round(views * (1.0 + min(eng_pct, 12.0) / 10.0), 1),
            })

    enriched.sort(key=lambda x: x["score"], reverse=True)
    return enriched


def build_weekly_draft_queue(
    config: dict[str, Any],
    history_file: Path,
    count: int = 12,
) -> list[dict[str, Any]]:
    """Build the ordered upcoming content draft queue across our 6 active pillars (zero duplicates)."""
    hist = load_history(history_file)
    published = {str(h.get("topic") or "").strip().lower() for h in hist}
    last_seen: dict[str, int] = {}
    for idx, h in enumerate(hist):
        key = str(h.get("topic") or "").strip().lower()
        if key:
            last_seen[key] = idx
    rot = (config.get("content_pillars") or {}).get("rotation") or []
    last_pillar = str(hist[-1].get("pillar") or "").strip() if hist else ""
    ids = [str(p.get("id")) for p in rot if isinstance(p, dict) and p.get("id")]
    start_idx = (ids.index(last_pillar) + 1) % len(ids) if (last_pillar in ids and ids) else 0

    active_seasons = get_active_islamic_seasons()
    queues: dict[str, list[dict[str, Any]]] = {}
    for pid in ids:
        bank = PILLAR_TOPIC_BANKS.get(pid) or []
        unused = [item for item in bank if str(item.get("topic") or "").strip().lower() not in published]
        if unused:
            queues[pid] = sorted(
                unused,
                key=lambda item: (
                    0
                    if str(item.get("season") or "").lower() in active_seasons
                    else (1 if not item.get("season") else 2)
                ),
            )
        else:
            queues[pid] = sorted(
                list(bank),
                key=lambda item: (
                    0
                    if str(item.get("season") or "").lower() in active_seasons
                    else 1,
                    last_seen.get(str(item.get("topic") or "").strip().lower(), -1),
                ),
            )

    drafts: list[dict[str, Any]] = []
    cursor = start_idx
    safety = 0
    while len(drafts) < count and safety < count * 4 and ids:
        safety += 1
        pid = ids[cursor % len(ids)]
        cursor += 1
        if not queues.get(pid):
            continue
        item = queues[pid].pop(0)
        topic = str(item.get("topic") or "").strip()
        pre = resolve_pregenerated_episode_art({"topic": topic})
        drafts.append({
            "slot": len(drafts) + 1,
            "pillar": pid,
            "topic": topic,
            "slug": slugify(topic, max_length=48),
            "hook": str(item.get("hook") or "").strip(),
            "angle": str(item.get("angle") or "").strip(),
            "citation": str((item.get("dalil") or {}).get("citation") or "").strip(),
            "has_nano_banana_art": bool(pre.get("act1")),
        })
    return drafts


def run_weekly_competitor_research(
    project_root: Path | None = None,
    config_path: Path | None = None,
    offline_mock_videos: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Execute weekly competitor intelligence + next-week content draft packaging."""
    paths = get_project_paths()
    root = project_root or paths.root
    cfg = load_config(config_path=config_path, project_root=root)

    videos = (
        list(offline_mock_videos)
        if offline_mock_videos is not None
        else fetch_competitor_videos(project_root=root)
    )
    top_videos = videos[:12]
    patterns = _extract_hook_patterns(top_videos)
    history_file = (root / "output" / "history.json") if project_root is not None else paths.history_file
    drafts = build_weekly_draft_queue(config=cfg, history_file=history_file, count=12)
    needs_art = [d for d in drafts if not d["has_nano_banana_art"] and d["pillar"] != "islamic_science_qa_pov"]

    now_wib = datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S WIB")
    payload: dict[str, Any] = {
        "updated_at_wib": now_wib,
        "competitor_videos_analyzed": len(videos),
        "top_competitor_videos": top_videos,
        "winning_hook_patterns": patterns,
        "top_competitor_titles": [v["title"] for v in top_videos[:6]],
        "weekly_draft_queue": drafts,
        "episodes_needing_nano_banana_art": [d["slug"] for d in needs_art],
    }

    out_dir = root / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "competitor_insights.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    md: list[str] = [
        "# Laporan Riset Kompetitor Mingguan & Antrean Draf Konten",
        "",
        f"**Diperbarui:** {now_wib} | **Video Kompetitor Dianalisis:** {len(videos)} | **Draf Minggu Depan:** {len(drafts)} episode",
        "",
        "## 1. Pola Hook & Judul Kompetitor Paling Kuat Minggu Ini",
        "",
    ]
    for pat in patterns:
        md.append(f"- {pat}")

    md.extend([
        "",
        "## 2. Top Video Kompetitor Niche HabitSains (90 Hari Terakhir)",
        "",
        "| # | Channel | Judul | Views | Engagement | Tanggal |",
        "| :-: | :--- | :--- | ---: | ---: | :--- |",
    ])
    for idx, v in enumerate(top_videos[:10], start=1):
        t_clean = v["title"].replace("|", "/")[:68]
        ch_clean = v["channel"].replace("|", "/")[:24]
        md.append(f"| {idx} | {ch_clean} | [{t_clean}]({v['url']}) | {v['views']:,} | {v['engagement_pct']}% | {v['published_at']} |")

    md.extend([
        "",
        "## 3. Antrean Draf Konten Minggu Depan (6 Pilar Aktif, Dalil Terverifikasi)",
        "",
        "| Slot | Pilar | Topik | Dalil | Nano Banana Art |",
        "| :-: | :--- | :--- | :--- | :-: |",
    ])
    for d in drafts:
        art_badge = "3D WebGL" if d["pillar"] == "islamic_science_qa_pov" else ("✅ Siap" if d["has_nano_banana_art"] else "⚠️ Perlu Generate")
        md.append(f"| #{d['slot']} | `{d['pillar']}` | {d['topic'].replace('|', '/')} | `{d['citation']}` | {art_badge} |")

    md_path = out_dir / "competitor_research_weekly.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"[competitor] Saved weekly report -> {md_path} ({len(videos)} videos, {len(drafts)} drafts)", flush=True)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HabitSains Weekly Competitor Research & Draft Packager")
    parser.add_argument("--config", type=str, default=None, help="Optional path to channel_config.yaml")
    args = parser.parse_args(argv)
    run_weekly_competitor_research(config_path=Path(args.config).resolve() if args.config else None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
