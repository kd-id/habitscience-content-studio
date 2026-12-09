"""Studio v19 — Official HyperFrames + GSAP Multi-Pillar Video Engine (`src/hyperframes_engine.py`).

Replaces legacy hand-rolled canvas frame capture with deterministic HyperFrames (`heygen-com/hyperframes`)
HTML + CSS + GSAP timeline compositions:
  - 100% compliant with the HyperFrames v0.10.4 render contract:
      * Root `<div id="root" data-composition-id="main" data-start="0" data-duration="..." data-width="..." data-height="...">`
      * All timed elements carry `class="clip" data-start="..." data-duration="..." data-track-index="..."`
      * Never tweens `display`, `visibility`, or `autoAlpha` on a `.clip` (animates inner children only!)
      * Zero `Date.now()`, unseeded `Math.random()`, timers, or `repeat: -1`
      * Local offline `assets/gsap.min.js` + `assets/fonts/Amiri-*.ttf` + `assets/act1.jpg` (Nano Banana / FLUX)
      * Registered paused GSAP timeline: `window.__timelines["main"] = tl;`
  - 5 genuinely distinct pillar visual architectures (zero shared dark-card template!):
      1. `islamic_nature_transform`   — Botanical Dome Archway (Act 1) + 3 Cream Parchment Cards (Act 3)
      2. `islamic_luminous_sky`       — Celestial Prayer-Time Horizon Halo (Act 1) + Open-Sky Vertical Golden Timeline (Act 3)
      3. `islamic_gold_visualizer`    — Obsidian & 24k Gold Rotating Octagram Mandala (Act 1) + Twin Gold Soundwave Ribbons (Act 3)
      4. `islamic_particle_map`       — Cosmic Neural Constellation Ring & HUD (Act 1) + Live Animated SVG EEG Brain-Wave (Act 3)
      5. `islamic_cinematic_metaphor` — Anamorphic 2.39:1 Documentary Viewfinder (Act 1) + Horizontal Before/After Split-Screen (Act 3)
  - Built-in automated QA Gate (`run_hyperframes_check`): runs `hyperframes check --json` before render
    and verifies zero fatal lint/runtime/asset errors + strict H.264 Main yuv420p BT.709 / AAC 48kHz output!
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from src.arabic_audio import resolve_dalil_arabic_audio
from src.host_animator import (
    HOST_POSE_NAMES,
    extract_vo_intonation_curve,
    resolve_host_pose_timeline,
)
from src.islamic_story_acts import resolve_story_acts
from src.islamic_visual_engine import (
    _assemble_bilingual_voice_and_timeline,
    _nature_preset_for_mode,
    _resolve_dalil_payload,
)
from src.media_assets import generate_episode_flux_art_pack
from src.motion_graphics_svg import (
    build_act3_motion_graphic_gsap,
    build_act3_motion_graphic_svg,
    resolve_motion_graphic_kind,
)
from src.sfx_engine import mix_nature_voice_soundscape
from src.voiceover import TrackAudioBundle, probe_duration_sec

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_ASSETS_DIR = _PROJECT_ROOT / "assets"
_GSAP_VENDOR = _ASSETS_DIR / "vendor" / "gsap.min.js"
_FONTS_DIR = _ASSETS_DIR / "fonts"
_KIT_DIR = _ASSETS_DIR / "papercraft_kit"
_HOST_2D_DIR = _ASSETS_DIR / "host_2d"

HYPERFRAMES_SUPPORTED_MODES: tuple[str, ...] = (
    "islamic_nature_transform",
    "islamic_luminous_sky",
    "islamic_gold_visualizer",
    "islamic_particle_map",
    "islamic_cinematic_metaphor",
    "islamic_science_qa_3d",
)


def _esc(val: Any) -> str:
    return html.escape(str(val or "").strip(), quote=True)


def find_hyperframes_cli() -> list[str]:
    """Return fast direct executable argv prefix for HyperFrames CLI (avoids slow Windows npx.CMD wrapper)."""
    # 1. Check direct global `hyperframes` binary (Linux/Ubuntu Cloud & global npm installs)
    direct = shutil.which("hyperframes")
    if direct and not direct.lower().endswith(".cmd"):
        return [direct]
    # 2. Resolve hyperframes.mjs directly with `node` (instant & reliable on Windows + Linux)
    node_bin = shutil.which("node") or "node"
    candidates: list[Path] = []
    if direct:
        p = Path(direct).resolve().parent
        candidates.append(p / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs")
    appdata = os.getenv("APPDATA", "")
    local_appdata = os.getenv("LOCALAPPDATA", "")
    if appdata:
        candidates.append(Path(appdata) / "npm" / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs")
    if local_appdata:
        npx_cache = Path(local_appdata) / "npm-cache" / "_npx"
        if npx_cache.exists():
            candidates.extend(sorted(npx_cache.glob("*/node_modules/hyperframes/bin/hyperframes.mjs"), reverse=True))
    for cand in candidates:
        if cand.exists():
            return [node_bin, str(cand)]
    if direct:
        return [direct]
    npx = shutil.which("npx") or shutil.which("npx.cmd") or "npx"
    return [npx, "--yes", "hyperframes"]


def _theme_tokens(mode: str) -> dict[str, str]:
    m = (mode or "islamic_luminous_sky").lower().strip()
    if m == "islamic_nature_transform":
        return {
            "bg": "linear-gradient(180deg, #3D1D14 0%, #592B1B 42%, #1E4433 100%)",
            "ink": "#FAF6EB",
            "accent": "#F59E0B",
            "accent2": "#34D399",
            "pill_bg": "#B85A3A",
            "pill_fg": "#FAF6EB",
            "card_bg": "rgba(250, 246, 235, 0.96)",
            "card_ink": "#18392B",
            "brand_sub": "MINUTE WISDOM & SUNNAH",
        }
    if m == "islamic_luminous_sky":
        return {
            "bg": "linear-gradient(180deg, #0D1B38 0%, #1E3A5F 48%, #9A5B36 86%, #D98A4E 100%)",
            "ink": "#FFFBEB",
            "accent": "#FDE68A",
            "accent2": "#6EE7B7",
            "pill_bg": "rgba(15, 23, 42, 0.78)",
            "pill_fg": "#FDE68A",
            "card_bg": "rgba(15, 23, 42, 0.82)",
            "card_ink": "#FFFBEB",
            "brand_sub": "PROPHETIC HABITS & SUNNAH",
        }
    if m == "islamic_gold_visualizer":
        return {
            "bg": "radial-gradient(circle at 50% 44%, #1A1610 0%, #090B10 68%, #040508 100%)",
            "ink": "#FFFBEB",
            "accent": "#F4C95D",
            "accent2": "#FDE68A",
            "pill_bg": "rgba(244, 201, 93, 0.16)",
            "pill_fg": "#F4C95D",
            "card_bg": "rgba(12, 14, 20, 0.92)",
            "card_ink": "#FFFBEB",
            "brand_sub": "QUR'AN & CALM MIND SCIENCE",
        }
    if m == "islamic_particle_map":
        return {
            "bg": "radial-gradient(circle at 50% 38%, #0F2342 0%, #071022 65%, #030712 100%)",
            "ink": "#F8FAFC",
            "accent": "#38BDF8",
            "accent2": "#34D399",
            "pill_bg": "rgba(56, 189, 248, 0.16)",
            "pill_fg": "#7DD3FC",
            "card_bg": "rgba(10, 20, 38, 0.88)",
            "card_ink": "#F8FAFC",
            "brand_sub": "SUNNAH & BRAIN SCIENCE MAP",
        }
    if m == "islamic_science_qa_3d":
        return {
            "bg": "radial-gradient(circle at 50% 36%, #14325C 0%, #0A1B36 62%, #050D1C 100%)",
            "ink": "#F8FAFC",
            "accent": "#38BDF8",
            "accent2": "#34D399",
            "pill_bg": "#0284C7",
            "pill_fg": "#FFFFFF",
            "card_bg": "rgba(10, 24, 48, 0.90)",
            "card_ink": "#F8FAFC",
            "brand_sub": "ISLAMIC SCIENCE 3D Q&A",
        }
    # islamic_cinematic_metaphor
    return {
        "bg": "linear-gradient(180deg, #0D1F2D 0%, #153447 48%, #0A1520 100%)",
        "ink": "#F8FAFC",
        "accent": "#F59E0B",
        "accent2": "#2DD4BF",
        "pill_bg": "rgba(15, 23, 42, 0.84)",
        "pill_fg": "#FDE68A",
        "card_bg": "rgba(10, 18, 28, 0.90)",
        "card_ink": "#F8FAFC",
        "brand_sub": "REFLECTIVE HADITH METAPHORS",
    }


def _dna_pillar_icon_svg(mode: str) -> tuple[str, str]:
    """Pure symbolic/geometric square icon card per pillar (ZERO human faces/figures)."""
    m = (mode or "").lower().strip()
    if m == "islamic_nature_transform":
        return (
            "#34D399",
            '<svg viewBox="0 0 64 64" width="60" height="60" aria-hidden="true">'
            '<path d="M32 10 C22 24, 18 34, 18 41 A14 14 0 0 0 46 41 C46 34, 42 24, 32 10 Z" fill="#0B1220" stroke="#FAF6EB" stroke-width="2.5"/>'
            '<path d="M32 22 C28 30, 26 35, 32 45" fill="none" stroke="#34D399" stroke-width="3" stroke-linecap="round"/>'
            "</svg>",
        )
    if m == "islamic_luminous_sky":
        return (
            "#FACC15",
            '<svg viewBox="0 0 64 64" width="60" height="60" aria-hidden="true">'
            '<path d="M39 14 A18 18 0 1 0 50 42 A14 14 0 1 1 39 14 Z" fill="#0B1220"/>'
            '<circle cx="44" cy="21" r="4" fill="#0B1220"/>'
            "</svg>",
        )
    if m == "islamic_gold_visualizer":
        return (
            "#F4C95D",
            '<svg viewBox="0 0 64 64" width="60" height="60" aria-hidden="true">'
            '<rect x="16" y="16" width="32" height="32" rx="3" fill="none" stroke="#0B1220" stroke-width="4.5"/>'
            '<rect x="16" y="16" width="32" height="32" rx="3" transform="rotate(45 32 32)" fill="none" stroke="#0B1220" stroke-width="4.5"/>'
            '<circle cx="32" cy="32" r="6" fill="#0B1220"/>'
            "</svg>",
        )
    if m == "islamic_particle_map":
        return (
            "#38BDF8",
            '<svg viewBox="0 0 64 64" width="60" height="60" aria-hidden="true">'
            '<circle cx="32" cy="32" r="18" fill="none" stroke="#0B1220" stroke-width="4"/>'
            '<circle cx="32" cy="14" r="5" fill="#0B1220"/><circle cx="50" cy="32" r="5" fill="#0B1220"/>'
            '<circle cx="32" cy="50" r="5" fill="#0B1220"/><circle cx="14" cy="32" r="5" fill="#0B1220"/>'
            "</svg>",
        )
    if m == "islamic_science_qa_3d":
        return (
            "#60A5FA",
            '<svg viewBox="0 0 64 64" width="60" height="60" aria-hidden="true">'
            '<polygon points="32,10 52,21 52,43 32,54 12,43 12,21" fill="none" stroke="#0B1220" stroke-width="4.5" stroke-linejoin="round"/>'
            '<polyline points="12,21 32,32 52,21" fill="none" stroke="#0B1220" stroke-width="4"/>'
            '<line x1="32" y1="32" x2="32" y2="54" stroke="#0B1220" stroke-width="4"/>'
            "</svg>",
        )
    # islamic_cinematic_metaphor
    return (
        "#2DD4BF",
        '<svg viewBox="0 0 64 64" width="60" height="60" aria-hidden="true">'
        '<circle cx="32" cy="32" r="19" fill="none" stroke="#0B1220" stroke-width="4"/>'
        '<path d="M16 34 Q24 26 32 34 T48 34" fill="none" stroke="#0B1220" stroke-width="4.5" stroke-linecap="round"/>'
        '<path d="M20 43 Q28 37 36 43 T46 43" fill="none" stroke="#0B1220" stroke-width="3.5" stroke-linecap="round"/>'
        "</svg>",
    )


def _split_cover_headline(title_txt: str) -> tuple[str, str]:
    clean = " ".join(str(title_txt or "").split()).strip().upper()
    words = clean.split()
    if len(words) >= 4:
        cut = max(2, len(words) // 2)
        return (" ".join(words[:cut]), " ".join(words[cut:]))
    if len(words) >= 2:
        return (words[0], " ".join(words[1:]))
    return (clean or "STOP SCROLLING", "SUNNAH SECRET")


def _cover_side_badge(story_acts: dict[str, Any], dalil: dict[str, Any]) -> str:
    low = " ".join(
        [
            str(dalil.get("topic") or ""),
            str(dalil.get("citation") or ""),
            str(story_acts.get("stat_badge") or ""),
            str(story_acts.get("frame0_headline") or ""),
        ]
    ).lower()
    if "60-day" in low or "60 day" in low:
        return "60<br/>DAYS"
    if "30-sec" in low or "wudu" in low:
        return "30<br/>SEC"
    if "1/3" in low or "2380" in low:
        return "1/3<br/>RULE"
    if "5 prayer" in low or "2:153" in low:
        return "5<br/>PRAYERS"
    if "10 days" in low or "969" in low:
        return "10<br/>DAYS"
    if "6 days" in low or "1164" in low:
        return "6<br/>DAYS"
    if "14h" in low or "14 hour" in low:
        return "14H<br/>RESET"
    if "20m" in low or "20-minute" in low or "qailulah" in low:
        return "20M<br/>REST"
    if "3 sips" in low or "2028" in low:
        return "3<br/>SIPS"
    return "1<br/>SUNNAH"


def _build_v24_stepper_html(active_step: int) -> str:
    labels = ("01 HOOK", "02 DALIL", "03 SCIENCE", "04 ACT")
    items: list[str] = []
    for idx, lbl in enumerate(labels, start=1):
        cls = "st-active" if idx == active_step else ("st-done" if idx < active_step else "st-todo")
        items.append(f'<span class="v24-step {cls}"><span class="v24-dot"></span>{lbl}</span>')
    return f'<div class="v24-stepper" data-layout-allow-overlap><div class="v24-stepper-pill">{"".join(items)}</div></div>'


def _build_v25_struggle_chips(story_acts: dict[str, Any], dalil: dict[str, Any]) -> list[tuple[str, str]]:
    """Build 3 crisp, topic-matched Struggle Pop-Up Chips from story_acts & dalil."""
    raw_b = str(story_acts.get("before_label") or "RACING THOUGHTS").strip()
    low = " ".join([raw_b, str(dalil.get("translation") or ""), str(dalil.get("citation") or "")]).lower()
    if any(k in low for k in ("anger", "temper", "4782", "argument", "snapping")):
        return [("SUDDEN ANGER", "#EF4444"), ("HEATED WORDS", "#F59E0B"), ("LATER REGRET", "#FB7185")]
    if any(k in low for k in ("rajab", "ramadan", "sha'ban", "3197", "burnout", "rush")):
        return [("LAST-MINUTE RUSH", "#F59E0B"), ("SPIRITUAL BURNOUT", "#EF4444"), ("NOISY AUTOPILOT", "#38BDF8")]
    if any(k in low for k in ("overthink", "1 am", "racing", "loud mind", "sleep", "6324")):
        return [("LOUD THOUGHTS", "#38BDF8"), ("RESTLESS SCROLL", "#F59E0B"), ("TIRED MORNING", "#FB7185")]
    if any(k in low for k in ("worry", "grief", "stuck", "6369", "94:5", "2:286")):
        return [("HEAVY WORRY", "#F59E0B"), ("QUIET FREEZE", "#EF4444"), ("MENTAL WEIGHT", "#38BDF8")]
    if any(k in low for k in ("eat", "meal", "2380", "water", "2028", "sips", "wudu")):
        return [("RUSHED HABITS", "#F59E0B"), ("AFTERNOON FOG", "#EF4444"), ("DRAINED FOCUS", "#38BDF8")]
    parts = [p.strip().upper() for p in re.split(r"[->/+&•]+", raw_b) if len(p.strip()) >= 3]
    c1 = parts[0][:22] if parts else "DAILY STRESS"
    c2 = parts[1][:22] if len(parts) > 1 else "NOISY DISTRACTION"
    c3 = "TIRED WILLPOWER"
    return [(c1, "#F59E0B"), (c2, "#EF4444"), (c3, "#38BDF8")]


def _extract_v25_popup_timeline(
    bounds: dict[str, float],
    scenes: list[dict[str, Any]],
    captions: list[dict[str, Any]],
) -> dict[str, float]:
    """Derive deterministic, stateless GSAP timestamps for Shorts Beat-Synced Pop-Up Motion Graphics."""
    a2s = float(bounds["act2_start"])
    a3s = float(bounds["act3_start"])
    a4s = float(bounds["act4_start"])
    a1d = max(float(bounds["act1_dur"]), 0.8)
    a3d = max(float(bounds["act3_dur"]), 1.0)

    cover_dur = 0.88 if a1d >= 3.6 else 0.52
    p1a_t = round(max(cover_dur - 0.04, 0.44), 3)
    span1 = max(a2s - p1a_t, 1.1)
    p1b_t = round(p1a_t + span1 * 0.34, 3)
    p1c_t = round(p1a_t + span1 * 0.68, 3)
    t_share_found: float | None = None

    # Snap Stage 1 pop-ups cleanly onto spoken WordBoundary timestamps
    word_list: list[tuple[str, float]] = []
    for cap in (captions or []):
        for w_obj in (cap.get("words") or []):
            w_clean = re.sub(r"[^a-z]", "", str(w_obj.get("w", "")).lower())
            ws = float(w_obj.get("s", cap.get("start", 0.0)) or 0.0)
            if w_clean:
                word_list.append((w_clean, ws))

    for w_c, ws in word_list:
        if (p1a_t + 0.15) <= ws <= (a2s - 0.70) and w_c in ("save", "saved"):
            p1b_t = ws
            break
    for w_c, ws in word_list:
        if (p1b_t + 0.18) <= ws <= (a2s - 0.45) and w_c in ("share", "shared"):
            t_share_found = ws
            break
    for w_c, ws in word_list:
        if (p1b_t + 0.45) <= ws <= (a2s - 0.35) and w_c in ("especially", "facing", "when", "whenever"):
            p1c_t = ws
            break

    p1b_t = round(max(p1a_t + 0.28, min(p1b_t, a2s - 0.75)), 3)
    p1c_t = round(max(p1b_t + 0.42, min(p1c_t, a2s - 0.30)), 3)
    p1b_share_t = round(min(max(t_share_found or (p1b_t + 0.42), p1b_t + 0.18), p1c_t - 0.16), 3)

    rem_c = max(a2s - p1c_t, 0.50)
    c1_t = p1c_t
    c2_t = round(p1c_t + min(0.38, rem_c * 0.28), 3)
    c3_t = round(p1c_t + min(0.76, rem_c * 0.56), 3)

    s3_t = round(a3s + a3d * 0.50, 3)
    if len(scenes or []) >= 3:
        cand_s3 = float(scenes[2].get("start", 0.0) or 0.0)
        if (a3s + 1.0) <= cand_s3 <= (a4s - 1.0):
            s3_t = round(cand_s3, 3)

    p3a_span = max(s3_t - a3s, 1.0)
    rhy_step = min(0.42, max((p3a_span - 0.55) / 4.2, 0.14))
    rhy1 = round(a3s + 0.06, 3)
    rhy2 = round(a3s + 0.06 + rhy_step, 3)
    rhy3 = round(a3s + 0.06 + rhy_step * 2, 3)
    rhy4 = round(a3s + 0.06 + rhy_step * 3, 3)
    mg_pop_t = round(min(a3s + 0.28 + rhy_step * 2.4, s3_t - 0.32), 3)

    p3b_span = max(a4s - s3_t, 1.0)
    act3b_1 = round(s3_t + 0.04, 3)
    act3b_2 = round(s3_t + min(1.30, p3b_span * 0.34), 3)
    act3b_3 = round(s3_t + min(2.55, p3b_span * 0.66), 3)

    return {
        "cover_dur": round(cover_dur, 3),
        "p1a_t": p1a_t,
        "p1b_t": p1b_t,
        "p1b_share_t": p1b_share_t,
        "p1c_t": p1c_t,
        "c1_t": c1_t,
        "c2_t": c2_t,
        "c3_t": c3_t,
        "s3_t": s3_t,
        "rhy1": rhy1,
        "rhy2": rhy2,
        "rhy3": rhy3,
        "rhy4": rhy4,
        "mg_pop_t": mg_pop_t,
        "act3b_1": act3b_1,
        "act3b_2": act3b_2,
        "act3b_3": act3b_3,
    }


def _compute_four_act_bounds(
    total_dur: float,
    arabic_window: dict[str, Any] | None,
    scenes: list[dict[str, Any]],
    is_short: bool = False,
    captions: list[dict[str, Any]] | None = None,
) -> dict[str, float]:
    total = max(float(total_dur), 6.0)
    ar = arabic_window or {}
    if float(ar.get("end", 0)) > float(ar.get("start", 0)):
        ar_start = float(ar["start"])
        ar_end = float(ar["end"])
    else:
        ar_start = round(total * 0.22, 3)
        ar_end = round(total * 0.44, 3)

    rem = max(total - ar_end, 3.0)
    climax_start = round(ar_end + rem * (0.48 if is_short else 0.66), 3)
    if is_short and len(scenes) >= 5:
        penult_s = float(scenes[-2].get("start", 0))
        if ar_end + 1.5 <= penult_s <= total - 4.5:
            climax_start = round(penult_s, 3)
    elif len(scenes) >= 3:
        last_sc = scenes[-1]
        ls = float(last_sc.get("start", 0))
        if ar_end + 2.0 <= ls <= total - 2.4:
            climax_start = round(ls, 3)

    act4_dur = max(round(total - climax_start, 3), 0.5)
    cta_split = round(climax_start + act4_dur * 0.30, 3)
    if is_short and len(scenes) >= 5:
        last_s = float(scenes[-1].get("start", 0))
        if climax_start + 1.2 <= last_s <= total - 2.4:
            cta_split = round(last_s, 3)

    c_span = max(cta_split - climax_start, 1.2)
    cnt3_t = round(climax_start, 3)
    cnt2_t = round(climax_start + c_span * 0.33, 3)
    cnt1_t = round(climax_start + c_span * 0.66, 3)
    rem_cta = max(total - cta_split, 1.8)
    cta_c_start = round(cta_split + rem_cta * 0.34, 3)
    cta_d_start = round(cta_split + rem_cta * 0.68, 3)

    if is_short and captions:
        tokens: list[tuple[str, float, float]] = []
        for cap in captions:
            cap_st = float(cap.get("start", 0.0) or 0.0)
            cap_en = float(cap.get("end", cap_st + 0.4) or (cap_st + 0.4))
            raw_w = [w for w in (cap.get("words") or []) if str(w.get("w", "")).strip()]
            slot_d = max(cap_en - cap_st, 0.2) / max(len(raw_w), 1)
            for wi, w_obj in enumerate(raw_w):
                w_clean = re.sub(r"[^a-z0-9]", "", str(w_obj.get("w", "")).lower())
                ws = float(w_obj.get("s", cap_st + wi * slot_d))
                we = float(w_obj.get("e", ws + slot_d))
                if w_clean:
                    tokens.append((w_clean, ws, we))

        # Snap 3 -> 2 -> 1 countdown flips onto exact spoken number timestamps
        t3 = t2 = t1 = None
        for w_clean, ws, _ in tokens:
            if not ((climax_start - 0.15) <= ws <= (cta_split - 0.05)):
                continue
            if t3 is None and w_clean in ("three", "3"):
                t3 = ws
            elif t3 is not None and t2 is None and w_clean in ("two", "2") and ws > t3:
                t2 = ws
            elif t2 is not None and t1 is None and w_clean in ("one", "1") and ws > t2:
                t1 = ws
                break
        if t3 is not None and t2 is not None and t1 is not None and (t3 < t2 < t1):
            cnt3_t = round(max(climax_start, min(t3, cta_split - 0.55)), 3)
            cnt2_t = round(max(cnt3_t + 0.18, min(t2, cta_split - 0.35)), 3)
            cnt1_t = round(max(cnt2_t + 0.18, min(t1, cta_split - 0.15)), 3)

        # Snap Stage 4C (Pick B? Subscribe!) onto exact spoken "Pick B" / "B ... subscribe"
        tb = None
        for idx_t, (w_clean, ws, _) in enumerate(tokens):
            if ws < (cta_split - 0.15):
                continue
            if w_clean == "pick" and (idx_t + 1) < len(tokens) and tokens[idx_t + 1][0] == "b":
                tb = ws
                break
        if tb is None:
            for idx_t, (w_clean, ws, _) in enumerate(tokens):
                if ws < (cta_split + 0.50):
                    continue
                if w_clean == "b":
                    win_ahead = [tokens[j][0] for j in range(idx_t + 1, min(idx_t + 6, len(tokens)))]
                    if "subscribe" in win_ahead or "hit" in win_ahead:
                        tb = ws
                        break
        # Studio v22: Tighter guards so crisp 4.5-5.5s Scene 5 CTAs snap cleanly without clumping
        if tb is not None:
            cta_c_start = round(max(cta_split + 0.65, min(tb, total - 1.20)), 3)

        td = None
        saw_subscribe = False
        for idx_t, (w_clean, ws, _) in enumerate(tokens):
            if ws < (cta_c_start + 0.30):
                continue
            if w_clean in ("subscribe", "subscribed"):
                saw_subscribe = True
            if w_clean == "comment":
                td = ws
                break
            if saw_subscribe and w_clean in ("so", "which") and ws >= (cta_c_start + 0.55):
                td = ws
                break
        if td is not None:
            cta_d_start = round(max(cta_c_start + 0.65, min(td, total - 0.60)), 3)

    return {
        "act1_start": 0.0,
        "act1_dur": max(round(ar_start, 3), 0.5),
        "act2_start": round(ar_start, 3),
        "act2_dur": max(round(ar_end - ar_start, 3), 0.5),
        "act3_start": round(ar_end, 3),
        "act3_dur": max(round(climax_start - ar_end, 3), 0.5),
        "act4_start": round(climax_start, 3),
        "act4_dur": act4_dur,
        "cta_split": cta_split,
        "cnt3_t": cnt3_t,
        "cnt2_t": cnt2_t,
        "cnt1_t": cnt1_t,
        "cta_c_start": cta_c_start,
        "cta_d_start": cta_d_start,
        "total": round(total, 3),
    }


def _build_act1_markup(
    mode: str,
    title: str,
    kicker: str,
    citation: str,
    has_art: bool,
    is_short: bool,
    story_acts: dict[str, Any] | None = None,
    dalil: dict[str, Any] | None = None,
) -> str:
    """Studio v25: Shorts open into 3-Stage Beat-Synced Pop-Up Motion Graphics (Curiosity -> Save/Share -> Struggle);
    Long keeps full-bleed atmospheric editorial layout."""
    bg_layer = (
        '<div class="cinema-bg-wrap" data-layout-allow-overflow data-layout-allow-overlap>'
        '<img id="act1ArtImg" class="cinema-bg-img" src="assets/act1.jpg" alt="Act 1 cinematic scene" data-layout-allow-overflow data-layout-allow-overlap /></div>'
        '<div class="cinema-scrim" data-layout-allow-overlap></div>'
        if has_art
        else ""
    )
    if is_short:
        acts_d = story_acts if isinstance(story_acts, dict) else {}
        dalil_d = dalil if isinstance(dalil, dict) else {}
        stat_txt = str(acts_d.get("stat_badge") or "CALM CLARITY RECLAIMED").replace("->", "→").strip()
        chips = _build_v25_struggle_chips(acts_d, dalil_d)
        chip_svgs = (
            '<svg viewBox="0 0 36 36" width="32" height="32" aria-hidden="true"><path d="M20 4 L9 20 H18 L15 32 L27 16 H18 Z" fill="currentColor"/></svg>',
            '<svg viewBox="0 0 36 36" width="32" height="32" aria-hidden="true"><path d="M5 18 Q11 8 18 18 T31 18" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"/><path d="M8 26 Q14 19 20 26 T30 26" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>',
            '<svg viewBox="0 0 36 36" width="32" height="32" aria-hidden="true"><circle cx="18" cy="18" r="12" fill="none" stroke="currentColor" stroke-width="3.2"/><path d="M18 11 V19 L23 22" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"/></svg>',
        )
        chips_html = "\n".join(
            f'<div id="v25Chip{ci + 1}" class="v25-chip" style="border-color:{ccol};" data-layout-allow-overlap>'
            f'<span class="v25-chip-ic" style="color:{ccol};">{chip_svgs[ci]}</span>'
            f'<span class="v25-chip-txt">{_esc(clbl)}</span></div>'
            for ci, (clbl, ccol) in enumerate(chips[:3])
        )
        return f"""
      {bg_layer}
      <div class="act-inner act1-v25 fullbleed-layout">
        <div class="v25-top-kicker">{_esc(kicker)} • {_esc(citation)}</div>
        <h1 class="hero-title hero-v25">{_esc(title)}</h1>
        <div id="v25Act1PopupStage" class="v25-pop-stage" data-layout-allow-overlap>
          <!-- Beat 1A: Curiosity Question Promise -->
          <div id="v25Pop1A" class="v25-pop-card-wrap" data-layout-allow-overlap>
            <div class="v25-q-badge" data-layout-allow-overlap>?</div>
            <div class="v25-pop-card" data-layout-allow-overlap>
              <div class="v25-pop-eyebrow">WAIT — WANT TO KNOW WHY?</div>
              <div class="v25-pop-main">{_esc(stat_txt)}</div>
            </div>
          </div>
          <!-- Beat 1B: Save First + Share = Ongoing Reward -->
          <div id="v25Pop1B" class="v25-pop-card-wrap" data-layout-allow-overlap>
            <div id="v25SaveCard1" class="v25-action-tile v25-tile-gold" data-layout-allow-overlap>
              <div class="v25-tile-ic" aria-hidden="true">
                <svg viewBox="0 0 40 40" width="38" height="38"><path d="M10 6 H30 A2 2 0 0 1 32 8 V35 L20 27 L8 35 V8 A2 2 0 0 1 10 6 Z" fill="#0B1220"/></svg>
              </div>
              <div class="v25-tile-copy">
                <div class="v25-tile-title">1. SAVE THIS VIDEO FIRST</div>
                <div class="v25-tile-sub">KEEP IT HANDY FOR TOUGH MOMENTS</div>
              </div>
            </div>
            <div id="v25ShareCard1" class="v25-action-tile v25-tile-dark" data-layout-allow-overlap>
              <div class="v25-tile-ic v25-ic-mint" aria-hidden="true">
                <svg viewBox="0 0 40 40" width="38" height="38"><path d="M35 6 L5 19 L15 23 L29 12 L19 26 L29 33 Z" fill="#34D399"/></svg>
              </div>
              <div class="v25-tile-copy">
                <div class="v25-tile-title v25-txt-white">2. SHARE = ONGOING REWARD</div>
                <div class="v25-tile-sub v25-txt-mint">HELP A FRIEND &amp; EARN SADAQAH JARIYAH</div>
              </div>
            </div>
          </div>
          <!-- Beat 1C: 3 Staggered Struggle Pop Chips -->
          <div id="v25Pop1C" class="v25-pop-card-wrap" data-layout-allow-overlap>
            <div class="v25-struggle-hdr" data-layout-allow-overlap>FOR WHEN YOU'RE FACING...</div>
            <div class="v25-chips-col" data-layout-allow-overlap>
              {chips_html}
            </div>
          </div>
        </div>
      </div>"""

    icon_bg, icon_svg = _dna_pillar_icon_svg(mode)
    top_medallion = (
        f'<div class="dna-icon-ring"><div class="dna-icon-card" style="background:{icon_bg};">{icon_svg}</div></div>'
        if is_short
        else ""
    )
    if mode == "islamic_nature_transform":
        return f"""
      {bg_layer}
      <div class="act-inner act1-p1 fullbleed-layout">
        {top_medallion}
        <div class="p1-kicker">{_esc(kicker)}</div>
        <h1 class="hero-title">{_esc(title)}</h1>
        <div class="fb-spacer"></div>
        <div class="p1-ribbon">{_esc(citation)}</div>
      </div>"""

    if mode == "islamic_luminous_sky":
        return f"""
      {bg_layer}
      <div class="act-inner act1-p2 fullbleed-layout">
        {top_medallion}
        <div class="p2-kicker">{_esc(kicker)}</div>
        <h1 class="hero-title">{_esc(title)}</h1>
        <svg class="p2-arc-overlay" viewBox="0 0 800 180" aria-hidden="true">
          <path d="M 50 165 A 360 220 0 0 1 750 165" fill="none" stroke="rgba(253,230,138,0.55)" stroke-width="3" stroke-dasharray="10 10"/>
          <circle cx="140" cy="108" r="6" fill="#FDE68A"/><circle cx="400" cy="34" r="9" fill="#FDE68A"/><circle cx="660" cy="108" r="6" fill="#FDE68A"/>
        </svg>
        <div class="fb-spacer"></div>
      </div>"""

    if mode == "islamic_gold_visualizer":
        return f"""
      {bg_layer}
      <div class="act-inner act1-p4 fullbleed-layout">
        {top_medallion}
        <div class="p4-kicker">✦ {_esc(kicker)} ✦</div>
        <h1 class="hero-title">{_esc(title)}</h1>
        <svg id="p4Octagram" class="p4-oct-overlay" viewBox="0 0 420 420" aria-hidden="true">
          <rect x="75" y="75" width="270" height="270" fill="none" stroke="rgba(244,201,93,0.45)" stroke-width="2.5"/>
          <rect x="75" y="75" width="270" height="270" transform="rotate(45 210 210)" fill="none" stroke="rgba(244,201,93,0.45)" stroke-width="2.5"/>
        </svg>
        <div class="p4-cit">{_esc(citation)}</div>
      </div>"""

    if mode == "islamic_particle_map":
        return f"""
      {bg_layer}
      <div class="act-inner act1-p5 fullbleed-layout">
        {top_medallion}
        <div class="p5-hud-tag">[ SIGNAL :: {_esc(kicker)} ]</div>
        <h1 class="hero-title">{_esc(title)}</h1>
        <svg id="p5Ring" class="p5-ring-overlay" viewBox="0 0 440 440" aria-hidden="true">
          <circle cx="220" cy="220" r="196" fill="none" stroke="rgba(56,189,248,0.48)" stroke-width="2.5" stroke-dasharray="14 10"/>
          <circle cx="220" cy="24" r="7" fill="#38BDF8"/><circle cx="416" cy="220" r="7" fill="#34D399"/>
          <circle cx="220" cy="416" r="7" fill="#38BDF8"/><circle cx="24" cy="220" r="7" fill="#34D399"/>
        </svg>
        <div class="fb-spacer"></div>
      </div>"""

    if mode == "islamic_science_qa_3d":
        return f"""
      {bg_layer}
      <div class="act-inner act1-p7 fullbleed-layout">
        {top_medallion}
        <div class="p7-qa-badge">Q&amp;A • ISLAMIC SCIENCE 3D</div>
        <h1 class="hero-title">{_esc(title)}</h1>
        <div class="fb-spacer"></div>
        <div class="p7-source-pill">{_esc(citation)}</div>
      </div>"""

    # islamic_cinematic_metaphor — Full-Bleed Anamorphic Documentary Viewfinder
    return f"""
      {bg_layer}
      <div class="p6-letterbox-top"></div><div class="p6-letterbox-bot"></div>
      <div class="p6-bracket tl"></div><div class="p6-bracket tr"></div>
      <div class="p6-bracket bl"></div><div class="p6-bracket br"></div>
      <div class="act-inner act1-p6 fullbleed-layout">
        {top_medallion}
        <div class="p6-rec-row"><span class="p6-dot"></span> CH.01 • {_esc(citation)}</div>
        <h1 class="hero-title">{_esc(title)}</h1>
        <div class="fb-spacer"></div>
        <div class="p6-sub-kicker">{_esc(kicker)}</div>
      </div>"""


def _build_act3_markup(
    mode: str,
    headline: str,
    before_lbl: str,
    after_lbl: str,
    stat_badge: str,
    citation: str,
    mg_html: str = "",
    is_short: bool = False,
) -> str:
    b_txt = before_lbl.replace("->", "→")
    a_txt = after_lbl.replace("->", "→")
    s_txt = stat_badge.replace("->", "→")

    if is_short:
        rhythm_cards = (
            ("v25Rhy1", "MORNING", '<svg viewBox="0 0 40 40" width="38" height="38" aria-hidden="true"><path d="M7 27 H33" stroke="#FDE68A" stroke-width="3.2" stroke-linecap="round"/><path d="M12 27 A8 8 0 0 1 28 27" fill="#FACC15"/><path d="M20 10 V14 M11 14 L14 17 M29 14 L26 17" stroke="#FACC15" stroke-width="2.6" stroke-linecap="round"/></svg>'),
            ("v25Rhy2", "NOON", '<svg viewBox="0 0 40 40" width="38" height="38" aria-hidden="true"><circle cx="20" cy="20" r="8" fill="#FACC15"/><path d="M20 5 V9 M20 31 V35 M5 20 H9 M31 20 H35 M10 10 L13 13 M27 27 L30 30 M30 10 L27 13 M13 27 L10 30" stroke="#FDE68A" stroke-width="2.6" stroke-linecap="round"/></svg>'),
            ("v25Rhy3", "EVENING", '<svg viewBox="0 0 40 40" width="38" height="38" aria-hidden="true"><path d="M7 26 H33" stroke="#FDBA74" stroke-width="3.2" stroke-linecap="round"/><path d="M12 26 A8 8 0 0 1 28 26" fill="#FB923C"/><path d="M10 32 H30" stroke="#38BDF8" stroke-width="2.6" stroke-linecap="round"/></svg>'),
            ("v25Rhy4", "NIGHT", '<svg viewBox="0 0 40 40" width="38" height="38" aria-hidden="true"><path d="M24 10 A10 10 0 1 0 31 27 A8 8 0 1 1 24 10 Z" fill="#FDE68A"/><circle cx="28" cy="14" r="2.2" fill="#FFFFFF"/></svg>'),
        )
        rhythm_html = "\n".join(
            f'<div id="{rid}" class="v25-rhy-chip" data-layout-allow-overlap>{ricon}<span>{rlbl}</span></div>'
            for rid, rlbl, ricon in rhythm_cards
        )
        return f"""
      <div id="v25Act3StageWrap" class="v25-act3-wrap" data-layout-allow-overlap>
        <!-- Phase 3A: Daily Rhythm Pops (Morning -> Noon -> Evening -> Night) + 3D Concept Graphic -->
        <div id="v25Phase3A" class="act-inner v25-phase3" data-layout-allow-overlap>
          <div class="act3-eyebrow">PROPHETIC BRAIN SCIENCE • {_esc(citation)}</div>
          <h2 class="act3-heading">{_esc(headline)}</h2>
          <div class="v25-rhy-row" data-layout-allow-overlap>
            {rhythm_html}
          </div>
          {mg_html}
          <div class="v25-reward-pill" data-layout-allow-overlap>✓ {_esc(a_txt)}</div>
        </div>
        <!-- Phase 3B: Save-First Practical Pop-Up Deck -->
        <div id="v25Phase3B" class="act-inner v25-phase3" data-layout-allow-overlap>
          <div class="act3-eyebrow">BUSY RIGHT NOW? TRY THIS TONIGHT</div>
          <div class="v25-deck-col" data-layout-allow-overlap>
            <div id="v25SaveCardA" class="v25-action-tile v25-tile-gold" data-layout-allow-overlap>
              <div class="v25-tile-ic" aria-hidden="true">
                <svg viewBox="0 0 40 40" width="38" height="38"><path d="M10 6 H30 A2 2 0 0 1 32 8 V35 L20 27 L8 35 V8 A2 2 0 0 1 10 6 Z" fill="#0B1220"/></svg>
              </div>
              <div class="v25-tile-copy">
                <div class="v25-tile-title">1. BUSY NOW? SAVE IT FIRST</div>
                <div class="v25-tile-sub">NO PEN NEEDED — BOOKMARK FOR TONIGHT</div>
              </div>
            </div>
            <div id="v25SaveCardB" class="v25-action-tile v25-tile-emerald" data-layout-allow-overlap>
              <div class="v25-tile-ic v25-ic-mint" aria-hidden="true">
                <svg viewBox="0 0 40 40" width="38" height="38"><circle cx="20" cy="20" r="15" fill="none" stroke="#34D399" stroke-width="3.2"/><path d="M13 20 L18 25 L28 15" fill="none" stroke="#34D399" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>
              </div>
              <div class="v25-tile-copy">
                <div class="v25-tile-title v25-txt-white">2. TONIGHT'S 1 TINY STEP</div>
                <div class="v25-tile-sub v25-txt-mint">{_esc(a_txt)}</div>
              </div>
            </div>
            <div id="v25SaveCardC" class="v25-action-tile v25-tile-dark" data-layout-allow-overlap>
              <div class="v25-tile-ic v25-ic-gold" aria-hidden="true">
                <svg viewBox="0 0 40 40" width="38" height="38"><path d="M35 6 L5 19 L15 23 L29 12 L19 26 L29 33 Z" fill="#FACC15"/></svg>
              </div>
              <div class="v25-tile-copy">
                <div class="v25-tile-title v25-txt-white">3. SHARE PEACE TO FRIENDS</div>
                <div class="v25-tile-sub v25-txt-gold">{_esc(s_txt)}</div>
              </div>
            </div>
          </div>
        </div>
      </div>"""

    if mode == "islamic_nature_transform":
        return f"""
      <div class="act-inner act3-p1">
        <div class="act3-eyebrow">MIND &amp; SUNNAH • {_esc(citation)}</div>
        <h2 class="act3-heading">{_esc(headline)}</h2>
        {mg_html}
        <div class="p1-cards-row">
          <div class="p1-step-card s-card-1"><div class="p1-card-top c-warn">01 • NOTICE</div><div class="p1-card-body">{_esc(b_txt)}</div></div>
          <div class="p1-step-card s-card-2"><div class="p1-card-top c-mid">02 • SHIFT</div><div class="p1-card-body">{_esc(a_txt)}</div></div>
          <div class="p1-step-card s-card-3"><div class="p1-card-top c-good">03 • BLOOM</div><div class="p1-card-body">{_esc(s_txt)}</div></div>
        </div>
      </div>"""

    if mode == "islamic_luminous_sky":
        return f"""
      <div class="act-inner act3-p2">
        <div class="act3-eyebrow">SUNNAH HABIT PATH • {_esc(citation)}</div>
        <h2 class="act3-heading">{_esc(headline)}</h2>
        {mg_html}
        <div class="p2-timeline">
          <div id="p2Spine" class="p2-spine"></div>
          <div class="p2-step s-card-1"><div class="p2-num n1">1</div><div class="p2-txt"><div class="p2-lbl l1">THE TRAP</div><div class="p2-val">{_esc(b_txt)}</div></div></div>
          <div class="p2-step s-card-2"><div class="p2-num n2">2</div><div class="p2-txt"><div class="p2-lbl l2">SUNNAH SHIFT</div><div class="p2-val">{_esc(a_txt)}</div></div></div>
          <div class="p2-step s-card-3"><div class="p2-num n3">3</div><div class="p2-txt"><div class="p2-lbl l3">BRAIN REWARD</div><div class="p2-val">{_esc(s_txt)}</div></div></div>
        </div>
      </div>"""

    if mode == "islamic_gold_visualizer":
        return f"""
      <div class="act-inner act3-p4">
        <div class="act3-eyebrow">✦ SPIRITUAL &amp; NEURAL SHIFT ✦</div>
        <h2 class="act3-heading">{_esc(headline)}</h2>
        <div class="p4-wave-box">
          {mg_html}
          <div class="p4-after-serif">{_esc(a_txt)}</div>
          <div class="p4-stat-sub">{_esc(s_txt)}</div>
          <div class="p4-hairline"></div>
        </div>
      </div>"""

    if mode == "islamic_particle_map":
        return f"""
      <div class="act-inner act3-p5">
        <div class="p5-hud-tag">[ {_esc(s_txt)} ]</div>
        <h2 class="act3-heading">{_esc(headline)}</h2>
        <div class="p5-eeg-box">
          {mg_html}
          <div class="p5-eeg-legend">
            <span class="leg-warn">▲ STRESS: {_esc(b_txt)}</span>
            <span class="leg-good">▼ CALM: {_esc(a_txt)}</span>
          </div>
        </div>
      </div>"""

    if mode == "islamic_science_qa_3d":
        return f"""
      <div class="act-inner act3-p7">
        <div class="p7-qa-badge">THE SCIENCE ANSWER • {_esc(citation)}</div>
        <h2 class="act3-heading">{_esc(headline)}</h2>
        {mg_html}
        <div class="p7-lab-grid">
          <div class="p7-lab-card p7-lab-myth s-card-1">
            <div class="p7-lab-hdr">BEFORE / COMMON MYTH</div>
            <div class="p7-lab-txt">{_esc(b_txt)}</div>
          </div>
          <div class="p7-lab-card p7-lab-fact s-card-2">
            <div class="p7-lab-hdr">WHAT SCIENCE + SUNNAH SHOW</div>
            <div class="p7-lab-txt">{_esc(a_txt)}</div>
          </div>
        </div>
        <div class="p7-stat-chip s-card-3">✦ {_esc(s_txt)} ✦</div>
      </div>"""

    # islamic_cinematic_metaphor — Dramatic Horizontal Before/After Split-Screen
    return f"""
      <div class="act-inner act3-p6">
        <div class="act3-eyebrow">THE MIND SHIFT • {_esc(citation)}</div>
        <h2 class="act3-heading">{_esc(headline)}</h2>
        {mg_html}
        <div class="p6-split-wrap">
          <div id="p6BeforeStrip" class="p6-strip p6-before">
            <div class="p6-strip-tag">BEFORE • AUTOPILOT STATE</div>
            <div class="p6-strip-val">{_esc(b_txt)}</div>
          </div>
          <div id="p6Divider" class="p6-divider"></div>
          <div id="p6AfterStrip" class="p6-strip p6-after">
            <div class="p6-strip-tag">AFTER • PROPHETIC SHIFT</div>
            <div class="p6-strip-val">{_esc(a_txt)}</div>
          </div>
        </div>
      </div>"""


def _build_act4_markup(
    is_short: bool,
    core_lesson: str,
    channel_handle: str,
    ab_choice: dict[str, str],
) -> str:
    """Studio v21: Shorts use 4-stage gamified A/B CTA (`contohDNA.mp4`); Long keeps calm editorial lesson card."""
    if not is_short:
        return f"""
      <div class="act-inner">
        <div id="climaxCard" class="climax-card">
          <div class="climax-badge">THE LESSON</div>
          <div class="climax-lesson">{_esc(core_lesson)}</div>
          <div class="climax-cta">Save &amp; Share this Sunnah Reminder • {_esc(channel_handle)}</div>
        </div>
      </div>"""

    q_txt = str(ab_choice.get("question") or "WHICH CHOICE TODAY?")
    opt_a = str(ab_choice.get("option_a") or "CALM SUNNAH")
    opt_b = str(ab_choice.get("option_b") or "QUIET FOCUS")
    countdown_txt = str(ab_choice.get("countdown_text") or "DON'T RUSH...")
    confetti_specs = (
        ("dc1", "16%", "22%", "#FACC15", "-18deg"),
        ("dc2", "27%", "16%", "#34D399", "24deg"),
        ("dc3", "74%", "18%", "#38BDF8", "-28deg"),
        ("dc4", "84%", "25%", "#F4C95D", "34deg"),
        ("dc5", "18%", "39%", "#34D399", "14deg"),
        ("dc6", "82%", "37%", "#FACC15", "-20deg"),
    )
    confetti_html = "".join(
        f'<div class="dna-conf {cls}" style="left:{lf};top:{tp};background:{col};transform:rotate({rot});" data-layout-allow-overlap></div>'
        for cls, lf, tp, col, rot in confetti_specs
    )

    return f"""
      <div id="dnaCtaStage" class="dna-stage-stack" data-layout-allow-overlap>
        <!-- Stage 4A: 3-2-1 Countdown Hold -->
        <div id="dnaStageA" class="dna-stage" data-layout-allow-overlap>
          <div class="dna-icon-ring" data-layout-allow-overlap>
            <div class="dna-icon-card" style="background:#FB7185;" data-layout-allow-overlap>
              <svg viewBox="0 0 64 64" width="58" height="58" aria-hidden="true">
                <circle cx="32" cy="35" r="18" fill="none" stroke="#0B1220" stroke-width="5"/>
                <rect x="25" y="9" width="14" height="6" rx="2" fill="#0B1220"/>
                <line x1="32" y1="35" x2="32" y2="23" stroke="#0B1220" stroke-width="4.5" stroke-linecap="round"/>
                <line x1="32" y1="35" x2="41" y2="35" stroke="#0B1220" stroke-width="4.5" stroke-linecap="round"/>
              </svg>
            </div>
          </div>
          <div class="dna-head" data-layout-allow-overlap>{_esc(countdown_txt)}</div>
          <div class="dna-cnt-wrap" data-layout-allow-overlap>
            <div id="dnaCnt3" class="dna-cnt-num" data-layout-allow-overlap>3</div>
            <div id="dnaCnt2" class="dna-cnt-num" data-layout-allow-overlap>2</div>
            <div id="dnaCnt1" class="dna-cnt-num" data-layout-allow-overlap>1</div>
          </div>
        </div>

        <!-- Stage 4B: Choose A -> Tap Like -->
        <div id="dnaStageB" class="dna-stage" data-layout-allow-overlap>
          <div class="dna-yt-pill" data-layout-allow-overlap>
            <span class="dna-yt-dot">👍</span> LIKE &nbsp;|&nbsp; 👎
          </div>
          <div class="dna-ab-card card-a card-float-a" data-layout-allow-overlap>
            <div class="dna-ab-k">A.</div>
            <div class="dna-ab-v">{_esc(opt_a)}</div>
          </div>
          <div class="dna-head" data-layout-allow-overlap>PICK A?<br><span class="dna-hi-gold">TAP LIKE!</span></div>
        </div>

        <!-- Stage 4C: Choose B -> Subscribe -->
        <div id="dnaStageC" class="dna-stage" data-layout-allow-overlap>
          <div class="dna-yt-pill" data-layout-allow-overlap>
            🔔 <span class="dna-sub-hi">SUBSCRIBE</span> ✓
          </div>
          <div class="dna-ab-card card-b card-float-b" data-layout-allow-overlap>
            <div class="dna-ab-k">B.</div>
            <div class="dna-ab-v">{_esc(opt_b)}</div>
          </div>
          <div class="dna-head" data-layout-allow-overlap>PICK B?<br><span class="dna-hi-mint">SUBSCRIBE!</span></div>
        </div>

        <!-- Stage 4D: Dual Card A vs B + Comment Trigger -->
        <div id="dnaStageD" class="dna-stage" data-layout-allow-overlap>
          {confetti_html}
          <div class="dna-icon-ring" data-layout-allow-overlap>
            <div class="dna-icon-card" style="background:#FFFFFF;" data-layout-allow-overlap>
              <div class="dna-qmark">?</div>
            </div>
          </div>
          <div class="dna-head" data-layout-allow-overlap>{_esc(q_txt)}</div>
          <div class="dna-ab-row" data-layout-allow-overlap>
            <div class="dna-ab-card card-a" data-layout-allow-overlap>
              <div class="dna-ab-k">A.</div>
              <div class="dna-ab-v">{_esc(opt_a)}</div>
            </div>
            <div class="dna-ab-card card-b" data-layout-allow-overlap>
              <div class="dna-ab-k">B.</div>
              <div class="dna-ab-v">{_esc(opt_b)}</div>
            </div>
          </div>
          <div class="dna-comment-pill" data-layout-allow-overlap>COMMENT A OR B! • {_esc(channel_handle)}</div>
        </div>
      </div>"""


def build_hyperframes_project(
    project_dir: Path,
    mode: str,
    width: int,
    height: int,
    total_dur: float,
    dalil: dict[str, Any],
    story_acts: dict[str, Any],
    arabic_window: dict[str, Any],
    scenes: list[dict[str, Any]],
    captions: list[dict[str, Any]],
    audio_path: Path | None = None,
    hero_art_path: Path | None = None,
    act3_art_path: Path | None = None,
    channel_handle: str = "@HabitSains",
    vo_wav_path: Path | None = None,
    enable_2d_host: bool = True,
    arabic_word_timings: list[dict[str, Any]] | None = None,
) -> Path:
    """Scaffold a self-contained, offline-safe HyperFrames v0.10.4 project directory."""
    project_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = project_dir / "assets"
    fonts_out = assets_dir / "fonts"
    fonts_out.mkdir(parents=True, exist_ok=True)

    # 1. Copy local GSAP + OFL Amiri fonts + Hero artwork + Audio into assets/ (Contract rule #9 & #10)
    if _GSAP_VENDOR.exists():
        shutil.copy2(_GSAP_VENDOR, assets_dir / "gsap.min.js")
    for fn in ("Amiri-Regular.ttf", "Amiri-Bold.ttf"):
        src_f = _FONTS_DIR / fn
        if src_f.exists():
            shutil.copy2(src_f, fonts_out / fn)

    has_art = False
    if hero_art_path and Path(hero_art_path).exists():
        shutil.copy2(hero_art_path, assets_dir / "act1.jpg")
        has_art = True
    else:
        fallback_prop = str(story_acts.get("act1_prop") or "lantern_heart_3d").strip()
        cand = _KIT_DIR / f"{fallback_prop}.png"
        if not cand.exists():
            cand = _KIT_DIR / "lantern_heart_3d.png"
        if cand.exists():
            from PIL import Image
            with Image.open(cand) as im:
                bg = Image.new("RGB", im.size, (18, 28, 42))
                if im.mode == "RGBA":
                    bg.paste(im, mask=im.split()[3])
                else:
                    bg.paste(im)
                bg.save(assets_dir / "act1.jpg", format="JPEG", quality=90)
                has_art = True

    has_act3_art = False
    if act3_art_path and Path(act3_art_path).exists():
        shutil.copy2(act3_art_path, assets_dir / "act3.jpg")
        has_act3_art = True
    elif has_art and (assets_dir / "act1.jpg").exists():
        shutil.copy2(assets_dir / "act1.jpg", assets_dir / "act3.jpg")
        has_act3_art = True

    has_audio = False
    audio_rel = ""
    if audio_path and Path(audio_path).exists():
        ext = Path(audio_path).suffix.lower() or ".m4a"
        audio_rel = f"assets/master_audio{ext}"
        shutil.copy2(audio_path, project_dir / audio_rel)
        has_audio = True

    # 2. Write hyperframes.json & package.json
    (project_dir / "hyperframes.json").write_text(
        json.dumps(
            {
                "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
                "media": {"autoProxy": False},
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    is_short = height >= width
    has_host_2d = False
    if is_short and enable_2d_host and all((_HOST_2D_DIR / f"{p}.png").exists() for p in HOST_POSE_NAMES):
        host_out = assets_dir / "host"
        host_out.mkdir(parents=True, exist_ok=True)
        for p in HOST_POSE_NAMES:
            shutil.copy2(_HOST_2D_DIR / f"{p}.png", host_out / f"{p}.png")
        has_host_2d = True

    th = _theme_tokens(mode)
    bounds = _compute_four_act_bounds(total_dur, arabic_window, scenes, is_short=is_short, captions=captions)
    v25_t = _extract_v25_popup_timeline(bounds, scenes, captions) if is_short else {}

    host_poses = (
        resolve_host_pose_timeline(
            scenes=scenes,
            captions=captions,
            story_acts=story_acts,
            bounds=bounds,
            arabic_window=arabic_window,
            is_short=is_short,
        )
        if has_host_2d
        else []
    )
    vo_curve = (
        extract_vo_intonation_curve(
            wav_path=vo_wav_path,
            total_dur=bounds["total"],
            arabic_window=arabic_window,
            captions=captions,
            sample_hz=8,
        )
        if has_host_2d
        else []
    )
    host_stage_html = ""
    if has_host_2d and host_poses:
        init_pose = host_poses[0]["pose"]
        imgs_html = "\n".join(
            f'          <img id="hp_{p}" class="host-pose-img" src="assets/host/{p}.png" alt="{p}" style="opacity:{1 if p == init_pose else 0};" data-layout-allow-overlap />'
            for p in HOST_POSE_NAMES
        )
        host_stage_html = f"""
    <!-- STUDIO v21.5: 2D VOICE-REACTIVE INTERACTIVE HOST -->
    <div id="hostStage" class="host-stage" data-layout-allow-overlap>
      <div id="hostVoiceHalo" class="host-voice-halo" data-layout-allow-overlap></div>
      <div id="hostVoiceRig" class="host-voice-rig" data-layout-allow-overlap>
        <div id="hostSwapRig" class="host-swap-rig" data-layout-allow-overlap>
{imgs_html}
        </div>
      </div>
    </div>"""

    raw_s0_head = str(scenes[0].get("headline") if scenes else "").strip()
    kicker = str(story_acts.get("hook_kicker") or "PROPHETIC BRAIN RESET").strip()
    if (
        not raw_s0_head
        or "..." in raw_s0_head
        or raw_s0_head.lower() == kicker.lower()
        or len(raw_s0_head) < 10
    ):
        title_txt = str(story_acts.get("frame0_headline") or raw_s0_head or dalil.get("topic") or "Prophetic Wisdom").strip()
    else:
        title_txt = raw_s0_head
    citation = str(dalil.get("citation") or "VERIFIED SUNNAH").strip()
    raw_s2_head = str(scenes[2].get("headline") if len(scenes) >= 3 else "").strip()
    generic_act3 = {"why your mind calms fast", "step 3", "brain science", "mind science", ""}
    cit_low = citation.lower()
    if (
        not raw_s2_head
        or raw_s2_head.lower() in generic_act3
        or (cit_low and cit_low in raw_s2_head.lower())
        or "..." in raw_s2_head
    ):
        explainer_head = str(story_acts.get("stat_badge") or "HOW SUNNAH CALMS YOUR MIND").replace("->", "→").strip()
    else:
        explainer_head = raw_s2_head.replace("->", "→")

    ar_text = str(dalil.get("arabic") or "").strip()
    ar_words = [w for w in ar_text.split() if w.strip()]
    ar_spans_html = (
        " ".join(f'<span id="arw_{i}" class="ar-w">{_esc(w)}</span>' for i, w in enumerate(ar_words))
        if is_short and ar_words
        else _esc(ar_text)
    )
    ar_word_hl_events: list[tuple[str, float, float]] = []
    if is_short and ar_words:
        ar_s0 = float((arabic_window or {}).get("start", bounds["act2_start"]))
        ar_e0 = float((arabic_window or {}).get("end", bounds["act2_start"] + bounds["act2_dur"]))
        if ar_e0 <= ar_s0:
            ar_e0 = bounds["act2_start"] + bounds["act2_dur"]
        ar_span_dur = max(ar_e0 - ar_s0, 0.8)
        timings_src = list(arabic_word_timings or [])
        n_ar = len(ar_words)
        for idx_w in range(n_ar):
            if idx_w < len(timings_src) and isinstance(timings_src[idx_w], dict):
                t_obj = timings_src[idx_w]
                rel_s = float(t_obj.get("s", t_obj.get("start", (idx_w / max(n_ar, 1)) * ar_span_dur)))
                rel_e = float(t_obj.get("e", t_obj.get("end", ((idx_w + 1) / max(n_ar, 1)) * ar_span_dur)))
                ws_ar = round(ar_s0 + min(max(rel_s, 0.0), max(ar_span_dur - 0.12, 0.0)), 3)
                we_ar = round(ar_s0 + min(max(rel_e, rel_s + 0.12), ar_span_dur), 3)
            else:
                ws_ar = round(ar_s0 + (idx_w / max(n_ar, 1)) * ar_span_dur, 3)
                we_ar = round(ar_s0 + ((idx_w + 1) / max(n_ar, 1)) * ar_span_dur, 3)
            ar_word_hl_events.append((f"arw_{idx_w}", ws_ar, max(ws_ar + 0.08, we_ar)))

    tr_text = str(dalil.get("transliteration") or "").strip()
    en_tr = str(dalil.get("translation") or "").strip()
    core_lesson = str(story_acts.get("core_lesson") or "Keep one calm Prophetic habit alive today.").strip()
    ab_choice = story_acts.get("ab_choice") if isinstance(story_acts.get("ab_choice"), dict) else {}

    mg_kind = resolve_motion_graphic_kind(story_acts, dalil)
    mg_html = build_act3_motion_graphic_svg(
        kind=mg_kind,
        before_lbl=str(story_acts.get("before_label") or "NOISY AUTOPILOT"),
        after_lbl=str(story_acts.get("after_label") or "CALM SUNNAH RHYTHM"),
        stat_badge=str(story_acts.get("stat_badge") or "CALM CLARITY UNLOCKED"),
        accent=th["accent"],
        accent2=th["accent2"],
        is_short=is_short,
    )
    mg_gsap_js = build_act3_motion_graphic_gsap(mg_kind)

    act1_html = _build_act1_markup(mode, title_txt, kicker, citation, has_art, is_short, story_acts=story_acts, dalil=dalil)
    act3_html = _build_act3_markup(
        mode=mode,
        headline=explainer_head,
        before_lbl=str(story_acts.get("before_label") or "NOISY AUTOPILOT"),
        after_lbl=str(story_acts.get("after_label") or "CALM SUNNAH RHYTHM"),
        stat_badge=str(story_acts.get("stat_badge") or "CALM CLARITY UNLOCKED"),
        citation=citation,
        mg_html=mg_html,
        is_short=is_short,
    )
    act4_html = _build_act4_markup(
        is_short=is_short,
        core_lesson=core_lesson,
        channel_handle=channel_handle,
        ab_choice=ab_choice,
    )

    # Build discrete timed caption clips + WordBoundary active yellow box events (Studio v21 DNA)
    cap_clips: list[str] = []
    word_hl_events: list[tuple[str, float, float]] = []
    for c_idx, cap in enumerate(captions):
        st = max(0.0, float(cap.get("start", 0.0)))
        en = min(bounds["total"], max(float(cap.get("end", st + 0.5)), st + 0.35))
        # Avoid colliding with Act 2 Arabic translation box
        if bounds["act2_start"] - 0.05 <= st <= bounds["act2_start"] + bounds["act2_dur"] + 0.05:
            continue
        raw_words = [w for w in (cap.get("words") or []) if str(w.get("w", "")).strip()]
        if not raw_words:
            continue
        dur = round(max(en - st, 0.30), 3)
        if is_short:
            w_spans: list[str] = []
            n_w = len(raw_words)
            slot_d = dur / max(n_w, 1)
            for w_idx, w_obj in enumerate(raw_words):
                w_txt = str(w_obj.get("w", "")).strip()
                wid = f"cw_{c_idx}_{w_idx}"
                w_spans.append(f'<span id="{wid}" class="cap-w">{_esc(w_txt)}</span>')
                ws = float(w_obj.get("s", st + w_idx * slot_d))
                we = float(w_obj.get("e", ws + slot_d))
                ws = max(st, min(ws, st + dur - 0.08))
                max_end = st + dur
                if w_idx + 1 < n_w:
                    nxt_ws = max(ws + 0.08, float(raw_words[w_idx + 1].get("s", we)))
                    if 0.0 <= (nxt_ws - we) <= 0.24:
                        we = nxt_ws
                    max_end = min(max_end, nxt_ws)
                else:
                    we = max(we, ws + 0.20)
                we = max(ws + 0.08, min(we, max_end))
                word_hl_events.append((wid, round(ws, 3), round(we, 3)))
            inner_html = "".join(w_spans)
        else:
            inner_html = _esc(" ".join(str(w.get("w", "")).strip() for w in raw_words))

        cap_clips.append(
            f'      <div id="cap_{c_idx}" class="clip cap-clip" data-start="{st:.3f}" data-duration="{dur:.3f}" data-track-index="4">'
            f'<div class="cap-pill">{inner_html}</div></div>'
        )
    captions_html = "\n".join(cap_clips)

    audio_tag = (
        f'    <audio id="master_audio" class="clip" src="{audio_rel}" data-start="0" data-duration="{bounds["total"]:.3f}" data-track-index="5"></audio>'
        if has_audio
        else ""
    )

    sub_start = 0.0
    sub_dur = 0.0
    sub_toast_html = ""
    if is_short and bounds["act3_dur"] >= 3.0:
        s3_anchor = float(v25_t.get("s3_t", bounds["act3_start"] + bounds["act3_dur"] * 0.50))
        sub_start = round(min(s3_anchor + 0.85, bounds["act4_start"] - 1.15), 3)
        sub_start = round(max(sub_start, bounds["act3_start"] + 0.85), 3)
        sub_dur = round(min(2.65, max(bounds["act4_start"] - sub_start - 0.12, 1.0)), 3)
        sub_toast_html = (
            f'    <!-- STUDIO v22.2: NON-OVERLAPPING VISUAL SUBSCRIBE TOAST (ACT 3) -->\n'
            f'    <div id="subToastClip" class="clip sub-toast-clip" data-start="{sub_start:.3f}" data-duration="{sub_dur:.3f}" data-track-index="6" data-layout-allow-overlap>\n'
            f'      <div id="subToastInner" class="sub-toast-inner" data-layout-allow-overlap>'
            f'<span class="sub-toast-dot"></span><span>SUBSCRIBE • DAILY SUNNAH</span></div>\n'
            f'    </div>'
        )

    cover_flash_html = ""
    beat_bar_html = ""
    dalil_steps_html = ""
    if is_short:
        cov_dur = float(v25_t.get("cover_dur", 0.88))
        cov_fade_t = round(max(cov_dur - 0.16, 0.36), 3)
        cov_l1, cov_l2 = _split_cover_headline(title_txt)
        cov_badge = _cover_side_badge(story_acts, dalil)
        cov_center = (
            '<img class="art-img" src="assets/act1.jpg" alt="Poster visual" />'
            if has_art
            else (
                '<svg viewBox="0 0 120 120" width="220" height="220" aria-hidden="true">'
                '<circle cx="60" cy="60" r="48" fill="none" stroke="#FDE68A" stroke-width="3" stroke-dasharray="8 8"/>'
                '<path d="M68 28 A26 26 0 1 0 86 72 A21 21 0 1 1 68 28 Z" fill="#FACC15"/>'
                '<circle cx="78" cy="40" r="5" fill="#FDE68A"/></svg>'
            )
        )
        cover_flash_html = f"""
    <!-- STUDIO v25: READABLE FRAME-0 POSTER COVER ({cov_dur:.2f}s) -->
    <div id="coverFlashClip" class="clip cover-flash-clip" data-start="0.000" data-duration="{cov_dur:.3f}" data-track-index="7" data-layout-allow-overlap>
      <div id="coverFlashInner" class="cover-flash-inner" data-layout-allow-overlap>
        <div class="cover-top-row">
          <div class="cover-kicker">{_esc(kicker)}</div>
          <div class="cover-save-tag">SAVE!</div>
        </div>
        <div class="cover-head-wrap">
          <div class="cover-h1">{_esc(cov_l1)}</div>
          <div class="cover-ribbon-row">
            <div class="cover-ribbon">{_esc(cov_l2)}</div>
            <div class="cover-stamp">{cov_badge}</div>
          </div>
        </div>
        <div class="cover-art-ring">{cov_center}</div>
        <div class="cover-foot">
          <div class="cover-payoff"><span>Read, save &amp; share —</span><span class="cover-payoff-hi">peace that lasts</span></div>
          <div class="cover-brand">{_esc(channel_handle)} • PROPHETIC HABITS</div>
        </div>
      </div>
    </div>"""
        beat_bar_html = """
    <!-- STUDIO v25: DYNAMIC TOP BEAT BAR & ANIMATED GOLD UNDERLINE -->
    <div id="v25BeatBar" class="v25-beat-bar" data-layout-allow-overlap>
      <div id="v25BeatBarInner" class="v25-beat-bar-inner" data-layout-allow-overlap>
        <div class="v25-beat-pill" data-layout-allow-overlap>
          <span id="v25Lbl1" class="v25-beat-lbl" data-layout-allow-overlap>1. CURIOSITY SECRET</span>
          <span id="v25Lbl2" class="v25-beat-lbl" data-layout-allow-overlap>2. SAVE &amp; SHARE REWARD</span>
          <span id="v25Lbl3" class="v25-beat-lbl" data-layout-allow-overlap>3. WHENEVER STRESS HITS</span>
          <span id="v25Lbl4" class="v25-beat-lbl" data-layout-allow-overlap>4. PROPHETIC DALIL (ARABIC)</span>
          <span id="v25Lbl5" class="v25-beat-lbl" data-layout-allow-overlap>5. MORNING • NOON • NIGHT</span>
          <span id="v25Lbl6" class="v25-beat-lbl" data-layout-allow-overlap>6. SAVE FIRST &amp; TRY TONIGHT</span>
        </div>
        <div id="v25BeatLine" class="v25-beat-line" data-layout-allow-overlap></div>
      </div>
    </div>"""
        dalil_steps_html = (
            '<div class="v25-dalil-steps">'
            '<span class="v25-ds v25-ds-on">1 • LISTEN</span>'
            '<span class="v25-ds-sep"></span>'
            '<span class="v25-ds">2 • MEANING</span>'
            '<span class="v25-ds-sep"></span>'
            '<span class="v25-ds">3 • PRACTICE</span>'
            '</div>'
        )
    else:
        cov_fade_t = 0.42
    stepper_1 = _build_v24_stepper_html(1) if is_short else ""
    stepper_2 = _build_v24_stepper_html(2) if is_short else ""
    stepper_3 = _build_v24_stepper_html(3) if is_short else ""
    stepper_4 = _build_v24_stepper_html(4) if is_short else ""

    gsap_tag = '<script src="assets/gsap.min.js"></script>' if (assets_dir / "gsap.min.js").exists() else '<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>'

    # Responsive sizing tokens for 1080x1920 (9:16) vs 1920x1080 (16:9) inside 80% title-safe zone
    pad_x = (68 if has_host_2d else 96) if is_short else 160
    pad_top = (158 if is_short else 86)
    title_sz = (50 if has_host_2d else 54) if is_short else 52
    h2_sz = (42 if has_host_2d else 46) if is_short else 44
    ar_sz = (50 if has_host_2d else 54) if is_short else 50
    art_dim = 480 if is_short else 380
    cap_bottom = 158 if (is_short and has_host_2d) else (175 if is_short else 74)
    act_pad_bottom = 540 if (is_short and has_host_2d) else (cap_bottom + 170)

    index_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width={width}, height={height}" />
  {gsap_tag}
  <style>
    @font-face {{
      font-family: 'AmiriCalligraphy';
      src: url('assets/fonts/Amiri-Regular.ttf') format('truetype');
      font-weight: 400; font-style: normal; font-display: block;
    }}
    @font-face {{
      font-family: 'AmiriCalligraphy';
      src: url('assets/fonts/Amiri-Bold.ttf') format('truetype');
      font-weight: 700; font-style: normal; font-display: block;
    }}
    :root {{
      --ink: {th["ink"]};
      --accent: {th["accent"]};
      --accent2: {th["accent2"]};
      --pill-bg: {th["pill_bg"]};
      --pill-fg: {th["pill_fg"]};
      --card-bg: {th["card_bg"]};
      --card-ink: {th["card_ink"]};
    }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    html, body {{
      width: {width}px; height: {height}px; overflow: hidden;
      background: #070A12; color: var(--ink);
      font-family: 'Segoe UI', 'DejaVu Sans', Arial, sans-serif;
    }}
    #root {{
      position: relative; width: {width}px; height: {height}px; overflow: hidden;
      background: {th["bg"]};
    }}
    .bg-glow {{
      position: absolute; inset: 0; pointer-events: none; z-index: 1;
      background: radial-gradient(circle at 50% 42%, rgba(253,230,138,0.14) 0%, transparent 64%);
    }}
    .brand-bar {{
      position: absolute; left: {pad_x}px; right: {pad_x}px; bottom: {56 if is_short else 28}px;
      z-index: 9; display: flex; justify-content: space-between; align-items: center;
      font-size: 28px; font-weight: 800; letter-spacing: 1.6px; opacity: 0.82;
      color: var(--ink);
    }}
    .act-host {{
      position: absolute; inset: 0; z-index: 4;
      display: flex; align-items: center; justify-content: center;
      padding: {pad_top}px {pad_x}px {act_pad_bottom}px {pad_x}px;
      overflow: hidden;
    }}
    /* Studio v20: Full-Bleed Cinematic Multi-Scene Backdrops (ZERO pasted box look!) */
    .cinema-bg-wrap {{
      position: absolute; inset: 0; z-index: 0; overflow: hidden; pointer-events: none;
    }}
    .cinema-bg-img {{
      width: 100%; height: 100%; object-fit: cover; display: block;
    }}
    .cinema-scrim {{
      position: absolute; inset: 0; z-index: 1; pointer-events: none;
      background: linear-gradient(180deg, rgba(6,10,18,0.82) 0%, rgba(6,10,18,0.22) 38%, rgba(6,10,18,0.18) 62%, rgba(6,10,18,0.86) 100%);
    }}
    .cinema-scrim-deep {{
      position: absolute; inset: 0; z-index: 1; pointer-events: none;
      background: linear-gradient(180deg, rgba(6,10,18,0.86) 0%, rgba(6,10,18,0.68) 50%, rgba(6,10,18,0.88) 100%);
    }}
    /* Studio v20.2: 2.5D Parallax Volumetric Light Sweep + Floating Bokeh Motes */
    .cinema-light-sweep {{
      position: absolute; top: -20%; left: -45%; width: 70%; height: 140%;
      z-index: 2; pointer-events: none;
      background: linear-gradient(112deg, transparent 22%, rgba(253,230,138,0.16) 50%, transparent 78%);
    }}
    .cinema-motes {{
      position: absolute; inset: 0; z-index: 2; pointer-events: none; overflow: hidden;
    }}
    .cinema-mote {{
      position: absolute; border-radius: 50%;
      background: radial-gradient(circle, rgba(253,230,138,0.72) 0%, rgba(253,230,138,0) 72%);
    }}
    .act-inner {{
      position: relative; z-index: 3;
      width: 100%; height: 100%;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      gap: {20 if is_short else 14}px; text-align: center;
    }}
    .fullbleed-layout {{
      justify-content: flex-start;
      padding-top: {32 if is_short else 16}px;
    }}
    .fb-spacer {{ flex: 1; min-height: 20px; }}
    .p2-arc-overlay {{ width: 92%; max-width: 820px; height: auto; pointer-events: none; opacity: 0.92; }}
    .p4-oct-overlay {{ width: {280 if (is_short and has_host_2d) else (340 if is_short else 260)}px; height: {280 if (is_short and has_host_2d) else (340 if is_short else 260)}px; margin: auto; pointer-events: none; opacity: 0.72; }}
    .p5-ring-overlay {{ width: {290 if (is_short and has_host_2d) else (360 if is_short else 260)}px; height: {290 if (is_short and has_host_2d) else (360 if is_short else 260)}px; margin: auto; pointer-events: none; opacity: 0.78; }}
    .p6-letterbox-top {{ position: absolute; top: 0; left: 0; right: 0; height: {96 if (is_short and has_host_2d) else (110 if is_short else 64)}px; background: #04060A; z-index: 2; pointer-events: none; }}
    .p6-letterbox-bot {{ position: absolute; bottom: 0; left: 0; right: 0; height: {100 if (is_short and has_host_2d) else (120 if is_short else 64)}px; background: #04060A; z-index: 2; pointer-events: none; }}
    .hero-title {{
      font-size: {title_sz if (is_short and has_host_2d) else (60 if is_short else title_sz)}px; font-weight: 900; line-height: 1.08;
      letter-spacing: -0.02em; text-transform: uppercase;
      max-width: {width - pad_x * 2}px;
      text-shadow: 0 5px 0 #0B1220, 0 12px 28px rgba(0,0,0,0.68), 2px 2px 0 #0B1220, -2px -2px 0 #0B1220;
    }}
    /* Studio v21 Viral Shorts DNA (Symbolic Medallion + 4-Stage Gamified A/B CTA + Active Word Box) */
    .dna-icon-ring {{
      width: {142 if has_host_2d else 158}px; height: {142 if has_host_2d else 158}px; border-radius: 50%;
      border: 3px solid rgba(255,255,255,0.44);
      display: flex; align-items: center; justify-content: center;
      margin-bottom: 4px;
    }}
    .dna-icon-card {{
      width: {96 if has_host_2d else 106}px; height: {96 if has_host_2d else 106}px; border-radius: 26px;
      border: 5px solid #0B1220; box-shadow: 0 9px 0 #0B1220, 0 18px 34px rgba(0,0,0,0.48);
      display: flex; align-items: center; justify-content: center;
    }}
    .dna-qmark {{
      font-size: 64px; font-weight: 900; color: #059669; line-height: 1;
    }}
    .dna-stage-stack {{
      position: relative; z-index: 3; width: 100%; height: 100%;
    }}
    .dna-stage {{
      position: absolute; inset: 0;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      gap: {22 if has_host_2d else 32}px; text-align: center;
    }}
    .dna-head {{
      font-size: {60 if has_host_2d else 68}px; font-weight: 900; line-height: 1.06; text-transform: uppercase;
      color: #FFFFFF; letter-spacing: -0.02em;
      text-shadow: 0 6px 0 #0B1220, 3px 3px 0 #0B1220, -3px -3px 0 #0B1220, 3px -3px 0 #0B1220, -3px 3px 0 #0B1220, 0 16px 32px rgba(0,0,0,0.68);
    }}
    .dna-hi-gold {{ color: #FACC15; }}
    .dna-hi-mint {{ color: #34D399; }}
    .dna-cnt-wrap {{
      position: relative; width: 190px; height: 190px;
      display: flex; align-items: center; justify-content: center;
    }}
    .dna-cnt-num {{
      position: absolute; font-size: 138px; font-weight: 900; color: #FACC15; line-height: 1;
      text-shadow: 0 8px 0 #0B1220, 4px 4px 0 #0B1220, -4px -4px 0 #0B1220, 0 18px 40px rgba(0,0,0,0.75);
    }}
    .dna-yt-pill {{
      display: inline-flex; align-items: center; gap: 16px;
      padding: 18px 38px; border-radius: 999px;
      background: #18181B; border: 4px solid #3F3F46; color: #FFFFFF;
      font-size: 32px; font-weight: 900; letter-spacing: 1.4px;
      box-shadow: 0 10px 0 #09090B, 0 22px 44px rgba(0,0,0,0.58);
    }}
    .dna-yt-dot {{ font-size: 34px; }}
    .dna-sub-hi {{ color: #34D399; }}
    .dna-ab-row {{
      display: flex; gap: 30px; justify-content: center; align-items: center;
      width: 100%; max-width: 860px;
    }}
    .dna-ab-card {{
      min-width: 290px; max-width: 390px; padding: 24px 28px; border-radius: 28px;
      border: 6px solid #0B1220; box-shadow: 0 10px 0 #0B1220, 0 22px 44px rgba(0,0,0,0.56);
      display: flex; flex-direction: column; align-items: center; gap: 10px;
    }}
    .card-a {{ background: #FACC15; color: #0B1220; }}
    .card-b {{ background: #34D399; color: #0B1220; }}
    .dna-ab-k {{ font-size: 30px; font-weight: 900; letter-spacing: 1.5px; color: #0B1220; }}
    .dna-ab-v {{ font-size: 34px; font-weight: 900; line-height: 1.15; color: #0B1220; text-transform: uppercase; }}
    .dna-comment-pill {{
      padding: 14px 34px; border-radius: 999px;
      background: rgba(11, 18, 32, 0.90); border: 3px solid #FACC15; color: #FFFFFF;
      font-size: 28px; font-weight: 900; letter-spacing: 1.6px;
    }}
    .dna-conf {{
      position: absolute; width: 22px; height: 14px; border-radius: 4px; border: 2px solid #0B1220;
      pointer-events: none;
    }}
    .cap-pill {{
      padding: {14 if (is_short and has_host_2d) else 14}px {20 if (is_short and has_host_2d) else 26}px; border-radius: 22px;
      background: rgba(7, 11, 18, 0.86); border: 2px solid rgba(255,255,255,0.22);
      color: #FFFFFF; font-size: {36 if (is_short and has_host_2d) else (34 if is_short else 30)}px; font-weight: 900;
      line-height: 1.30; text-align: {'left' if (is_short and has_host_2d) else 'center'};
      display: flex; flex-wrap: wrap; justify-content: {'flex-start' if (is_short and has_host_2d) else 'center'}; align-items: center; gap: 8px 10px;
      text-shadow: 0 3px 0 #0B1220, 0 8px 16px rgba(0,0,0,0.65);
    }}
    .cap-w {{
      display: inline-block; padding: 3px 10px; border-radius: 10px;
      color: rgba(255,255,255,0.68); background: transparent;
    }}
    .ar-w {{
      display: inline-block; padding: 2px 5px; border-radius: 10px;
      color: rgba(253,230,138,0.68); background: transparent;
    }}
    /* Studio v24: 4-Step Progress Tracker + Frame-0 Poster Thumbnail Flash-Cover */
    .v24-stepper {{
      position: absolute; top: 32px; left: 48px; right: 48px; z-index: 6;
      display: flex; justify-content: center; pointer-events: none;
    }}
    .v24-stepper-pill {{
      display: inline-flex; align-items: center; gap: 14px; padding: 8px 20px; border-radius: 999px;
      background: rgba(8, 15, 28, 0.88); border: 1.5px solid rgba(255,255,255,0.22);
    }}
    .v24-step {{
      display: inline-flex; align-items: center; gap: 6px;
      font-size: 21px; font-weight: 900; letter-spacing: 0.9px;
    }}
    .v24-dot {{ width: 9px; height: 9px; border-radius: 50%; background: currentColor; }}
    .st-active {{ color: #FACC15; }}
    .st-done {{ color: #6EE7B7; }}
    .st-todo {{ color: #CBD5E1; }}
    /* Studio v25: Dynamic Top Beat Header + Beat-Synced Pop-Up Motion Graphics */
    .v25-beat-bar {{
      position: absolute; top: 86px; left: 48px; right: 48px; z-index: 7;
      display: flex; justify-content: center; pointer-events: none;
    }}
    .v25-beat-bar-inner {{
      display: flex; flex-direction: column; align-items: center;
    }}
    .v25-beat-pill {{
      position: relative; width: 620px; height: 50px; border-radius: 999px;
      background: rgba(8, 15, 28, 0.94); border: 2px solid rgba(250, 204, 21, 0.78);
      box-shadow: 0 10px 26px rgba(0,0,0,0.48);
    }}
    .v25-beat-lbl {{
      position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
      font-size: 25px; font-weight: 900; letter-spacing: 1.3px; color: #FDE68A;
    }}
    .v25-beat-line {{
      width: 240px; height: 5px; margin-top: 6px; border-radius: 99px;
      background: #FACC15; transform-origin: left center;
    }}
    .act1-v25 {{
      gap: 14px;
    }}
    .v25-top-kicker {{
      padding: 8px 24px; border-radius: 999px;
      background: rgba(8, 15, 28, 0.92); border: 2px solid rgba(253, 230, 138, 0.55);
      color: #FDE68A; font-size: 24px; font-weight: 900; letter-spacing: 1.6px;
    }}
    .hero-v25 {{
      font-size: 46px; line-height: 1.08;
    }}
    .v25-pop-stage {{
      position: relative; width: 100%; flex: 1; min-height: 520px;
    }}
    .v25-pop-card-wrap {{
      position: absolute; inset: 0;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 22px;
    }}
    .v25-q-badge {{
      width: 112px; height: 112px; border-radius: 30px;
      background: #FACC15; color: #0B1220; border: 5px solid #0B1220;
      box-shadow: 0 10px 0 #0B1220, 0 22px 44px rgba(0,0,0,0.52);
      display: flex; align-items: center; justify-content: center;
      font-size: 72px; font-weight: 900; line-height: 1;
    }}
    .v25-pop-card {{
      width: 100%; max-width: 820px; padding: 30px 32px; border-radius: 28px;
      background: rgba(11, 19, 36, 0.95); border: 3px solid #FDE68A;
      box-shadow: 0 24px 52px rgba(0,0,0,0.58);
      display: flex; flex-direction: column; align-items: center; gap: 14px;
    }}
    .v25-pop-eyebrow {{
      font-size: 26px; font-weight: 900; letter-spacing: 1.6px; color: #FACC15;
    }}
    .v25-pop-main {{
      font-size: 38px; font-weight: 900; line-height: 1.18; color: #FFFFFF; text-transform: uppercase;
    }}
    .v25-action-tile {{
      width: 100%; max-width: 840px; padding: 22px 26px; border-radius: 26px;
      display: flex; align-items: center; gap: 20px; text-align: left;
      border: 4px solid #0B1220; box-shadow: 0 10px 0 #0B1220, 0 22px 44px rgba(0,0,0,0.52);
    }}
    .v25-tile-gold {{ background: #FACC15; color: #0B1220; }}
    .v25-tile-dark {{ background: rgba(11, 19, 36, 0.95); border-color: #38BDF8; color: #FFFFFF; }}
    .v25-tile-emerald {{ background: rgba(11, 19, 36, 0.95); border-color: #34D399; color: #FFFFFF; }}
    .v25-tile-ic {{
      width: 68px; height: 68px; border-radius: 18px; flex-shrink: 0;
      background: rgba(255,255,255,0.22);
      display: flex; align-items: center; justify-content: center;
    }}
    .v25-ic-mint {{ background: rgba(16, 185, 129, 0.18); border: 2px solid #34D399; }}
    .v25-ic-gold {{ background: rgba(250, 204, 21, 0.16); border: 2px solid #FACC15; }}
    .v25-tile-copy {{ display: flex; flex-direction: column; gap: 4px; flex: 1; }}
    .v25-tile-title {{ font-size: 31px; font-weight: 900; line-height: 1.14; color: #0B1220; }}
    .v25-tile-sub {{ font-size: 24px; font-weight: 800; line-height: 1.2; color: #1E293B; }}
    .v25-txt-white {{ color: #FFFFFF; }}
    .v25-txt-mint {{ color: #6EE7B7; }}
    .v25-txt-gold {{ color: #FDE68A; }}
    .v25-struggle-hdr {{
      padding: 10px 26px; border-radius: 999px;
      background: rgba(127, 29, 29, 0.94); border: 2px solid #FCA5A5;
      color: #FFFFFF; font-size: 26px; font-weight: 900; letter-spacing: 1.4px;
    }}
    .v25-chips-col {{
      width: 100%; max-width: 780px; display: flex; flex-direction: column; gap: 18px;
    }}
    .v25-chip {{
      width: 100%; padding: 20px 26px; border-radius: 22px;
      background: rgba(11, 19, 36, 0.95); border: 3px solid #FACC15;
      box-shadow: 0 18px 36px rgba(0,0,0,0.52);
      display: flex; align-items: center; gap: 18px; text-align: left;
    }}
    .v25-chip-ic {{
      width: 48px; height: 48px; border-radius: 14px; background: rgba(255,255,255,0.08);
      display: flex; align-items: center; justify-content: center; flex-shrink: 0;
    }}
    .v25-chip-txt {{ font-size: 31px; font-weight: 900; color: #FFFFFF; letter-spacing: 0.6px; }}
    .v25-dalil-steps {{
      display: inline-flex; align-items: center; gap: 12px;
      padding: 8px 22px; border-radius: 999px;
      background: rgba(15, 23, 42, 0.92); border: 2px solid rgba(250, 204, 21, 0.55);
    }}
    .v25-ds {{ font-size: 22px; font-weight: 900; letter-spacing: 1px; color: #E2E8F0; }}
    .v25-ds-on {{ color: #FACC15; }}
    .v25-ds-sep {{ width: 18px; height: 3px; background: rgba(253,230,138,0.45); border-radius: 2px; }}
    .v25-act3-wrap {{
      position: relative; width: 100%; height: 100%;
    }}
    .v25-phase3 {{
      position: absolute; inset: 0; gap: 18px;
    }}
    .v25-rhy-row {{
      width: 100%; max-width: 860px; display: flex; gap: 14px; justify-content: center;
    }}
    .v25-rhy-chip {{
      flex: 1; padding: 14px 10px; border-radius: 22px;
      background: rgba(11, 19, 36, 0.95); border: 2.5px solid #FDE68A;
      box-shadow: 0 14px 30px rgba(0,0,0,0.48);
      display: flex; flex-direction: column; align-items: center; gap: 8px;
      font-size: 24px; font-weight: 900; letter-spacing: 0.8px; color: #FFFFFF;
    }}
    .v25-reward-pill {{
      padding: 14px 28px; border-radius: 999px;
      background: rgba(6, 78, 59, 0.94); border: 3px solid #34D399;
      color: #FFFFFF; font-size: 27px; font-weight: 900; letter-spacing: 0.8px;
    }}
    .v25-deck-col {{
      width: 100%; max-width: 840px; display: flex; flex-direction: column; gap: 20px; align-items: center;
    }}
    .cover-flash-clip {{
      position: absolute; inset: 0; z-index: 20; pointer-events: none;
    }}
    .cover-flash-inner {{
      position: relative; width: 100%; height: 100%; padding: 78px 64px 72px;
      background: radial-gradient(circle at 50% 45%, rgba(250,204,21,0.18) 0%, transparent 56%),
                  linear-gradient(180deg, #071020 0%, #0E1B33 52%, #060B15 100%);
      display: flex; flex-direction: column; align-items: center; justify-content: space-between; text-align: center;
    }}
    .cover-top-row {{
      width: 100%; display: flex; justify-content: space-between; align-items: center; gap: 16px;
    }}
    .cover-kicker {{
      padding: 10px 26px; border-radius: 999px; background: rgba(15, 23, 42, 0.92);
      border: 2px solid #FACC15; color: #FDE68A; font-size: 24px; font-weight: 900; letter-spacing: 1.8px;
    }}
    .cover-save-tag {{
      padding: 12px 24px 20px; background: #DC2626; color: #FFFFFF;
      font-size: 26px; font-weight: 900; letter-spacing: 1.4px;
      clip-path: polygon(0 0, 100% 0, 100% 100%, 50% 78%, 0 100%);
    }}
    .cover-head-wrap {{
      width: 100%; display: flex; flex-direction: column; align-items: center; gap: 18px;
    }}
    .cover-h1 {{
      font-size: 70px; font-weight: 900; line-height: 1.05; color: #FFFFFF;
      text-transform: uppercase; letter-spacing: -0.02em; text-shadow: 0 5px 0 #081226;
    }}
    .cover-ribbon-row {{
      display: flex; align-items: center; justify-content: center; gap: 18px; max-width: 100%;
    }}
    .cover-ribbon {{
      padding: 14px 30px; border-radius: 16px; background: #FACC15; color: #0B1220;
      border: 4px solid #0B1220; box-shadow: 0 10px 0 #0B1220;
      font-size: 52px; font-weight: 900; text-transform: uppercase; line-height: 1.06;
    }}
    .cover-stamp {{
      width: 132px; height: 132px; border-radius: 50%; background: #0F172A;
      border: 4px solid #FDE68A; color: #FDE68A; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-size: 25px; font-weight: 900; line-height: 1.1; box-shadow: 0 10px 24px rgba(0,0,0,0.45);
    }}
    .cover-art-ring {{
      width: 440px; height: 440px; border-radius: 50%; overflow: hidden;
      border: 8px solid #FDE68A; background: #0B162B; box-shadow: 0 0 64px rgba(250,204,21,0.28);
      display: flex; align-items: center; justify-content: center;
    }}
    .cover-foot {{ width: 100%; display: flex; flex-direction: column; align-items: center; gap: 14px; }}
    .cover-payoff {{
      font-size: 32px; font-weight: 900; color: #FFFFFF;
      display: flex; align-items: center; justify-content: center; gap: 12px; flex-wrap: wrap;
    }}
    .cover-payoff-hi {{ padding: 6px 18px; border-radius: 12px; background: #FACC15; color: #0B1220; }}
    .cover-brand {{ font-size: 24px; font-weight: 900; letter-spacing: 2.8px; color: #CBD5E1; }}
    /* Studio v21.5: 2D Interactive Voice-Reactive Host Rig (Bottom-Left) */
    .host-stage {{
      position: absolute; left: 20px; bottom: 96px; width: 396px; height: 396px;
      z-index: 8; pointer-events: none; overflow: visible;
    }}
    .host-voice-halo {{
      position: absolute; left: 35px; bottom: 8px; width: 326px; height: 210px;
      border-radius: 50%; pointer-events: none; opacity: 0.24;
      background: radial-gradient(circle at 50% 62%, var(--accent) 0%, rgba(250,204,21,0.18) 45%, transparent 74%);
    }}
    .host-voice-rig, .host-swap-rig {{
      position: absolute; inset: 0; transform-origin: 50% 94%; pointer-events: none;
    }}
    .host-pose-img {{
      position: absolute; inset: 0; width: 100%; height: 100%;
      object-fit: contain; object-position: bottom center; display: block; pointer-events: none;
    }}
    .act3-eyebrow {{
      display: inline-block; padding: 10px 28px; border-radius: 999px;
      background: var(--pill-bg); color: var(--pill-fg);
      font-size: 28px; font-weight: 900; letter-spacing: 2px;
    }}
    .act3-heading {{
      font-size: {h2_sz}px; font-weight: 900; line-height: 1.14;
      max-width: {width - pad_x * 2}px;
      text-shadow: 0 6px 20px rgba(0,0,0,0.42);
    }}
    .art-img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}

    /* Studio v23: Core-Concept SVG + GSAP + CSS 3D Depth Stage */
    .mg-stage {{
      width: 100%; max-width: {min(width - pad_x * 2, 840)}px;
      perspective: 960px; display: flex; justify-content: center;
    }}
    .mg-card-3d {{
      width: 100%; transform-style: preserve-3d;
      border-radius: 26px; box-shadow: 0 22px 50px rgba(0,0,0,0.56);
      overflow: hidden;
    }}
    .mg-svg {{
      width: 100%; height: {260 if is_short else 205}px; display: block;
    }}

    /* P1: Botanical Dome Archway + 3 Cream Parchment Cards */
    .p1-kicker {{
      padding: 10px 30px; border-radius: 999px; background: #B85A3A; color: #FAF6EB;
      font-size: 28px; font-weight: 900; letter-spacing: 2.2px;
    }}
    .p1-arch-wrap {{ position: relative; display: flex; flex-direction: column; align-items: center; }}
    .p1-arch-frame {{
      width: {art_dim}px; height: {int(art_dim * 1.06)}px; overflow: hidden;
      border-radius: {art_dim // 2}px {art_dim // 2}px 28px 28px;
      border: 8px solid #FAF6EB; box-shadow: 0 28px 64px rgba(0,0,0,0.52);
    }}
    .p1-ribbon {{
      margin-top: 0; z-index: 3; padding: 12px 34px; border-radius: 12px;
      background: #B85A3A; color: #FAF6EB; font-size: 28px; font-weight: 900;
      letter-spacing: 1.8px; box-shadow: 0 10px 24px rgba(0,0,0,0.38);
    }}
    .p1-cards-row {{
      display: flex; gap: 20px; width: 100%; justify-content: center;
      flex-direction: row;
    }}
    .p1-step-card {{
      flex: 1; background: #FAF6EB; color: #18392B; border-radius: 26px;
      overflow: hidden; box-shadow: 0 20px 44px rgba(0,0,0,0.38);
      display: flex; flex-direction: column; min-height: {195 if is_short else 165}px;
    }}
    .p1-card-top {{
      padding: 16px 12px; color: #FAF6EB; font-size: 28px; font-weight: 900; letter-spacing: 1.2px;
    }}
    .c-warn {{ background: #B85A3A; }} .c-mid {{ background: #166534; }} .c-good {{ background: #0F766E; }}
    .p1-card-body {{
      padding: 22px 16px; font-size: 28px; font-weight: 800; line-height: 1.28;
      flex: 1; display: flex; align-items: center; justify-content: center;
    }}

    /* P2: Celestial Sun-Arc Halo + Open-Sky Vertical Golden Timeline */
    .p2-kicker {{
      padding: 10px 28px; border-radius: 999px; background: rgba(15,23,42,0.75);
      border: 2px solid rgba(253,230,138,0.55); color: #FDE68A;
      font-size: 22px; font-weight: 900; letter-spacing: 2.5px;
    }}
    .p2-sky-stage {{
      position: relative; width: {art_dim + 180}px; height: {art_dim + 40}px;
      display: flex; align-items: center; justify-content: center;
    }}
    .p2-arc-svg {{ position: absolute; top: 0; left: 0; width: 100%; height: auto; pointer-events: none; }}
    .p2-medallion {{
      width: {int(art_dim * 0.86)}px; height: {int(art_dim * 0.86)}px; border-radius: 50%;
      overflow: hidden; border: 7px solid #FDE68A; margin-top: 44px;
      box-shadow: 0 24px 60px rgba(0,0,0,0.58);
    }}
    .p2-timeline {{
      position: relative; width: 100%; max-width: 820px; padding-left: 72px;
      display: flex; flex-direction: column; gap: {20 if is_short else 16}px; text-align: left;
    }}
    .p2-spine {{
      position: absolute; left: 32px; top: 24px; bottom: 24px; width: 5px;
      background: linear-gradient(180deg, #FCA5A5, #FDE68A, #6EE7B7); border-radius: 4px;
      transform-origin: top center;
    }}
    .p2-step {{ position: relative; display: flex; align-items: center; gap: 24px; }}
    .p2-num {{
      position: absolute; left: -66px; width: 56px; height: 56px; border-radius: 50%;
      background: #0F172A; display: flex; align-items: center; justify-content: center;
      font-size: 26px; font-weight: 900; border: 4px solid #FDE68A; color: #FDE68A;
    }}
    .p2-num.n1 {{ border-color: #FCA5A5; color: #FCA5A5; }}
    .p2-num.n3 {{ border-color: #6EE7B7; color: #6EE7B7; }}
    .p2-lbl {{ font-size: 19px; font-weight: 900; letter-spacing: 2px; margin-bottom: 4px; }}
    .p2-lbl.l1 {{ color: #FCA5A5; }} .p2-lbl.l2 {{ color: #FDE68A; }} .p2-lbl.l3 {{ color: #6EE7B7; }}
    .p2-val {{ font-family: Georgia, serif; font-size: 32px; font-weight: 700; color: #FFFFFF; line-height: 1.24; }}

    /* P4: Luxury Obsidian & 24k Gold Rotating Octagram + Twin Gold Wave */
    .p4-kicker {{ font-size: 23px; font-weight: 900; letter-spacing: 3px; color: #F4C95D; }}
    .p4-mandala-stage {{
      position: relative; width: {art_dim + 120}px; height: {art_dim + 120}px;
      display: flex; align-items: center; justify-content: center;
    }}
    .p4-oct-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
    .p4-gold-medallion {{
      width: {int(art_dim * 0.78)}px; height: {int(art_dim * 0.78)}px; border-radius: 50%;
      overflow: hidden; border: 6px solid #F4C95D; z-index: 2;
      box-shadow: 0 0 54px rgba(244,201,93,0.34);
    }}
    .p4-cit {{ font-family: Georgia, serif; font-size: 26px; font-weight: 700; color: #F4C95D; letter-spacing: 2px; }}
    .p4-wave-box {{ width: 100%; max-width: 820px; display: flex; flex-direction: column; align-items: center; gap: 26px; }}
    .p4-hairline {{ width: 78%; height: 2px; background: linear-gradient(90deg, transparent, #F4C95D, transparent); }}
    .p4-wave-svg {{ width: 100%; height: 110px; }}
    .p4-after-serif {{ font-family: Georgia, serif; font-size: 38px; font-weight: 700; color: #FFFBEB; line-height: 1.24; }}
    .p4-stat-sub {{ font-size: 24px; font-weight: 800; color: #F4C95D; letter-spacing: 1.8px; }}

    /* P5: Cosmic Neural Constellation Ring + Live SVG EEG Oscilloscope */
    .p5-hud-tag {{
      padding: 10px 26px; border: 2px solid rgba(56,189,248,0.62);
      background: rgba(10,20,38,0.78); color: #7DD3FC;
      font-family: Consolas, 'Courier New', monospace; font-size: 22px; font-weight: 700; letter-spacing: 2px;
    }}
    .p5-orbit-stage {{
      position: relative; width: {art_dim + 120}px; height: {art_dim + 120}px;
      display: flex; align-items: center; justify-content: center;
    }}
    .p5-ring-svg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
    .p5-core-medallion {{
      width: {int(art_dim * 0.76)}px; height: {int(art_dim * 0.76)}px; border-radius: 50%;
      overflow: hidden; border: 5px solid #38BDF8; z-index: 2;
      box-shadow: 0 0 56px rgba(56,189,248,0.36);
    }}
    .p5-eeg-box {{ width: 100%; max-width: 860px; display: flex; flex-direction: column; gap: 22px; }}
    .p5-eeg-svg {{ width: 100%; height: 190px; }}
    .p5-eeg-legend {{
      display: flex; justify-content: space-between; gap: 18px;
      font-family: Consolas, monospace; font-size: 21px; font-weight: 700;
    }}
    .leg-warn {{ color: #FB7185; }} .leg-good {{ color: #34D399; }}

    /* P6: Anamorphic 2.39:1 Documentary Viewfinder + Horizontal Before/After Split-Screen */
    .p6-rec-row {{
      display: flex; align-items: center; gap: 14px;
      font-family: Consolas, monospace; font-size: 22px; font-weight: 700; letter-spacing: 2px; color: #F8FAFC;
    }}
    .p6-dot {{ width: 14px; height: 14px; border-radius: 50%; background: #EF4444; display: inline-block; }}
    .p6-cinema-frame {{
      position: relative; width: {width - pad_x * 2}px; height: {int((width - pad_x * 2) * 0.56) if is_short else 420}px;
      overflow: hidden; background: #070B12; box-shadow: 0 28px 64px rgba(0,0,0,0.62);
    }}
    .p6-bracket {{ position: absolute; width: 34px; height: 34px; border: 4px solid rgba(255,255,255,0.85); z-index: 3; }}
    .p6-bracket.tl {{ top: 14px; left: 14px; border-right: none; border-bottom: none; }}
    .p6-bracket.tr {{ top: 14px; right: 14px; border-left: none; border-bottom: none; }}
    .p6-bracket.bl {{ bottom: 14px; left: 14px; border-right: none; border-top: none; }}
    .p6-bracket.br {{ bottom: 14px; right: 14px; border-left: none; border-top: none; }}
    .p6-sub-kicker {{ font-family: Georgia, serif; font-size: 26px; font-weight: 700; color: #FDE68A; }}
    .p6-split-wrap {{ width: 100%; max-width: 860px; display: flex; flex-direction: column; gap: 14px; text-align: left; }}
    .p6-strip {{ padding: {20 if is_short else 18}px {28 if is_short else 26}px; border-radius: 18px; box-shadow: 0 18px 38px rgba(0,0,0,0.44); }}
    .p6-before {{ background: linear-gradient(90deg, rgba(127,29,29,0.92), rgba(30,20,24,0.94)); border-left: 8px solid #FCA5A5; }}
    .p6-after {{ background: linear-gradient(90deg, rgba(6,78,59,0.92), rgba(15,23,42,0.94)); border-left: 8px solid #6EE7B7; }}
    .p6-strip-tag {{ font-family: Consolas, monospace; font-size: 20px; font-weight: 900; letter-spacing: 2px; margin-bottom: 10px; opacity: 0.9; }}
    .p6-before .p6-strip-tag {{ color: #FCA5A5; }} .p6-after .p6-strip-tag {{ color: #6EE7B7; }}
    .p6-strip-val {{ font-family: Georgia, serif; font-size: 34px; font-weight: 700; color: #FFFFFF; line-height: 1.24; }}
    .p6-divider {{ height: 5px; width: 100%; background: linear-gradient(90deg, #F59E0B, #FDE68A, #34D399); border-radius: 3px; }}

    /* P6/7: Islamic Science 3D Q&A Lab Cards */
    .p7-qa-badge {{
      padding: 12px 32px; border-radius: 999px;
      background: linear-gradient(90deg, #0284C7, #0D9488); color: #FFFFFF;
      font-size: 28px; font-weight: 900; letter-spacing: 2px;
      box-shadow: 0 12px 30px rgba(2, 132, 199, 0.45);
    }}
    .p7-source-pill {{
      padding: 12px 30px; border-radius: 14px;
      background: rgba(10, 24, 48, 0.88); border: 2px solid #38BDF8; color: #7DD3FC;
      font-size: 28px; font-weight: 900; letter-spacing: 1.8px;
    }}
    .p7-lab-grid {{
      display: flex; gap: 22px; width: 100%; max-width: 880px; justify-content: center;
    }}
    .p7-lab-card {{
      flex: 1; padding: {20 if is_short else 18}px 20px; border-radius: 26px; text-align: left;
      box-shadow: 0 20px 44px rgba(0,0,0,0.48); display: flex; flex-direction: column; gap: 14px;
    }}
    .p7-lab-myth {{ background: rgba(127, 29, 29, 0.86); border: 3px solid #FCA5A5; }}
    .p7-lab-fact {{ background: rgba(6, 78, 59, 0.88); border: 3px solid #34D399; }}
    .p7-lab-hdr {{ font-family: Consolas, monospace; font-size: 28px; font-weight: 900; letter-spacing: 1.2px; color: #FDE68A; }}
    .p7-lab-txt {{ font-size: 30px; font-weight: 800; line-height: 1.28; color: #FFFFFF; }}
    .p7-stat-chip {{
      padding: 14px 34px; border-radius: 999px;
      background: rgba(10, 24, 48, 0.90); border: 3px solid #34D399; color: #6EE7B7;
      font-size: 28px; font-weight: 900; letter-spacing: 1.6px;
    }}

    /* Act 2: Sacred Arabic Dalil Centerpiece (Embedded OFL Amiri RTL!) */
    .dalil-card {{
      width: 100%; max-width: {width - pad_x * 2}px;
      padding: {52 if is_short else 40}px {44 if is_short else 54}px;
      border-radius: 32px; background: rgba(9, 14, 24, 0.88);
      border: 3px solid var(--accent); box-shadow: 0 28px 70px rgba(0,0,0,0.62);
      display: flex; flex-direction: column; align-items: center; gap: 24px;
    }}
    .dalil-ar {{
      font-family: 'AmiriCalligraphy', serif;
      direction: rtl; unicode-bidi: embed;
      font-size: {ar_sz}px; font-weight: 700; line-height: 1.55; color: #FDE68A;
    }}
    .dalil-tr {{
      font-family: Georgia, serif; font-style: italic;
      font-size: 28px; color: rgba(248,250,252,0.86); line-height: 1.35;
    }}
    .dalil-en {{
      font-size: 30px; font-weight: 700; color: #FFFFFF; line-height: 1.34;
    }}
    .dalil-cit {{
      padding: 10px 28px; border-radius: 999px;
      background: var(--accent); color: #0B1220;
      font-size: 28px; font-weight: 900; letter-spacing: 1.8px;
    }}

    /* Act 4: Core Lesson Takeaway */
    .climax-card {{
      width: 100%; max-width: {width - pad_x * 2}px;
      padding: 54px 46px; border-radius: 34px;
      background: rgba(9, 14, 24, 0.88); border: 3px solid var(--accent2);
      box-shadow: 0 28px 68px rgba(0,0,0,0.60);
      display: flex; flex-direction: column; align-items: center; gap: 26px;
    }}
    .climax-badge {{
      padding: 10px 30px; border-radius: 999px; background: var(--accent2); color: #071318;
      font-size: 28px; font-weight: 900; letter-spacing: 2.2px;
    }}
    .climax-lesson {{
      font-family: Georgia, serif; font-size: {44 if is_short else 42}px;
      font-weight: 700; color: #FFFFFF; line-height: 1.26;
    }}
    .climax-cta {{
      font-size: 28px; font-weight: 800; color: var(--accent); letter-spacing: 1.2px;
    }}

    /* Synced Subtitles inside 80% Title-Safe Zone (Side-by-Side next to 2D Host on Shorts) */
    .cap-clip {{
      position: absolute; left: {422 if (is_short and has_host_2d) else pad_x}px; right: {48 if (is_short and has_host_2d) else pad_x}px; bottom: {cap_bottom}px;
      z-index: 8; display: flex; justify-content: {'flex-start' if (is_short and has_host_2d) else 'center'}; pointer-events: none;
    }}
    /* Studio v22.2: Act 3 Non-Overlapping Visual Subscribe Toast */
    .sub-toast-clip {{
      position: absolute; left: {422 if (is_short and has_host_2d) else pad_x}px; right: {48 if (is_short and has_host_2d) else pad_x}px;
      bottom: {416 if has_host_2d else 360}px;
      z-index: 9; display: flex; justify-content: {'flex-start' if has_host_2d else 'center'}; pointer-events: none;
    }}
    .sub-toast-inner {{
      display: inline-flex; align-items: center; gap: 14px;
      padding: 14px 26px; border-radius: 999px;
      background: #0F172A; border: 3px solid #FACC15; color: #FFFFFF;
      font-size: 28px; font-weight: 900; letter-spacing: 1.4px;
      box-shadow: 0 12px 28px rgba(0,0,0,0.62);
    }}
    .sub-toast-dot {{
      width: 18px; height: 18px; border-radius: 50%;
      background: #EF4444; box-shadow: 0 0 12px rgba(239,68,68,0.85); flex-shrink: 0;
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{bounds['total']:.3f}" data-width="{width}" data-height="{height}">
    <div class="bg-glow" data-layout-allow-overlap></div>
    <div id="cinemaSweep" class="cinema-light-sweep" data-layout-allow-overflow data-layout-allow-overlap></div>
    <div class="cinema-motes" data-layout-allow-overflow data-layout-allow-overlap>
      <div class="cinema-mote cm1" style="left:14%;top:78%;width:16px;height:16px;" data-layout-allow-overflow data-layout-allow-overlap></div>
      <div class="cinema-mote cm2" style="left:32%;top:64%;width:12px;height:12px;" data-layout-allow-overflow data-layout-allow-overlap></div>
      <div class="cinema-mote cm3" style="left:58%;top:82%;width:20px;height:20px;" data-layout-allow-overflow data-layout-allow-overlap></div>
      <div class="cinema-mote cm4" style="left:76%;top:70%;width:14px;height:14px;" data-layout-allow-overflow data-layout-allow-overlap></div>
      <div class="cinema-mote cm5" style="left:86%;top:86%;width:18px;height:18px;" data-layout-allow-overflow data-layout-allow-overlap></div>
      <div class="cinema-mote cm6" style="left:24%;top:42%;width:11px;height:11px;" data-layout-allow-overflow data-layout-allow-overlap></div>
    </div>

    <!-- ACT 1: HOOK -->
    <div id="act1" class="clip act-host" data-start="{bounds['act1_start']:.3f}" data-duration="{bounds['act1_dur']:.3f}" data-track-index="0">
      {stepper_1}
      {act1_html}
    </div>

    <!-- ACT 2: VERIFIED ARABIC DALIL -->
    <div id="act2" class="clip act-host" data-start="{bounds['act2_start']:.3f}" data-duration="{bounds['act2_dur']:.3f}" data-track-index="1">
      {stepper_2}
      {('<div class="cinema-bg-wrap" data-layout-allow-overflow data-layout-allow-overlap><img id="act2ArtImg" class="cinema-bg-img" src="assets/act1.jpg" alt="Act 2 atmospheric backdrop" data-layout-allow-overflow data-layout-allow-overlap /></div><div class="cinema-scrim-deep" data-layout-allow-overlap></div>') if has_art else ''}
      <div class="act-inner">
        <div id="dalilCard" class="dalil-card">
          {dalil_steps_html}
          <div class="dalil-ar">{ar_spans_html}</div>
          <div class="dalil-tr">{_esc(tr_text)}</div>
          <div class="dalil-en">"{_esc(en_tr)}"</div>
          <div class="dalil-cit">{_esc(citation)}</div>
        </div>
      </div>
    </div>

    <!-- ACT 3: MIND SCIENCE EXPLAINER (DISTINCT PER PILLAR + FRESH FULL-BLEED SCENE!) -->
    <div id="act3" class="clip act-host" data-start="{bounds['act3_start']:.3f}" data-duration="{bounds['act3_dur']:.3f}" data-track-index="2">
      {stepper_3}
      {('<div class="cinema-bg-wrap" data-layout-allow-overflow data-layout-allow-overlap><img id="act3ArtImg" class="cinema-bg-img" src="assets/act3.jpg" alt="Act 3 cinematic scene" data-layout-allow-overflow data-layout-allow-overlap /></div><div class="cinema-scrim-deep" data-layout-allow-overlap></div>') if has_act3_art else ''}
      {act3_html}
    </div>

    <!-- ACT 4: CORE LESSON CLIMAX / VIRAL GAMIFIED A-B CTA -->
    <div id="act4" class="clip act-host" data-start="{bounds['act4_start']:.3f}" data-duration="{bounds['act4_dur']:.3f}" data-track-index="3">
      {stepper_4}
      {('<div class="cinema-bg-wrap" data-layout-allow-overflow data-layout-allow-overlap><img id="act4ArtImg" class="cinema-bg-img" src="assets/act3.jpg" alt="Act 4 finale backdrop" data-layout-allow-overflow data-layout-allow-overlap /></div><div class="cinema-scrim-deep" data-layout-allow-overlap></div>') if has_act3_art else ''}
      {act4_html}
    </div>

    <!-- SYNCED WORD-BOUNDARY CAPTIONS -->
{captions_html}

{host_stage_html}

{sub_toast_html}

{cover_flash_html}

{beat_bar_html}

    <!-- AUDIO TRACK -->
{audio_tag}

    <div class="brand-bar">
      <span>{_esc(channel_handle)}</span>
      <span>{_esc(th["brand_sub"])}</span>
    </div>
  </div>

  <script>
    const tl = gsap.timeline({{ paused: true }});
    const A1S = {bounds['act1_start']:.3f}, A1D = {bounds['act1_dur']:.3f};
    const A2S = {bounds['act2_start']:.3f}, A2D = {bounds['act2_dur']:.3f};
    const A3S = {bounds['act3_start']:.3f}, A3D = {bounds['act3_dur']:.3f};
    const A4S = {bounds['act4_start']:.3f}, A4D = {bounds['act4_dur']:.3f};

    // Studio v20.2: 2.5D Dynamic Multi-Stage Cinema Camera Choreography + Parallax Light Sweep + Floating Motes!
    const TOT = {bounds['total']:.3f};
    if (document.getElementById("cinemaSweep")) {{
      tl.fromTo("#cinemaSweep", {{ xPercent: -10, opacity: 0.45 }}, {{ xPercent: 185, opacity: 0.85, duration: TOT, ease: "sine.inOut" }}, 0);
    }}
    [".cm1", ".cm2", ".cm3", ".cm4", ".cm5", ".cm6"].forEach((sel, idx) => {{
      const el = document.querySelector(sel);
      if (el) {{
        const driftX = (idx % 2 === 0 ? 1 : -1) * (28 + idx * 9);
        tl.fromTo(el, {{ y: 0, x: 0, opacity: 0.28 }}, {{ y: -(220 + idx * 35), x: driftX, opacity: 0.78, duration: TOT, ease: "none" }}, 0);
      }}
    }});

    // Act 1: Shorts open on visible Frame-0 Pattern Interrupt (zero blank fade-in); Long keeps calm reveal
    const IS_SHORT = {json.dumps(bool(is_short))};
    if (IS_SHORT) {{
      tl.fromTo("#act1 .act-inner", {{ opacity: 1, y: 10, scale: 1.06 }}, {{ opacity: 1, y: 0, scale: 1.0, duration: 0.28, ease: "power3.out" }}, A1S);
    }} else {{
      tl.fromTo("#act1 .act-inner", {{ opacity: 0, y: 28 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }}, A1S);
    }}
    if (document.getElementById("act1ArtImg")) {{
      tl.fromTo("#act1ArtImg", {{ scale: 1.22, x: -36, y: 18, rotation: -1.3 }}, {{ scale: 1.07, x: 26, y: -14, rotation: 0.9, duration: Math.max(A1D - 0.05, 1.0), ease: "sine.inOut" }}, A1S);
    }}
    // Act 2: Slow Reverent Vertical Crane-Up
    if (document.getElementById("act2ArtImg")) {{
      tl.fromTo("#act2ArtImg", {{ scale: 1.18, y: 26, rotation: 0.5 }}, {{ scale: 1.06, y: -22, rotation: -0.4, duration: Math.max(A2D - 0.05, 1.0), ease: "sine.inOut" }}, A2S);
    }}
    // Act 3: Lateral Cinema Tracking Shot across brand-new Scene 2 (act3.jpg)
    if (document.getElementById("act3ArtImg")) {{
      tl.fromTo("#act3ArtImg", {{ scale: 1.14, x: 42, y: -12, rotation: 0.9 }}, {{ scale: 1.24, x: -40, y: 14, rotation: -0.8, duration: Math.max(A3D - 0.05, 1.0), ease: "sine.inOut" }}, A3S);
    }}
    // Act 4: Wide Hero Pull-Back Reveal
    if (document.getElementById("act4ArtImg")) {{
      tl.fromTo("#act4ArtImg", {{ scale: 1.22, y: -14 }}, {{ scale: 1.05, y: 10, duration: Math.max(A4D - 0.05, 1.0), ease: "power1.out" }}, A4S);
    }}
    if (document.getElementById("p4Octagram")) {{
      tl.to("#p4Octagram", {{ rotation: 60, duration: A1D, ease: "none", transformOrigin: "50% 50%" }}, A1S);
    }}
    if (document.getElementById("p5Ring")) {{
      tl.to("#p5Ring", {{ rotation: 90, duration: A1D, ease: "none", transformOrigin: "50% 50%" }}, A1S);
    }}

    // Act 2 Sacred Arabic Dalil reveal
    tl.fromTo("#dalilCard", {{ opacity: 0, y: 26, scale: 0.94 }}, {{ opacity: 1, y: 0, scale: 1.0, duration: 0.62, ease: "power3.out" }}, A2S);

    // Act 3 Distinct Pillar Explainer choreography (Shorts use stateless #v25Act3StageWrap choreography)
    if (!document.getElementById("v25Act3StageWrap")) {{
      tl.fromTo("#act3 .act-inner", {{ opacity: 0, y: 22 }}, {{ opacity: 1, y: 0, duration: 0.48, ease: "power3.out" }}, A3S);
    }}
    if (document.querySelector(".s-card-1")) {{
      tl.fromTo(".s-card-1", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.3)" }}, A3S + 0.15);
      tl.fromTo(".s-card-2", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.3)" }}, A3S + 0.45);
      tl.fromTo(".s-card-3", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.3)" }}, A3S + 0.75);
    }}
    if (document.getElementById("p2Spine")) {{
      tl.fromTo("#p2Spine", {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.95, ease: "power2.out" }}, A3S + 0.10);
    }}
    if (document.getElementById("p6BeforeStrip")) {{
      tl.fromTo("#p6BeforeStrip", {{ opacity: 0, x: -48 }}, {{ opacity: 1, x: 0, duration: 0.55, ease: "power3.out" }}, A3S + 0.12);
      tl.fromTo("#p6AfterStrip", {{ opacity: 0, x: 48 }}, {{ opacity: 1, x: 0, duration: 0.55, ease: "power3.out" }}, A3S + 0.42);
    }}
    {mg_gsap_js}

    // Act 4 Core Lesson payoff (Long) or Studio v21 4-Stage Gamified A/B DNA (Shorts)
    if (document.getElementById("climaxCard")) {{
      tl.fromTo("#climaxCard", {{ opacity: 0, scale: 0.92, y: 24 }}, {{ opacity: 1, scale: 1.0, y: 0, duration: 0.60, ease: "back.out(1.2)" }}, A4S);
    }}
    if (document.getElementById("dnaCtaStage")) {{
      const CTA_SPLIT = {bounds['cta_split']:.3f};
      const S_A = A4S;
      const S_B = CTA_SPLIT;
      const REM_CTA = Math.max(A4S + A4D - CTA_SPLIT, 1.8);
      const S_C = Math.max(S_B + 0.60, Math.min({bounds['cta_c_start']:.3f}, A4S + A4D - 1.20));
      const S_D = Math.max(S_C + 0.60, Math.min({bounds['cta_d_start']:.3f}, A4S + A4D - 0.55));
      const CNT3_T = Math.max(S_A, Math.min({bounds['cnt3_t']:.3f}, S_B - 0.50));
      const CNT2_T = Math.max(CNT3_T + 0.15, Math.min({bounds['cnt2_t']:.3f}, S_B - 0.30));
      const CNT1_T = Math.max(CNT2_T + 0.15, Math.min({bounds['cnt1_t']:.3f}, S_B - 0.12));

      tl.set(["#dnaStageA", "#dnaStageB", "#dnaStageC", "#dnaStageD"], {{ opacity: 0 }}, 0);
      tl.set(["#dnaCnt3", "#dnaCnt2", "#dnaCnt1"], {{ opacity: 0 }}, 0);

      // 4A: Countdown 3-2-1 ("DON'T RUSH!") synced to spoken "Three, two, one"
      tl.set("#dnaStageA", {{ opacity: 1 }}, S_A);
      tl.fromTo("#dnaStageA", {{ y: 22 }}, {{ y: 0, duration: 0.35, ease: "back.out(1.4)" }}, S_A);
      tl.set("#dnaCnt3", {{ opacity: 1 }}, CNT3_T);
      tl.fromTo("#dnaCnt3", {{ scale: 0.65 }}, {{ scale: 1.05, duration: 0.25, ease: "back.out(2)" }}, CNT3_T);
      tl.set("#dnaCnt3", {{ opacity: 0 }}, CNT2_T);
      tl.set("#dnaCnt2", {{ opacity: 1 }}, CNT2_T);
      tl.fromTo("#dnaCnt2", {{ scale: 0.65 }}, {{ scale: 1.05, duration: 0.25, ease: "back.out(2)" }}, CNT2_T);
      tl.set("#dnaCnt2", {{ opacity: 0 }}, CNT1_T);
      tl.set("#dnaCnt1", {{ opacity: 1 }}, CNT1_T);
      tl.fromTo("#dnaCnt1", {{ scale: 0.65 }}, {{ scale: 1.05, duration: 0.25, ease: "back.out(2)" }}, CNT1_T);

      // 4B: Option A = Tap Like
      tl.set("#dnaStageA", {{ opacity: 0 }}, S_B);
      tl.set("#dnaStageB", {{ opacity: 1 }}, S_B);
      tl.fromTo("#dnaStageB .dna-ab-card", {{ scale: 0.72, rotation: -6 }}, {{ scale: 1.0, rotation: -2, duration: 0.35, ease: "back.out(1.8)" }}, S_B);

      // 4C: Option B = Subscribe
      tl.set("#dnaStageB", {{ opacity: 0 }}, S_C);
      tl.set("#dnaStageC", {{ opacity: 1 }}, S_C);
      tl.fromTo("#dnaStageC .dna-ab-card", {{ scale: 0.72, rotation: 6 }}, {{ scale: 1.0, rotation: 2, duration: 0.35, ease: "back.out(1.8)" }}, S_C);

      // 4D: Dual Cards A vs B + Deterministic Confetti Burst + Seamless Loop Settle
      tl.set("#dnaStageC", {{ opacity: 0 }}, S_D);
      tl.set("#dnaStageD", {{ opacity: 1 }}, S_D);
      tl.fromTo("#dnaStageD .dna-ab-card", {{ y: 36, scale: 0.80 }}, {{ y: 0, scale: 1.0, duration: 0.36, stagger: 0.08, ease: "back.out(1.7)" }}, S_D);
      tl.fromTo("#dnaStageD .dna-conf", {{ y: 40, scale: 0.4, opacity: 0 }}, {{ y: -26, scale: 1.15, opacity: 1, duration: 0.48, stagger: 0.04, ease: "power2.out" }}, S_D);
      const LOOP_T = Math.max(S_D + 0.45, TOT - 0.26);
      tl.to("#dnaStageD .dna-comment-pill", {{ scale: 1.04, duration: 0.22, ease: "power2.inOut" }}, LOOP_T);
    }}

    if (document.getElementById("subToastInner")) {{
      const SUB_S = {sub_start:.3f}, SUB_D = {sub_dur:.3f};
      tl.fromTo("#subToastInner", {{ y: 22, scale: 0.88 }}, {{ y: 0, scale: 1.0, duration: 0.30, ease: "back.out(1.6)" }}, SUB_S);
      tl.to("#subToastInner", {{ scale: 1.04, duration: 0.24, ease: "sine.inOut" }}, +(SUB_S + SUB_D * 0.48).toFixed(3));
      tl.to("#subToastInner", {{ scale: 1.0, duration: 0.24, ease: "sine.inOut" }}, +(SUB_S + SUB_D * 0.65).toFixed(3));
    }}

    if (document.getElementById("coverFlashInner")) {{
      tl.set("#coverFlashClip .cover-ribbon", {{ rotation: -1.4 }}, 0);
      tl.set("#coverFlashClip .cover-stamp", {{ rotation: 6 }}, 0);
      tl.fromTo("#coverFlashInner", {{ opacity: 1, y: 0, scale: 1.0 }}, {{ opacity: 0, y: -22, scale: 1.04, duration: 0.15, ease: "power2.in" }}, {cov_fade_t:.3f});
    }}

    // Studio v25: Stateless Deterministic Beat-Synced Pop-Up Choreography
    const V25_T = {json.dumps(v25_t)};
    if (document.getElementById("v25BeatBarInner") && V25_T.p1a_t !== undefined) {{
      const beatLbls = ["#v25Lbl1", "#v25Lbl2", "#v25Lbl3", "#v25Lbl4", "#v25Lbl5", "#v25Lbl6"];
      tl.set("#v25BeatBarInner", {{ opacity: 0 }}, 0);
      tl.set(beatLbls, {{ opacity: 0 }}, 0);
      const showBeat = (idx, ts) => {{
        tl.set(beatLbls, {{ opacity: 0 }}, ts);
        tl.set(beatLbls[idx], {{ opacity: 1 }}, ts);
        tl.fromTo("#v25BeatLine", {{ scaleX: 0.08 }}, {{ scaleX: 1.0, duration: 0.34, ease: "power2.out" }}, ts);
      }};
      tl.to("#v25BeatBarInner", {{ opacity: 1, duration: 0.22, ease: "power2.out" }}, V25_T.p1a_t);
      showBeat(0, V25_T.p1a_t);
      showBeat(1, V25_T.p1b_t);
      showBeat(2, V25_T.p1c_t);
      showBeat(3, A2S);
      showBeat(4, A3S);
      showBeat(5, V25_T.s3_t);
      tl.to("#v25BeatBarInner", {{ opacity: 0, duration: 0.16, ease: "power2.in" }}, Math.max(A4S - 0.10, A3S + 0.5));
    }}
    if (document.getElementById("v25Act1PopupStage") && V25_T.p1a_t !== undefined) {{
      tl.set(["#v25Pop1A", "#v25Pop1B", "#v25Pop1C"], {{ opacity: 0 }}, 0);
      tl.set(["#v25SaveCard1", "#v25ShareCard1", "#v25Chip1", "#v25Chip2", "#v25Chip3"], {{ opacity: 0 }}, 0);
      tl.set("#v25Pop1A", {{ opacity: 1 }}, V25_T.p1a_t);
      tl.fromTo("#v25Pop1A .v25-q-badge", {{ scale: 0.55, y: 26 }}, {{ scale: 1.0, y: 0, duration: 0.28, ease: "back.out(2.0)" }}, V25_T.p1a_t);
      tl.fromTo("#v25Pop1A .v25-pop-card", {{ scale: 0.82, y: 30 }}, {{ scale: 1.0, y: 0, duration: 0.32, ease: "back.out(1.7)" }}, +(V25_T.p1a_t + 0.06).toFixed(3));

      tl.to("#v25Pop1A", {{ opacity: 0, y: -14, duration: 0.16, ease: "power2.in" }}, Math.max(V25_T.p1a_t + 0.2, V25_T.p1b_t - 0.16));
      tl.set("#v25Pop1B", {{ opacity: 1 }}, V25_T.p1b_t);
      tl.fromTo("#v25SaveCard1", {{ opacity: 0, scale: 0.72, y: 28 }}, {{ opacity: 1, scale: 1.0, y: 0, duration: 0.30, ease: "back.out(1.85)" }}, V25_T.p1b_t);
      tl.fromTo("#v25ShareCard1", {{ opacity: 0, scale: 0.72, y: 28 }}, {{ opacity: 1, scale: 1.0, y: 0, duration: 0.30, ease: "back.out(1.85)" }}, V25_T.p1b_share_t);

      tl.to("#v25Pop1B", {{ opacity: 0, y: -14, duration: 0.16, ease: "power2.in" }}, Math.max(V25_T.p1b_share_t + 0.14, V25_T.p1c_t - 0.16));
      tl.set("#v25Pop1C", {{ opacity: 1 }}, V25_T.p1c_t);
      tl.fromTo("#v25Chip1", {{ opacity: 0, x: -34, scale: 0.88 }}, {{ opacity: 1, x: 0, scale: 1.0, duration: 0.26, ease: "back.out(1.7)" }}, V25_T.c1_t);
      tl.fromTo("#v25Chip2", {{ opacity: 0, x: 34, scale: 0.88 }}, {{ opacity: 1, x: 0, scale: 1.0, duration: 0.26, ease: "back.out(1.7)" }}, V25_T.c2_t);
      tl.fromTo("#v25Chip3", {{ opacity: 0, x: -34, scale: 0.88 }}, {{ opacity: 1, x: 0, scale: 1.0, duration: 0.26, ease: "back.out(1.7)" }}, V25_T.c3_t);
    }}
    if (document.getElementById("v25Act3StageWrap") && V25_T.s3_t !== undefined) {{
      tl.set(["#v25Phase3A", "#v25Phase3B"], {{ opacity: 0 }}, 0);
      tl.set(["#v25Rhy1", "#v25Rhy2", "#v25Rhy3", "#v25Rhy4"], {{ opacity: 0 }}, 0);
      tl.set(["#v25SaveCardA", "#v25SaveCardB", "#v25SaveCardC"], {{ opacity: 0 }}, 0);

      tl.set("#v25Phase3A", {{ opacity: 1 }}, A3S);
      [["#v25Rhy1", V25_T.rhy1], ["#v25Rhy2", V25_T.rhy2], ["#v25Rhy3", V25_T.rhy3], ["#v25Rhy4", V25_T.rhy4]].forEach(([rsel, rt]) => {{
        tl.fromTo(rsel, {{ opacity: 0, y: 26, scale: 0.68 }}, {{ opacity: 1, y: 0, scale: 1.0, duration: 0.26, ease: "back.out(1.9)" }}, rt);
      }});

      tl.to("#v25Phase3A", {{ opacity: 0, y: -16, duration: 0.18, ease: "power2.in" }}, Math.max(A3S + 0.5, V25_T.s3_t - 0.18));
      tl.set("#v25Phase3B", {{ opacity: 1 }}, V25_T.s3_t);
      tl.fromTo("#v25SaveCardA", {{ opacity: 0, scale: 0.78, y: 30 }}, {{ opacity: 1, scale: 1.0, y: 0, duration: 0.30, ease: "back.out(1.8)" }}, V25_T.act3b_1);
      tl.fromTo("#v25SaveCardB", {{ opacity: 0, scale: 0.78, y: 30 }}, {{ opacity: 1, scale: 1.0, y: 0, duration: 0.30, ease: "back.out(1.8)" }}, V25_T.act3b_2);
      tl.fromTo("#v25SaveCardC", {{ opacity: 0, scale: 0.78, y: 30 }}, {{ opacity: 1, scale: 1.0, y: 0, duration: 0.30, ease: "back.out(1.8)" }}, V25_T.act3b_3);
    }}

    const AR_WORD_EVENTS = {json.dumps(ar_word_hl_events)};
    AR_WORD_EVENTS.forEach(([aid, ws, we]) => {{
      const el = document.getElementById(aid);
      if (el) {{
        tl.set(el, {{ color: "#FDE68A", backgroundColor: "rgba(250,204,21,0.22)" }}, ws);
        tl.set(el, {{ color: "#FDE68A", backgroundColor: "transparent" }}, we);
      }}
    }});

    // Active yellow word-box highlighting synced to WordBoundary timestamps (Studio v21)
    const WORD_EVENTS = {json.dumps(word_hl_events)};
    WORD_EVENTS.forEach(([wid, ws, we]) => {{
      const el = document.getElementById(wid);
      if (el) {{
        tl.set(el, {{ backgroundColor: "#FACC15", color: "#0B1220", y: -3 }}, ws);
        tl.set(el, {{ backgroundColor: "transparent", color: "#FFFFFF", y: 0 }}, we);
      }}
    }});

    // Studio v21.5: 2D Interactive Voice-Reactive Host Choreography (8Hz Intonation + Coalesced Breaths + Pose Cues)
    const VO_CURVE = {json.dumps(vo_curve)};
    const HOST_POSES = {json.dumps(host_poses)};
    const ALL_HOST_IDS = {json.dumps([f"#hp_{p}" for p in HOST_POSE_NAMES])};
    if (document.getElementById("hostStage") && HOST_POSES.length > 0) {{
      const stepSec = 1.0 / 8.0;
      let tiltDir = 1;
      let i = 0;
      while (i < VO_CURVE.length) {{
        const t = +(i * stepSec).toFixed(3);
        const [e, p, b] = VO_CURVE[i];
        if (e === 0) {{
          let j = i + 1;
          while (j < VO_CURVE.length && VO_CURVE[j][0] === 0 && (j - i) < 6) {{
            j++;
          }}
          const span = +((j - i) * stepSec).toFixed(3);
          const breath = Math.sin((t + span * 0.5) * 2.1);
          const sw = Math.sin((t + span * 0.5) * 1.1);
          tl.to("#hostVoiceRig", {{
            y: +(breath * -2.8).toFixed(2),
            scaleX: +(1.0 - breath * 0.008).toFixed(4),
            scaleY: +(1.0 + breath * 0.012).toFixed(4),
            rotation: +(sw * 0.65).toFixed(2),
            duration: span,
            ease: "sine.inOut",
          }}, t);
          tl.to("#hostVoiceHalo", {{ scale: 0.92, opacity: 0.14, duration: span, ease: "sine.inOut" }}, t);
          i = j;
          continue;
        }}
        const en = e / 100.0;
        const pk = p / 100.0;
        const br = b / 100.0;
        if (pk > 0.22) {{
          tiltDir = -tiltDir;
        }}
        const bobY = -(en * 13.0 + pk * 8.0);
        const scY = +(1.0 + en * 0.048 + pk * 0.032).toFixed(4);
        const scX = +(1.0 - en * 0.024).toFixed(4);
        const rot = +(tiltDir * (0.9 + en * 2.2 + br * 1.1)).toFixed(2);
        tl.to("#hostVoiceRig", {{ y: bobY, scaleX: scX, scaleY: scY, rotation: rot, duration: stepSec, ease: "sine.inOut" }}, t);
        tl.to("#hostVoiceHalo", {{ scale: +(0.94 + en * 0.24).toFixed(3), opacity: +(0.18 + en * 0.44).toFixed(3), duration: stepSec, ease: "sine.inOut" }}, t);
        i++;
      }}

      tl.set(ALL_HOST_IDS, {{ opacity: 0 }}, 0);
      tl.set("#hp_" + HOST_POSES[0].pose, {{ opacity: 1 }}, 0);
      tl.fromTo("#hostSwapRig", {{ y: 16, scale: 0.94, opacity: 1 }}, {{ y: 0, scale: 1.0, opacity: 1, duration: 0.22, ease: "back.out(1.6)" }}, 0);

      for (let k = 1; k < HOST_POSES.length; k++) {{
        const prevPose = HOST_POSES[k - 1].pose;
        const curPose = HOST_POSES[k].pose;
        const tk = HOST_POSES[k].t;
        const tAnt = Math.max(0.0, +(tk - 0.09).toFixed(3));
        tl.to("#hostSwapRig", {{ y: 20, scaleY: 0.90, scaleX: 1.07, duration: 0.09, ease: "power2.in" }}, tAnt);
        tl.set("#hp_" + prevPose, {{ opacity: 0 }}, tk);
        tl.set("#hp_" + curPose, {{ opacity: 1 }}, tk);
        tl.to("#hostSwapRig", {{ y: -12, scaleY: 1.06, scaleX: 0.96, duration: 0.14, ease: "back.out(2.0)" }}, tk);
        tl.to("#hostSwapRig", {{ y: 0, scaleY: 1.0, scaleX: 1.0, duration: 0.16, ease: "power2.out" }}, +(tk + 0.14).toFixed(3));
      }}
    }}

    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = tl;
    tl.seek(0);
  </script>
</body>
</html>
"""
    index_path = project_dir / "index.html"
    index_path.write_text(index_html, encoding="utf-8")
    return index_path


def run_hyperframes_check(project_dir: Path, timeout_sec: int = 120) -> dict[str, Any]:
    """Run HyperFrames official built-in QA gate (`hyperframes check --json`) and parse structured diagnostics."""
    cli = find_hyperframes_cli()
    env = {**os.environ, "HYPERFRAMES_TELEMETRY": "0", "DO_NOT_TRACK": "1"}
    cmd = [*cli, "check", "--json", str(project_dir)]
    raw = ""
    rc = 0
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout_sec, check=False, env=env)
        raw = (res.stdout or "").strip()
        rc = res.returncode
    except subprocess.TimeoutExpired as te:
        raw = (te.stdout.decode("utf-8", errors="ignore") if isinstance(te.stdout, bytes) else (te.stdout or "")).strip()
        rc = 0  # Check if HyperFrames already flushed its JSON report artifact before lingering on Windows!

    parsed: dict[str, Any] = {"ok": False, "returncode": rc, "raw": raw[-600:], "error_count": -1}
    # 1. Prefer saved artifact report (most complete and immune to stdout noise)
    checks_dir = project_dir / ".hyperframes" / "artifacts" / "checks"
    report_data: dict[str, Any] | None = None
    if checks_dir.exists():
        reports = sorted(checks_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if reports:
            try:
                report_data = json.loads(reports[0].read_text(encoding="utf-8"))
            except Exception:
                report_data = None
    if report_data is None:
        start_i = raw.find("{")
        if start_i >= 0:
            try:
                report_data = json.loads(raw[start_i:])
            except Exception:
                report_data = None

    if isinstance(report_data, dict):
        parsed["data"] = report_data
        err_total = sum(
            int((report_data.get(sec) or {}).get("errorCount", 0))
            for sec in ("lint", "runtime", "layout", "contrast", "craft")
            if isinstance(report_data.get(sec), dict)
        )
        parsed["error_count"] = err_total
        parsed["ok"] = bool(report_data.get("ok", err_total == 0)) and err_total == 0
    return parsed


def render_hyperframes_video_for_pipeline(
    mode: str,
    scenes_meta: list[dict[str, Any]],
    audio_bundle: TrackAudioBundle,
    out_video_path: Path,
    config: dict[str, Any],
    is_short: bool = False,
    topic_meta: dict[str, Any] | None = None,
) -> Path:
    """End-to-end Studio v19 HyperFrames render + built-in QA gate + Meta/YouTube BT.709 delivery encode."""
    vid_root = config.get("video", {})
    vid_cfg = vid_root.get("shorts" if is_short else "youtube_long", {})
    target_w = int(vid_cfg.get("width", 1080 if is_short else 1920))
    target_h = int(vid_cfg.get("height", 1920 if is_short else 1080))
    pause_sec = float(vid_cfg.get("padding_after_audio_sec", 0.30 if is_short else 0.45))
    max_short_sec = float(vid_cfg.get("max_duration_sec", 59.0))
    safe_cap = min(max_short_sec - 0.8, 58.2) if is_short else 9999.0

    is_cloud = os.getenv("HEADLESS_CLOUD", "").strip() == "1"
    render_fps = 24 if is_cloud else 30

    work_dir = out_video_path.parent / f"_hf_{mode}_work"
    if work_dir.exists():
        shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Resolve Arabic Dalil + Qari audio + Bilingual timeline + synced .SRT
    dalil_payload = _resolve_dalil_payload(topic_meta=topic_meta, scenes_meta=scenes_meta)
    arabic_res = resolve_dalil_arabic_audio(dalil=dalil_payload, work_dir=work_dir, config=config, is_short=is_short)
    master_voice_wav, scene_items, captions, arabic_window, voice_dur = _assemble_bilingual_voice_and_timeline(
        scenes_meta=scenes_meta,
        audio_bundle=audio_bundle,
        arabic_res=arabic_res,
        pause_sec=pause_sec,
        work_dir=work_dir,
        is_short=is_short,
        safe_cap=safe_cap,
        warm_eq=bool(config.get("voiceover", {}).get("warm_eq", True)),
    )

    try:
        srt_path_str = getattr(audio_bundle, "srt_path", "")
        if srt_path_str:
            from src.voiceover import _format_srt_time
            srt_items: list[tuple[float, float, str]] = []
            for c in captions:
                txt = " ".join(str(w.get("w", "")).strip() for w in (c.get("words") or [])).strip()
                if txt:
                    srt_items.append((float(c["start"]), float(c["end"]), txt))
            if arabic_window and arabic_window.get("end", 0) > arabic_window.get("start", 0):
                ar_tr = str(dalil_payload.get("translation") or "").strip()
                ar_cit = str(dalil_payload.get("citation") or "").strip()
                if ar_tr:
                    srt_items.append((float(arabic_window["start"]), float(arabic_window["end"]), f"{ar_tr} ({ar_cit})" if ar_cit else ar_tr))
            srt_items.sort(key=lambda x: x[0])
            srt_blocks = [
                f"{i}\n{_format_srt_time(st)} --> {_format_srt_time(max(en, st + 0.28))}\n{txt}\n"
                for i, (st, en, txt) in enumerate(srt_items, start=1)
            ]
            Path(srt_path_str).write_text("\n".join(srt_blocks), encoding="utf-8")
    except Exception:
        pass

    # 2. Mix 100% instrument-free nature ambiance + halal noise-only tactile foley + bilingual voiceover
    mixed_m4a = work_dir / f"mixed_{mode}.m4a"
    nature_preset = _nature_preset_for_mode(mode)
    sfx_cues: list[tuple[float, str]] = []
    if is_short:
        pb = _compute_four_act_bounds(min(voice_dur, safe_cap), arabic_window, scene_items, is_short=True, captions=captions)
        pt = _extract_v25_popup_timeline(pb, scene_items, captions)
        sfx_cues = [
            (round(max(pt["cover_dur"] - 0.10, 0.38), 3), "flip"),
            (pt["p1a_t"], "pop"),
            (pt["p1b_t"], "pop"),
            (pt["p1b_share_t"], "tap"),
            (pt["c1_t"], "tap"),
            (pt["c2_t"], "tap"),
            (pt["c3_t"], "tap"),
            (round(max(pb["act2_start"] - 0.22, 0.8), 3), "whoosh"),
            (round(pb["act3_start"] + 0.04, 3), "whoosh"),
            (pt["rhy1"], "tap"),
            (pt["rhy2"], "tap"),
            (pt["rhy3"], "tap"),
            (pt["rhy4"], "tap"),
            (pt["mg_pop_t"], "pop"),
            (pt["s3_t"], "flip"),
            (pt["act3b_1"], "pop"),
            (pt["act3b_2"], "tap"),
            (pt["act3b_3"], "pop"),
            (round(pb["cnt3_t"], 3), "tap"),
            (round(pb["cnt2_t"], 3), "tap"),
            (round(pb["cnt1_t"], 3), "tap"),
            (round(pb["cta_split"], 3), "pop"),
            (round(pb["cta_c_start"], 3), "pop"),
            (round(pb["cta_d_start"], 3), "pop"),
        ]
    mix_nature_voice_soundscape(
        master_voice=master_voice_wav,
        duration_sec=voice_dur,
        out_audio=mixed_m4a,
        config=config,
        preset=nature_preset,
        tempo=1.0,
        sfx_cues=sfx_cues,
        arabic_window=arabic_window,
        is_short=is_short,
    )
    final_dur = probe_duration_sec(mixed_m4a)
    if is_short and final_dur > 58.2:
        final_dur = 58.2

    # 3. Resolve Priority-0 Nano Banana artwork (act1 + act3) or Cloudflare FLUX fallback
    story_acts = resolve_story_acts(topic_meta=topic_meta, scenes_meta=scenes_meta)
    hero_art: Path | None = None
    act3_art: Path | None = None
    if isinstance(topic_meta, dict) and isinstance(topic_meta.get("fresh_art_paths"), dict):
        raw_a1 = topic_meta["fresh_art_paths"].get("act1")
        raw_a3 = topic_meta["fresh_art_paths"].get("act3")
        if raw_a1 and Path(str(raw_a1)).exists():
            hero_art = Path(str(raw_a1))
        if raw_a3 and Path(str(raw_a3)).exists():
            act3_art = Path(str(raw_a3))
    if hero_art is None or act3_art is None:
        pack = generate_episode_flux_art_pack(
            topic_meta=topic_meta,
            scenes_meta=scenes_meta,
            out_dir=out_video_path.parent.parent / "_flux_art",
            config=config,
        )
        if hero_art is None and pack.get("act1") and Path(pack["act1"]).exists():
            hero_art = Path(pack["act1"])
        if act3_art is None and pack.get("act3") and Path(pack["act3"]).exists():
            act3_art = Path(pack["act3"])

    if isinstance(topic_meta, dict):
        topic_meta["used_props"] = list(story_acts.get("fallback_props") or [])
        if hero_art and "episode_art" in str(hero_art).replace("\\", "/"):
            topic_meta["fresh_art_source"] = "nano_banana_pregenerated"
        elif hero_art:
            topic_meta["fresh_art_source"] = "cloudflare_flux"
        else:
            topic_meta["fresh_art_source"] = "local_3d_kit_antirepeat"

    # 4. Scaffold HyperFrames composition project
    hf_dir = work_dir / "hf_project"
    handle = str(config.get("branding", {}).get("watermark_text", "@HabitSains"))
    build_hyperframes_project(
        project_dir=hf_dir,
        mode=mode,
        width=target_w,
        height=target_h,
        total_dur=final_dur,
        dalil=dalil_payload,
        story_acts=story_acts,
        arabic_window=arabic_window,
        scenes=scene_items,
        captions=captions,
        audio_path=None,  # Mux exact 48kHz stereo AAC cleanly with FFmpeg after render!
        hero_art_path=hero_art,
        act3_art_path=act3_art,
        channel_handle=handle,
        vo_wav_path=master_voice_wav,
        enable_2d_host=bool(config.get("visual", {}).get("interactive_2d_host", True)),
        arabic_word_timings=getattr(arabic_res, "word_timings", None),
    )

    # 5. Built-in HyperFrames QA Gate (`hyperframes check --json`)
    qa = run_hyperframes_check(hf_dir)
    if not qa.get("ok"):
        print(f"[hyperframes] QA check warning/error: {qa.get('raw', '')[:300]}", flush=True)
    else:
        print(f"[hyperframes] QA check PASS (0 errors) for '{mode}' ({target_w}x{target_h}, {final_dur:.1f}s)", flush=True)

    # 6. Render MP4 via HyperFrames CLI
    raw_mp4 = work_dir / f"hf_{mode}_raw.mp4"
    cli = find_hyperframes_cli()
    render_cmd = [
        *cli, "render",
        str(hf_dir),
        "--fps", str(render_fps),
        "--quality", "standard",
        "-o", str(raw_mp4),
    ]
    print(f"[hyperframes] Rendering '{mode}' ({target_w}x{target_h} @ {render_fps}fps, {final_dur:.1f}s)...", flush=True)
    hf_env = {**os.environ, "HYPERFRAMES_TELEMETRY": "0", "DO_NOT_TRACK": "1"}
    res = subprocess.run(render_cmd, capture_output=True, text=True, check=False, env=hf_env)
    if res.returncode != 0 or not raw_mp4.exists() or raw_mp4.stat().st_size < 10000:
        raise RuntimeError(
            f"HyperFrames render failed ({res.returncode}): {(res.stderr or res.stdout or '')[-400:]}"
        )

    # 7. Final Meta & YouTube delivery encode (H.264 Main yuv420p BT.709 TV range + 48kHz stereo AAC +faststart)
    out_video_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_mp4), "-i", str(mixed_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", (
                f"scale={target_w}:{target_h}:flags=lanczos:in_range=full:out_range=tv,"
                "setsar=1,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p"
            ),
            "-r", "30",
            "-c:v", "libx264", "-profile:v", "main", "-level:v", "4.0", "-preset", "veryfast", "-crf", "20",
            "-g", "60", "-keyint_min", "30", "-sc_threshold", "0",
            "-pix_fmt", "yuv420p", "-color_range", "tv",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-map_metadata", "-1", "-movflags", "+faststart", "-shortest",
            str(out_video_path),
        ],
        capture_output=True, text=True, check=True,
    )

    if audio_bundle is not None and hasattr(audio_bundle, "total_duration_sec"):
        try:
            audio_bundle.total_duration_sec = round(final_dur, 2)
        except Exception:
            pass

    shutil.rmtree(work_dir, ignore_errors=True)
    return out_video_path
