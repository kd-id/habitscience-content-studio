"""Persistent Multi-Day US Prime Time Scheduling Queue (`output/schedule_state.json`).

Enables "Mode Ngebut" (3x daily production & upload) WITHOUT stacking multiple YouTube videos on the
same day:
  - Each newly produced episode automatically reserves the NEXT unused calendar date for YouTube
    Long (16:00 UTC = 11:00 AM US Eastern / 23:00 WIB) and YouTube Shorts (19:00 UTC = 2:00 PM EST /
    02:00 WIB next day) via official YouTube Data API v3 `status.publishAt`.
  - Facebook Page Reels receives the next valid US Prime Time slot within Meta's official
    [now + 15 min, now + 28 days] scheduling window (`video_state="SCHEDULED"`, `scheduled_publish_time`).
  - State is persisted to `output/schedule_state.json` and auto-committed by GitHub Actions alongside
    `output/history.json` so consecutive cloud runs never collide on the same publish date.
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any


# US Eastern Prime Time slots in UTC (approx. EST / EDT sweet spot for global English HabitSains audience)
DEFAULT_YT_LONG_HOUR_UTC = 16    # 11:00 AM EST / 12:00 PM EDT / 23:00 WIB
DEFAULT_YT_SHORTS_HOUR_UTC = 19  # 02:00 PM EST / 03:00 PM EDT / 02:00 WIB (+1)
US_PRIME_HOURS_UTC = (14, 17, 21)  # 09:00 AM, 12:00 PM, 04:00 PM EST (21:00, 00:00, 04:00 WIB)


def load_schedule_state(state_file: Path) -> dict[str, Any]:
    if not state_file.exists():
        return {}
    try:
        return json.loads(state_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_schedule_state(state_file: Path, state: dict[str, Any]) -> None:
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _parse_iso_utc(raw: str) -> datetime | None:
    txt = str(raw or "").strip()
    if not txt:
        return None
    try:
        dt = datetime.fromisoformat(txt.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _compute_next_long_dt(
    state: dict[str, Any],
    sched_cfg: dict[str, Any],
    now: datetime,
) -> datetime:
    long_hour = int(sched_cfg.get("youtube_long_hour_utc", DEFAULT_YT_LONG_HOUR_UTC))
    weekdays_raw = sched_cfg.get("youtube_long_weekdays")
    weekdays = {int(w) for w in weekdays_raw} if weekdays_raw else set()
    min_gap_days = int(sched_cfg.get("youtube_long_min_gap_days", 3))
    last_long_dt = _parse_iso_utc(str(state.get("last_youtube_long_publish_at", "")))
    min_dt = now + timedelta(minutes=45)

    for day_off in range(0, 90):
        d = (now + timedelta(days=day_off)).date()
        if weekdays and d.weekday() not in weekdays:
            continue
        cand = datetime(d.year, d.month, d.day, long_hour, 0, 0, tzinfo=timezone.utc)
        if cand < min_dt:
            continue
        if last_long_dt is not None and cand < (last_long_dt + timedelta(days=min_gap_days)):
            continue
        return cand
    return (now + timedelta(days=7)).replace(hour=long_hour, minute=0, second=0, microsecond=0)


def should_produce_youtube_long(
    state_file: Path,
    config: dict[str, Any] | None = None,
    now_utc: datetime | None = None,
    force_long: bool = False,
) -> tuple[bool, str]:
    """Gate YouTube Long production to configured weekdays (e.g. Wed & Sun) without queue buildup."""
    if force_long:
        return True, "forced"
    sched_cfg = (config or {}).get("publishing", {}).get("schedule", {})
    if bool(sched_cfg.get("pause_youtube_long", False)):
        return (
            False,
            "Mode Sniper FYP aktif: YouTube Long di-pause sementara untuk pemulihan retensi Shorts 1x/hari.",
        )
    weekdays_raw = sched_cfg.get("youtube_long_weekdays")
    if not weekdays_raw:
        return True, "no_weekday_limit"

    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    state = load_schedule_state(state_file)
    next_long = _compute_next_long_dt(state, sched_cfg, now)
    max_ahead_days = float(sched_cfg.get("max_long_queue_days", 7))
    ahead_days = (next_long - now).total_seconds() / 86400.0
    if ahead_days > max_ahead_days:
        return (
            False,
            f"Antrean YouTube Long masih terjadwal ({ahead_days:.1f} hari ke depan > batas {max_ahead_days:g} hari); fokus Shorts Prime Time.",
        )
    return True, f"Slot YouTube Long berikutnya siap ({next_long.strftime('%Y-%m-%d %H:%M UTC')})."


def allocate_youtube_schedule_slots(
    state_file: Path,
    config: dict[str, Any] | None = None,
    now_utc: datetime | None = None,
    include_long: bool = True,
) -> tuple[str | None, str, dict[str, Any]]:
    """Allocate YouTube Long & Shorts schedule slots at global/US Prime Time.

    - When `youtube_shorts_prime_hours_utc` is configured in `config`, multiple Shorts produced
      on the same day fill the exact configured Prime Time slots (`[12, 16, 21] UTC`) instead of
      drifting weeks into the future.
    - When `youtube_long_weekdays` is configured, Long queues strictly on those weekdays
      (e.g. Wednesday & Sunday at `15:00 UTC`).
    - When `config` omits `youtube_shorts_prime_hours_utc` (legacy/default test callers), preserves
      one-per-distinct-calendar-day behavior (`16:00 UTC` Long, `19:00 UTC` Shorts).
    """
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    sched_cfg = (config or {}).get("publishing", {}).get("schedule", {})
    long_hour = int(sched_cfg.get("youtube_long_hour_utc", DEFAULT_YT_LONG_HOUR_UTC))
    shorts_hour = int(sched_cfg.get("youtube_shorts_hour_utc", DEFAULT_YT_SHORTS_HOUR_UTC))
    prime_shorts_hours = sched_cfg.get("youtube_shorts_prime_hours_utc")
    state = load_schedule_state(state_file)

    if prime_shorts_hours:
        sorted_hours = sorted({int(h) for h in prime_shorts_hours})
        min_dt = now + timedelta(minutes=45)
        last_shorts_dt = _parse_iso_utc(str(state.get("last_youtube_shorts_publish_at", "")))
        shorts_dt: datetime | None = None
        for day_off in range(0, 60):
            d = (now + timedelta(days=day_off)).date()
            for hr in sorted_hours:
                cand = datetime(d.year, d.month, d.day, hr, 0, 0, tzinfo=timezone.utc)
                if cand < min_dt:
                    continue
                if last_shorts_dt is not None and cand <= last_shorts_dt:
                    continue
                shorts_dt = cand
                break
            if shorts_dt is not None:
                break
        if shorts_dt is None:
            shorts_dt = min_dt.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
        shorts_iso = shorts_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        state["last_youtube_shorts_publish_at"] = shorts_iso

        long_iso: str | None = None
        if include_long:
            long_dt = _compute_next_long_dt(state, sched_cfg, now)
            long_iso = long_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            state["last_youtube_long_publish_at"] = long_iso
            state["last_youtube_date"] = long_dt.date().isoformat()

        state["updated_at_utc"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        return long_iso, shorts_iso, state

    last_date_str = str(state.get("last_youtube_date", "")).strip()

    # Minimum valid publish date: today if long_hour is still >= 45 min ahead, else tomorrow!
    today_long_dt = datetime(now.year, now.month, now.day, long_hour, 0, 0, tzinfo=timezone.utc)
    min_date = now.date() if today_long_dt >= now + timedelta(minutes=45) else (now.date() + timedelta(days=1))

    if last_date_str:
        try:
            prev_date = date.fromisoformat(last_date_str)
            target_date = max(prev_date + timedelta(days=1), min_date)
        except ValueError:
            target_date = min_date
    else:
        target_date = min_date

    long_dt = datetime(target_date.year, target_date.month, target_date.day, long_hour, 0, 0, tzinfo=timezone.utc)
    shorts_dt = datetime(target_date.year, target_date.month, target_date.day, shorts_hour, 0, 0, tzinfo=timezone.utc)
    if shorts_dt <= long_dt:
        shorts_dt = long_dt + timedelta(hours=3)

    long_iso = long_dt.strftime("%Y-%m-%dT%H:%M:%SZ") if include_long else None
    shorts_iso = shorts_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    if include_long and long_iso:
        state["last_youtube_date"] = target_date.isoformat()
        state["last_youtube_long_publish_at"] = long_iso
    state["last_youtube_shorts_publish_at"] = shorts_iso
    state["updated_at_utc"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    return long_iso, shorts_iso, state


def compute_facebook_prime_schedule_ts(
    now_utc: datetime | None = None,
    prime_hours_utc: tuple[int, ...] = US_PRIME_HOURS_UTC,
) -> int:
    """Compute the next valid Facebook Reels US Prime Time Unix timestamp (Meta rule: >= 10m and <= 29d ahead)."""
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    min_dt = now + timedelta(minutes=20)  # Safe buffer over Meta's strict 10-minute minimum
    max_dt = now + timedelta(days=28)

    # Pick the earliest US Prime Time slot >= min_dt
    for day_off in range(0, 3):
        d = (now + timedelta(days=day_off)).date()
        for hr in sorted(prime_hours_utc):
            cand = datetime(d.year, d.month, d.day, hr, 0, 0, tzinfo=timezone.utc)
            if min_dt <= cand <= max_dt:
                return int(cand.timestamp())
    return int(min_dt.timestamp())


def allocate_facebook_schedule_ts(
    state_file: Path,
    config: dict[str, Any] | None = None,
    now_utc: datetime | None = None,
) -> tuple[int, dict[str, Any]]:
    """Allocate the next unused Facebook Page Reel US Prime Time slot without same-second collisions."""
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    sched_cfg = (config or {}).get("publishing", {}).get("schedule", {})
    prime_hours_raw = sched_cfg.get("us_prime_hours_utc") or US_PRIME_HOURS_UTC
    sorted_hours = sorted({int(h) for h in prime_hours_raw})
    state = load_schedule_state(state_file)
    last_fb_dt = _parse_iso_utc(str(state.get("last_facebook_publish_at", "")))
    min_dt = now + timedelta(minutes=20)
    max_dt = now + timedelta(days=28)

    chosen: datetime | None = None
    for day_off in range(0, 28):
        d = (now + timedelta(days=day_off)).date()
        for hr in sorted_hours:
            cand = datetime(d.year, d.month, d.day, hr, 0, 0, tzinfo=timezone.utc)
            if cand < min_dt or cand > max_dt:
                continue
            if last_fb_dt is not None and cand <= last_fb_dt:
                continue
            chosen = cand
            break
        if chosen is not None:
            break

    if chosen is None:
        anchor = (last_fb_dt + timedelta(hours=3)) if last_fb_dt else min_dt
        chosen = min(max(min_dt, anchor), max_dt)

    state["last_facebook_publish_at"] = chosen.strftime("%Y-%m-%dT%H:%M:%SZ")
    state["updated_at_utc"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    return int(chosen.timestamp()), state


def should_publish_platform_cooldown(
    state_file: Path,
    platform_key: str,
    config: dict[str, Any] | None = None,
    now_utc: datetime | None = None,
    default_gap_hours: float = 20.0,
) -> tuple[bool, str]:
    """Enforce a per-platform minimum publish gap (anti-flood guard for IG Reels, IG Carousel, Threads)."""
    state_key_map = {
        "instagram_reels": "last_ig_reel_at",
        "instagram_carousel": "last_ig_carousel_at",
        "x_threads": "last_threads_at",
    }
    state_key = state_key_map.get(platform_key, f"last_{platform_key}_at")
    plat_cfg = (config or {}).get("platforms", {}).get(platform_key, {})
    min_gap_h = float(plat_cfg.get("min_gap_hours", default_gap_hours))
    if min_gap_h <= 0:
        return True, f"no_{platform_key}_throttle"

    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    state = load_schedule_state(state_file)
    last_dt = _parse_iso_utc(str(state.get(state_key, "")))
    if last_dt is not None:
        elapsed_h = (now - last_dt).total_seconds() / 3600.0
        if 0 <= elapsed_h < min_gap_h:
            return (
                False,
                f"Jeda {platform_key} minimum {min_gap_h:g} jam (baru {elapsed_h:.1f} jam sejak posting terakhir) — cegah flood & shadow-throttle.",
            )
    return True, "ready"


def should_publish_instagram_carousel(
    state_file: Path,
    config: dict[str, Any] | None = None,
    now_utc: datetime | None = None,
) -> tuple[bool, str]:
    """Throttle Instagram Carousel publishing (default >= 18h gap) so Carousels never spam right after Reels."""
    return should_publish_platform_cooldown(
        state_file=state_file,
        platform_key="instagram_carousel",
        config=config,
        now_utc=now_utc,
        default_gap_hours=18.0,
    )
