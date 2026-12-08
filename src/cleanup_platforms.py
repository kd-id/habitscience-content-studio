"""Idempotent live cleanup & branding sync across YouTube, Facebook Page, and Threads.

Usage:
  python -m src.cleanup_platforms --dry-run   # Audit actions & exact YouTube quota budget (safe, zero writes)
  python -m src.cleanup_platforms --apply     # Execute live cleanup, playlists, YAML update & schedule sync
"""

from __future__ import annotations

import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
import yaml
from dotenv import load_dotenv

from src.config_loader import get_project_paths
from src.publisher import _get_youtube_service
from src.scheduler_state import load_schedule_state, save_schedule_state
from src.social_publishers import META_GRAPH_BASE, THREADS_API_BASE, _resolve_fb_page_token


CHANNEL_DESCRIPTION = (
    "Ancient Sunnah. Modern Brain Science.\n\n"
    "HabitSains shares authentic Prophetic habits, verified Qur'an & Sahih Hadith "
    "reflections, and simple everyday brain science to help calm anxious thoughts, "
    "deepen focus, and build steady daily peace.\n\n"
    "Every episode connects:\n"
    "1. Verified Guidance — 100% authentic Qur'an verses & Sahih Hadith\n"
    "2. Brain & Habit Clarity — why our nervous system responds so deeply\n"
    "3. Gentle Daily Practice — tiny realistic steps you can start today\n\n"
    "Daily Shorts • Deep-Dive Episodes Wednesday & Sunday\n"
    "Subscribe and walk this calm Prophetic rhythm together."
)

CHANNEL_KEYWORDS = (
    '"prophetic habits" "islamic reminders" "quran wisdom" "sahih hadith" '
    '"mental peace in islam" "habit science" "sunnah lifestyle" "calming anxiety quran" '
    '"neuroscience of prayer" "habitsains" "mindful muslim" "rajab preparation"'
)

# Exact 0-view duplicate public uploads (verified copies of published videos)
YT_DUPLICATE_DELETE_IDS: tuple[str, ...] = ("AXqJMmVmPPA", "eytFpTjdVO8")

# 4 off-niche secular public videos to revert to private
YT_SECULAR_PRIVATE_IDS: tuple[str, ...] = ("8Mhpatu-7mA", "Ft-zCxDQUvo", "O8itVKXQfLc", "msjbalDs-QY")

# Clean complete public titles (removing ugly '...' cutoffs cleanly)
YT_CLEAN_TITLES: dict[str, str] = {
    "rrIqfwRUp-U": "Leaving What Doesn't Concern You: Prophetic Peace #Shorts",
    "h-n2jAkqS_E": "Why Waking Up for Fajr Makes Your Brain Sharper #Shorts",
    "lhYfAnUTzn0": "Why Waking Up for Fajr Makes Your Brain Sharper Than Sleeping In",
    "EBvzIkbBVUw": "The Prophetic 1/3 Stomach Rule for Clearer Focus #Shorts",
    "ycnpL6cXXzs": "The Prophetic 1/3 Stomach Rule: Why Overeating Causes Brain Fog",
    "rCe4y7-nBzE": "Why Small Daily Habits Beat Big Bursts of Motivation #Shorts",
    "wXdjYJmOir8": "Why Small Daily Habits Beat Big Motivation (Sunnah of Istiqamah)",
}

# Matching published Long deep-dives for public Shorts descriptions
YT_SHORTS_TO_LONG_BRIDGE: dict[str, str] = {
    "h-n2jAkqS_E": "lhYfAnUTzn0",
    "EBvzIkbBVUw": "ycnpL6cXXzs",
    "LJPlu7xS6OI": "z95t5-IYv8A",
    "rCe4y7-nBzE": "wXdjYJmOir8",
    "E-pLAl4244o": "DvVr3oCl-Bw",
    "Aj0lzHK_GOE": "zaTtlf0PhR8",
    "kfNF21fCd0M": "03WUYvEn8UU",
    "NNySn6HJEug": "Kq85KJpngiE",
    "9K5N7ma3z54": "pf0p1RqBXLU",
    "QGvJFDE-5Oo": "gmLVyCTy9Uk",
}

# Two real-length scheduled Longs kept and aligned to official Wed & Sun 15:00 UTC cadence
YT_KEEP_RESCHEDULE_LONGS: dict[str, str] = {
    "Y_squc3Jlq0": "2026-12-09T15:00:00Z",  # Wednesday 10m20s
    "Sf16BpUjRuc": "2026-12-13T15:00:00Z",  # Sunday 6m08s
}
YT_KEEP_SCHEDULED_SHORT_ID = "irqwaMZyx8w"  # Today Dec 8 12:00 UTC v21.6 Short

PLAYLIST_SPECS: list[tuple[str, str, str]] = [
    (
        "shorts",
        "Prophetic Habits & Brain Science (Shorts)",
        "Daily 40-55 second reflections pairing authentic Sunnah & Qur'an wisdom with calm everyday brain science.",
    ),
    (
        "longs",
        "Sunnah Deep Dives (Full Episodes)",
        "Calm Wednesday & Sunday deep dives into Prophetic daily rhythms, emotional clarity, and lasting habit design.",
    ),
    (
        "quran",
        "Qur'an Wisdom & Mental Peace",
        "Sacred Qur'anic verses with calm recitation and science-backed reflections for anxious hearts and restless minds.",
    ),
    (
        "hadith",
        "Authentic Hadith Stories & Reflections",
        "Verified Sahih Hadith insights showing how the Prophet (peace be upon him) protected calm, focus, and gentleness.",
    ),
    (
        "rajab_ramadan",
        "Rajab & Ramadan 60-Day Reset (1448 H)",
        "Preparing calm hearts and steady daily habits from Rajab and Sha'ban into Ramadan.",
    ),
]

# Facebook exact duplicate Fajr Reel + 2 secular off-niche Reels (+ matching Page post IDs if distinct)
FB_DELETE_TARGETS: list[dict[str, str]] = [
    {"label": "Duplicate Fajr Reel", "reel_id": "1206250688496035", "post_id": "1517824001848082_1776375681158373"},
    {"label": "Secular Phone Face-Down Reel", "reel_id": "1147155471226922", "post_id": "1517824001848082_1770761755053099"},
    {"label": "Secular Burnout Reel", "reel_id": "1679406323549773", "post_id": "1517824001848082_1770349655094309"},
]

# Threads exact duplicate Fajr, Muse promo, and 2 secular off-niche posts
THREADS_DELETE_TARGETS: list[tuple[str, str]] = [
    ("18453910531120861", "Duplicate Fajr post"),
    ("18081727331754850", "Off-niche Muse AI referral promo"),
    ("18141534982724268", "Secular Phone Face-Down post"),
    ("18140640016644833", "Secular Dopamine Coupling post"),
]


def _iso_duration_sec(iso_dur: str) -> int:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", str(iso_dur or ""))
    if not m:
        return 0
    return int(m.group(1) or 0) * 3600 + int(m.group(2) or 0) * 60 + int(m.group(3) or 0)


def _fetch_all_youtube_videos(service: Any) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    ch_resp = service.channels().list(part="snippet,brandingSettings,contentDetails,statistics", mine=True).execute()
    ch = (ch_resp.get("items") or [{}])[0]
    uploads_pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]

    vid_ids: list[str] = []
    seen_ids: set[str] = set()
    page_tok: str | None = None
    while len(vid_ids) < 200:
        res = service.playlistItems().list(
            part="contentDetails", playlistId=uploads_pl, maxResults=50, pageToken=page_tok
        ).execute()
        for it in res.get("items") or []:
            vid = str((it.get("contentDetails") or {}).get("videoId") or "")
            if vid and vid not in seen_ids:
                seen_ids.add(vid)
                vid_ids.append(vid)
        page_tok = res.get("nextPageToken")
        if not page_tok:
            break

    details: list[dict[str, Any]] = []
    for i in range(0, len(vid_ids), 50):
        vr = service.videos().list(part="snippet,status,contentDetails,statistics", id=",".join(vid_ids[i : i + 50])).execute()
        details.extend(vr.get("items") or [])
    return ch, details


def _update_channel_playlists_yaml(config_path: Path, playlist_ids: dict[str, str]) -> None:
    if not config_path.exists() or not playlist_ids:
        return
    raw_text = config_path.read_text(encoding="utf-8")
    data = yaml.safe_load(raw_text) or {}
    if data.get("platforms", {}).get("youtube_playlists") == playlist_ids:
        return

    block_lines = ["  youtube_playlists:"]
    for k, pid in playlist_ids.items():
        block_lines.append(f'    {k}: "{pid}"')
    new_block = "\n".join(block_lines)

    pattern = re.compile(r"\n  youtube_playlists:\n(?:    [^\n]+\n?)+")
    if pattern.search(raw_text):
        updated = pattern.sub("\n" + new_block + "\n", raw_text)
    else:
        anchor = '    adapter: "direct"\n\npublishing:'
        if anchor not in raw_text:
            anchor = "\npublishing:"
            updated = raw_text.replace(anchor, "\n" + new_block + anchor, 1)
        else:
            updated = raw_text.replace(anchor, '    adapter: "direct"\n' + new_block + "\n\npublishing:", 1)
    config_path.write_text(updated, encoding="utf-8")


def _cleanup_youtube(project_root: Path, apply: bool) -> dict[str, Any]:
    service, err = _get_youtube_service(project_root)
    if not service:
        return {"status": "PENDING_AUTH", "error": err}

    ch, videos = _fetch_all_youtube_videos(service)
    by_id = {v["id"]: v for v in videos}
    existing_pls = service.playlists().list(part="snippet,status,contentDetails", mine=True, maxResults=50).execute().get("items") or []
    existing_pl_by_title = {p["snippet"]["title"]: p for p in existing_pls}

    quota_units = 10  # initial list reads
    report: dict[str, Any] = {
        "channel_id": ch.get("id"),
        "unique_videos": len(videos),
        "actions": [],
        "errors": [],
    }

    # 1. Channel banner + branding metadata
    bs = ch.get("brandingSettings") or {}
    ch_bs = dict(bs.get("channel") or {})
    img_bs = dict(bs.get("image") or {})
    banner_jpg = project_root / "branding_kit" / "youtube_banner_2560x1440.jpg"
    needs_banner = not bool(img_bs.get("bannerExternalUrl")) and banner_jpg.exists()
    needs_profile = (
        "HabitSains shares authentic Prophetic habits" not in str(ch_bs.get("description") or "")
        or "prophetic habits" not in str(ch_bs.get("keywords") or "").lower()
        or ch_bs.get("defaultLanguage") != "en"
    )
    if needs_banner:
        quota_units += 50
    if needs_banner or needs_profile:
        quota_units += 50
        report["actions"].append(f"Update YT banner={needs_banner}, description/keywords/lang/country={needs_profile}")

    # 2. Delete 0-view exact duplicates
    to_delete = [vid for vid in YT_DUPLICATE_DELETE_IDS if vid in by_id]
    quota_units += 50 * len(to_delete)
    if to_delete:
        report["actions"].append(f"Delete {len(to_delete)} duplicate YT videos: {to_delete}")

    # 3. Private 4 off-niche secular public videos
    to_private = [
        vid for vid in YT_SECULAR_PRIVATE_IDS
        if vid in by_id and by_id[vid]["status"].get("privacyStatus") == "public"
    ]
    quota_units += 50 * len(to_private)
    if to_private:
        report["actions"].append(f"Set {len(to_private)} secular public YT videos to private: {to_private}")

    # 4. Fix public Islamic titles / descriptions / language
    skip_set = set(to_delete) | set(YT_SECULAR_PRIVATE_IDS)
    snippet_updates: list[tuple[str, dict[str, Any]]] = []
    for vid, v in by_id.items():
        if vid in skip_set or v["status"].get("privacyStatus") != "public":
            continue
        sn = dict(v["snippet"])
        orig_title = sn.get("title", "")
        orig_desc = sn.get("description", "")
        orig_lang = sn.get("defaultLanguage")
        orig_audio_lang = sn.get("defaultAudioLanguage")

        new_title = YT_CLEAN_TITLES.get(vid, orig_title)
        new_desc = orig_desc
        bridge_long = YT_SHORTS_TO_LONG_BRIDGE.get(vid, "")
        if bridge_long and bridge_long not in new_desc and "youtu.be/" not in new_desc:
            new_desc = f"{new_desc.rstrip()}\n\nFull deep dive → https://youtu.be/{bridge_long}".strip()

        if new_title != orig_title or new_desc != orig_desc or orig_lang != "en" or orig_audio_lang != "en":
            new_sn = {
                "title": new_title,
                "description": new_desc,
                "categoryId": str(sn.get("categoryId") or "27"),
                "tags": list(sn.get("tags") or []),
                "defaultLanguage": "en",
                "defaultAudioLanguage": "en",
            }
            snippet_updates.append((vid, new_sn))

    # 5. Clean scheduled queue
    sched_keep_short_update: tuple[str, dict[str, Any]] | None = None
    if YT_KEEP_SCHEDULED_SHORT_ID in by_id:
        v = by_id[YT_KEEP_SCHEDULED_SHORT_ID]
        sn = v["snippet"]
        if sn.get("defaultLanguage") != "en" or sn.get("defaultAudioLanguage") != "en":
            sched_keep_short_update = (
                YT_KEEP_SCHEDULED_SHORT_ID,
                {
                    "title": sn.get("title", ""),
                    "description": sn.get("description", ""),
                    "categoryId": str(sn.get("categoryId") or "27"),
                    "tags": list(sn.get("tags") or []),
                    "defaultLanguage": "en",
                    "defaultAudioLanguage": "en",
                },
            )

    resched_longs: list[tuple[str, str, dict[str, Any]]] = []
    for vid, target_iso in YT_KEEP_RESCHEDULE_LONGS.items():
        if vid in by_id:
            v = by_id[vid]
            sn = v["snippet"]
            cur_pub = str(v["status"].get("publishAt") or "")
            if not cur_pub.startswith(target_iso[:19]) or sn.get("defaultLanguage") != "en" or sn.get("defaultAudioLanguage") != "en":
                resched_longs.append(
                    (
                        vid,
                        target_iso,
                        {
                            "title": sn.get("title", ""),
                            "description": sn.get("description", ""),
                            "categoryId": str(sn.get("categoryId") or "27"),
                            "tags": list(sn.get("tags") or []),
                            "defaultLanguage": "en",
                            "defaultAudioLanguage": "en",
                        },
                    )
                )

    unschedule_ids: list[str] = []
    for vid, v in by_id.items():
        pub_at = str(v["status"].get("publishAt") or "")
        if not pub_at:
            continue
        if vid == YT_KEEP_SCHEDULED_SHORT_ID or vid in YT_KEEP_RESCHEDULE_LONGS:
            continue
        if pub_at >= "2026-12-09T00:00:00":
            unschedule_ids.append(vid)

    quota_units += 50 * len(snippet_updates)
    if sched_keep_short_update:
        quota_units += 50
    quota_units += 50 * len(resched_longs)
    quota_units += 50 * len(unschedule_ids)

    report["actions"].append(f"Update {len(snippet_updates)} public Islamic video snippets (titles/bridges/lang=en)")
    if sched_keep_short_update:
        report["actions"].append(f"Set lang=en on kept Dec 8 Short {YT_KEEP_SCHEDULED_SHORT_ID}")
    report["actions"].append(f"Reschedule {len(resched_longs)} true-length Longs to Wed/Sun 15:00 UTC")
    report["actions"].append(f"Unschedule {len(unschedule_ids)} old pre-v21.6 Dec 12-28 queue items back to private drafts")

    # 6. Playlists (5 playlists + up to remaining budget capped strictly <= 4,100 total units!)
    pls_to_create = [spec for spec in PLAYLIST_SPECS if spec[1] not in existing_pl_by_title]
    quota_units += 50 * len(pls_to_create)
    report["actions"].append(f"Ensure 5 YouTube playlists (create {len(pls_to_create)}, existing {len(PLAYLIST_SPECS) - len(pls_to_create)})")

    # Check remaining budget strictly so cleanup stays lean across runs (~600 units max for playlist items here)
    public_islamic = [
        v for vid, v in by_id.items()
        if vid not in skip_set and v["status"].get("privacyStatus") == "public"
    ]
    # Count only videos not already present in their target playlist
    max_playlist_inserts = max(0, min(10, (4100 - quota_units) // 50))
    planned_pl_inserts = min(len(public_islamic), max_playlist_inserts)
    quota_units_with_pl = quota_units + 50 * planned_pl_inserts
    report["actions"].append(f"Populate up to {planned_pl_inserts} public videos into main Shorts/Longs playlists")
    report["estimated_quota_units"] = quota_units_with_pl

    if not apply:
        return report

    # ---- APPLY WRITES CAREFULLY (stopping cleanly on quotaExceeded) ----
    def _is_quota_err(exc: Exception) -> bool:
        return "quotaexceeded" in str(exc).lower()

    # A) Channel banner & branding
    if needs_banner or needs_profile:
        try:
            banner_url = img_bs.get("bannerExternalUrl", "")
            if needs_banner:
                from googleapiclient.http import MediaFileUpload
                b_res = service.channelBanners().insert(
                    media_body=MediaFileUpload(str(banner_jpg), mimetype="image/jpeg")
                ).execute()
                banner_url = str(b_res.get("url") or banner_url)

            ch_bs.update({
                "description": CHANNEL_DESCRIPTION,
                "keywords": CHANNEL_KEYWORDS,
                "defaultLanguage": "en",
                "country": "US",
            })
            upd_body = {
                "id": ch["id"],
                "brandingSettings": {
                    "channel": ch_bs,
                    **({"image": {**img_bs, "bannerExternalUrl": banner_url}} if banner_url else {}),
                },
            }
            try:
                service.channels().update(part="brandingSettings", body=upd_body).execute()
            except Exception as exc:
                if "country" in str(exc).lower() or "400" in str(exc):
                    ch_bs.pop("country", None)
                    upd_body["brandingSettings"]["channel"] = ch_bs
                    service.channels().update(part="brandingSettings", body=upd_body).execute()
                else:
                    raise
            report["banner_applied"] = bool(banner_url)
            report["channel_profile_updated"] = True
        except Exception as exc:
            report["errors"].append(f"channel branding update: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                return report

    # B) Delete duplicates
    deleted_ok = []
    for vid in to_delete:
        try:
            service.videos().delete(id=vid).execute()
            deleted_ok.append(vid)
        except Exception as exc:
            report["errors"].append(f"delete {vid}: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                return report
    report["deleted_duplicates"] = deleted_ok

    # C) Private secular public videos
    privated_ok = []
    for vid in to_private:
        try:
            service.videos().update(
                part="status",
                body={"id": vid, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False}},
            ).execute()
            privated_ok.append(vid)
        except Exception as exc:
            report["errors"].append(f"private {vid}: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                return report
    report["privated_secular"] = privated_ok

    # D) Public Islamic snippets + Dec 8 Short lang
    updated_snippets = []
    all_sn_updates = list(snippet_updates)
    if sched_keep_short_update:
        all_sn_updates.append(sched_keep_short_update)
    for vid, new_sn in all_sn_updates:
        try:
            service.videos().update(part="snippet", body={"id": vid, "snippet": new_sn}).execute()
            updated_snippets.append(vid)
        except Exception as exc:
            report["errors"].append(f"snippet {vid}: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                return report
    report["updated_snippets"] = len(updated_snippets)

    # E) Reschedule 2 true-length Longs
    resched_ok = []
    for vid, target_iso, new_sn in resched_longs:
        try:
            service.videos().update(
                part="snippet,status",
                body={
                    "id": vid,
                    "snippet": new_sn,
                    "status": {
                        "privacyStatus": "private",
                        "publishAt": target_iso,
                        "selfDeclaredMadeForKids": False,
                    },
                },
            ).execute()
            resched_ok.append(f"{vid}->{target_iso}")
        except Exception as exc:
            report["errors"].append(f"reschedule {vid}: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                return report
    report["rescheduled_longs"] = resched_ok

    # F) Unschedule old Dec 12-28 queue items safely (omitting publishAt)
    unsched_ok = []
    for vid in unschedule_ids:
        try:
            service.videos().update(
                part="status",
                body={"id": vid, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False}},
            ).execute()
            unsched_ok.append(vid)
        except Exception as exc:
            report["errors"].append(f"unschedule {vid}: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                return report
    report["unscheduled_count"] = len(unsched_ok)

    # G) Create 5 Playlists & save IDs to channel_config.yaml
    playlist_id_map: dict[str, str] = {}
    for slug_key, pl_title, pl_desc in PLAYLIST_SPECS:
        if pl_title in existing_pl_by_title:
            playlist_id_map[slug_key] = existing_pl_by_title[pl_title]["id"]
            continue
        try:
            pl_res = service.playlists().insert(
                part="snippet,status",
                body={
                    "snippet": {"title": pl_title, "description": pl_desc, "defaultLanguage": "en"},
                    "status": {"privacyStatus": "public"},
                },
            ).execute()
            playlist_id_map[slug_key] = pl_res["id"]
        except Exception as exc:
            report["errors"].append(f"create playlist {pl_title}: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                break
    report["playlists"] = playlist_id_map
    if playlist_id_map:
        _update_channel_playlists_yaml(project_root / "config" / "channel_config.yaml", playlist_id_map)

    # H) Populate primary playlist items (skipping videos already present, capped safely for daily upload headroom)
    existing_items_by_pl: dict[str, set[str]] = {}
    for slug_key in ("shorts", "longs"):
        pid = playlist_id_map.get(slug_key, "")
        seen_v: set[str] = set()
        if pid:
            try:
                p_items = service.playlistItems().list(part="contentDetails", playlistId=pid, maxResults=50).execute().get("items") or []
                seen_v = {str((it.get("contentDetails") or {}).get("videoId") or "") for it in p_items}
            except Exception:
                pass
        existing_items_by_pl[slug_key] = seen_v

    added_pl_count = 0
    for v in public_islamic:
        if added_pl_count >= max_playlist_inserts:
            break
        vid = v["id"]
        dur_s = _iso_duration_sec(v["contentDetails"].get("duration", ""))
        is_sh = dur_s <= 62 or "#shorts" in str(v["snippet"].get("title", "")).lower()
        target_key = "shorts" if is_sh else "longs"
        pid = playlist_id_map.get(target_key, "")
        if not pid or vid in existing_items_by_pl.get(target_key, set()):
            continue
        try:
            service.playlistItems().insert(
                part="snippet",
                body={"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}},
            ).execute()
            existing_items_by_pl[target_key].add(vid)
            added_pl_count += 1
        except Exception as exc:
            report["errors"].append(f"playlist item {vid}: {exc}")
            if _is_quota_err(exc):
                report["quota_stopped"] = True
                break
    report["playlist_items_added"] = added_pl_count
    return report


def _cleanup_facebook(apply: bool) -> dict[str, Any]:
    tok = os.getenv("FB_PAGE_ACCESS_TOKEN", "").strip() or os.getenv("META_ACCESS_TOKEN", "").strip()
    fb_id = os.getenv("FB_PAGE_ID", "").strip()
    if not tok or not fb_id:
        return {"status": "PENDING_AUTH"}

    page_tok = _resolve_fb_page_token(tok, fb_id)
    report: dict[str, Any] = {"page_id": fb_id, "deleted": [], "profile_api": None, "manual_needed": []}

    if not apply:
        report["planned_deletes"] = [t["label"] for t in FB_DELETE_TARGETS]
        return report

    for t in FB_DELETE_TARGETS:
        deleted_this = False
        for obj_key in ("post_id", "reel_id"):
            oid = t[obj_key]
            try:
                r = requests.delete(f"{META_GRAPH_BASE}/{oid}", params={"access_token": page_tok}, timeout=20)
                if r.ok:
                    report["deleted"].append({"label": t["label"], "deleted_id": oid, "kind": obj_key})
                    deleted_this = True
                    break
                else:
                    report.setdefault("delete_attempts", []).append(
                        {"label": t["label"], "id": oid, "http": r.status_code, "resp": r.text[:160]}
                    )
            except Exception as exc:
                report.setdefault("delete_attempts", []).append({"label": t["label"], "id": oid, "err": str(exc)})
        if not deleted_this:
            report["manual_needed"].append(f"Hapus manual FB Reel: {t['label']} ({t['reel_id']})")

    try:
        pr = requests.post(
            f"{META_GRAPH_BASE}/{fb_id}",
            data={
                "about": "Ancient Sunnah. Modern Brain Science. Authentic Qur'an & Sahih Hadith reflections for calm focus.",
                "website": "https://youtube.com/@habitsains",
                "access_token": page_tok,
            },
            timeout=20,
        )
        report["profile_api"] = {"http": pr.status_code, "body": pr.text[:240]}
        if not pr.ok:
            report["manual_needed"].append("Update Nama/About/Website/Avatar/Cover FB Page via Browser UI")
    except Exception as exc:
        report["profile_api"] = {"err": str(exc)}
    return report


def _cleanup_threads(apply: bool) -> dict[str, Any]:
    tok = os.getenv("THREADS_ACCESS_TOKEN", "").strip()
    uid = os.getenv("THREADS_USER_ID", "").strip()
    if not tok or not uid:
        return {"status": "PENDING_AUTH"}

    report: dict[str, Any] = {"user_id": uid, "deleted": [], "manual_needed": []}
    if not apply:
        report["planned_deletes"] = [f"{tid} ({lbl})" for tid, lbl in THREADS_DELETE_TARGETS]
        return report

    for tid, lbl in THREADS_DELETE_TARGETS:
        try:
            r = requests.delete(f"{THREADS_API_BASE}/{tid}", params={"access_token": tok}, timeout=20)
            if r.ok:
                report["deleted"].append({"id": tid, "label": lbl})
            else:
                report["manual_needed"].append(f"Threads DELETE {tid} ({lbl}) HTTP {r.status_code}: {r.text[:140]}")
        except Exception as exc:
            report["manual_needed"].append(f"Threads DELETE {tid} error: {exc}")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HabitSains Multi-Platform Cleanup & Schedule Sync")
    mode_grp = parser.add_mutually_exclusive_group()
    mode_grp.add_argument("--dry-run", action="store_true", help="Preview cleanup actions without mutating live accounts")
    mode_grp.add_argument("--apply", action="store_true", help="Execute live cleanup across YT, FB, Threads & state files")
    args = parser.parse_args(argv)
    apply = bool(args.apply)

    paths = get_project_paths()
    load_dotenv(paths.root / ".env", override=False)

    yt_res = _cleanup_youtube(paths.root, apply=apply)
    fb_res = _cleanup_facebook(apply=apply)
    th_res = _cleanup_threads(apply=apply)

    if apply:
        sched_file = paths.output_dir / "schedule_state.json"
        st = load_schedule_state(sched_file)
        st.update({
            "last_youtube_date": "2026-12-13",
            "last_youtube_long_publish_at": "2026-12-13T15:00:00Z",
            "last_youtube_shorts_publish_at": "2026-12-08T12:00:00Z",
            "last_facebook_publish_at": st.get("last_facebook_publish_at") or "2026-12-08T12:00:00Z",
            "updated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        })
        save_schedule_state(sched_file, st)

    summary = {"mode": "apply" if apply else "dry-run", "youtube": yt_res, "facebook": fb_res, "threads": th_res}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
