"""Studio v21.5 — Voice-Intonation Curve & Script-Matched 2D Host Timeline."""

from __future__ import annotations

import math
import struct
import wave
from pathlib import Path
from typing import Any

HOST_POSE_NAMES: tuple[str, ...] = (
    "pose_hook",
    "pose_reflect",
    "pose_explain",
    "pose_aha",
    "pose_countdown",
    "pose_like_a",
    "pose_subscribe_b",
    "pose_choose_ab",
)

_QUESTION_CUES = ("why", "ever", "wonder", "how", "what if", "have you", "did you", "?")
_EXPLAIN_CUES = ("science", "brain", "nervous", "cortisol", "amygdala", "prefrontal", "why", "how", "because", "research", "study")
_HOOK_CUES = ("angry", "anger", "overthinking", "stop", "warning", "trap", "spiral", "burnout", "stress", "rush")
_REFLECT_CUES = ("dua", "prayer", "salah", "sujood", "heart", "allah", "shukr", "grateful", "quran", "ayah", "hadith", "sunnah")
_AHA_CUES = ("calm", "reset", "peace", "shift", "bloom", "clear", "focus", "heals", "relief", "works", "secret", "barakah", "quiet", "power", "instant")


def _caption_text(cap: dict[str, Any]) -> str:
    words = [str(w.get("w", "")).strip() for w in (cap.get("words") or []) if str(w.get("w", "")).strip()]
    if words:
        return " ".join(words)
    return str(cap.get("text") or "").strip()


def _in_window(t: float, window: dict[str, Any] | None, pad: float = 0.1) -> bool:
    if not isinstance(window, dict):
        return False
    st = float(window.get("start", 0.0) or 0.0)
    en = float(window.get("end", 0.0) or 0.0)
    return en > st and (st - pad) <= t <= (en + pad)


def _classify_act3_pose(text: str, default_pose: str = "pose_explain") -> str:
    low = f" {text.lower()} "
    if any(k in low for k in _EXPLAIN_CUES):
        return "pose_explain"
    if any(k in low for k in _HOOK_CUES):
        return "pose_hook"
    if any(k in low for k in _AHA_CUES):
        return "pose_aha"
    if any(k in low for k in _REFLECT_CUES):
        return "pose_reflect"
    return default_pose


def _extract_from_pcm_wav(
    wav_path: Path,
    steps: int,
    step_sec: float,
    arabic_window: dict[str, Any] | None,
) -> list[list[int]] | None:
    try:
        with wave.open(str(wav_path), "rb") as wf:
            nch = wf.getnchannels()
            sw = wf.getsampwidth()
            sr = wf.getframerate()
            nframes = wf.getnframes()
            if sr <= 0 or nframes <= 0 or sw not in (1, 2):
                return None
            raw = wf.readframes(nframes)
    except Exception:
        return None

    total_samples = len(raw) // (max(nch, 1) * sw)
    if total_samples <= 0:
        return None

    if sw == 2:
        fmt = f"<{total_samples * nch}h"
        vals = struct.unpack(fmt, raw[: total_samples * nch * 2])
        mono = (
            [vals[i] for i in range(0, len(vals), nch)]
            if nch == 1
            else [sum(vals[i : i + nch]) / nch for i in range(0, len(vals), nch)]
        )
        norm_scale = 32768.0
    else:
        vals = struct.unpack(f"{total_samples * nch}B", raw[: total_samples * nch])
        mono = [((vals[i] - 128) if nch == 1 else (sum(vals[i : i + nch]) / nch - 128)) for i in range(0, len(vals), nch)]
        norm_scale = 128.0

    win_len = max(1, int(sr * step_sec))
    raw_rms: list[float] = []
    raw_zcr: list[float] = []

    for idx in range(steps):
        t_mid = (idx + 0.5) * step_sec
        if _in_window(t_mid, arabic_window, pad=0.10):
            raw_rms.append(0.0)
            raw_zcr.append(0.0)
            continue
        s0 = min(int(idx * step_sec * sr), total_samples - 1)
        s1 = min(max(s0 + win_len, s0 + 1), total_samples)
        chunk = mono[s0:s1]
        n = len(chunk)
        if n <= 0:
            raw_rms.append(0.0)
            raw_zcr.append(0.0)
            continue
        sq = 0.0
        zc = 0
        prev_s = chunk[0]
        for v in chunk:
            nv = v / norm_scale
            sq += nv * nv
            if (prev_s >= 0 > v) or (prev_s < 0 <= v):
                zc += 1
            prev_s = v
        rms = math.sqrt(sq / n)
        zcr = zc / max(n - 1, 1)
        raw_rms.append(rms)
        raw_zcr.append(zcr)

    non_zero = sorted(r for r in raw_rms if r > 1e-4)
    p95 = non_zero[min(len(non_zero) - 1, int(len(non_zero) * 0.95))] if non_zero else 1.0
    p95 = max(p95, 1e-4)

    curve: list[list[int]] = []
    prev_e = 0.0
    for idx in range(steps):
        if _in_window((idx + 0.5) * step_sec, arabic_window, pad=0.10):
            curve.append([0, 0, 0])
            prev_e = 0.0
            continue
        e_norm = min(1.0, raw_rms[idx] / p95)
        # Gate soft ambient floor (< 6% of speech p95 stays calm)
        if e_norm < 0.06:
            e_norm = 0.0
        e_int = int(round(e_norm * 100))
        onset = max(0.0, e_norm - prev_e)
        p_int = int(round(min(1.0, onset * 2.4) * 100))
        # Spoken fricatives/plosive intonation brightness roughly 0.02..0.28 ZCR
        b_norm = 0.0 if e_int == 0 else min(1.0, max(0.0, (raw_zcr[idx] - 0.015) / 0.22))
        b_int = int(round(b_norm * 100))
        curve.append([e_int, p_int, b_int])
        prev_e = e_norm
    return curve


def _extract_from_captions(
    captions: list[dict[str, Any]] | None,
    steps: int,
    step_sec: float,
    arabic_window: dict[str, Any] | None,
) -> list[list[int]]:
    intervals: list[tuple[float, float, int]] = []
    for cap in (captions or []):
        words = cap.get("words") or []
        if words:
            st_c = float(cap.get("start", 0.0) or 0.0)
            en_c = float(cap.get("end", st_c + 0.4) or (st_c + 0.4))
            slot = max(en_c - st_c, 0.2) / max(len(words), 1)
            for wi, w in enumerate(words):
                ws = float(w.get("s", st_c + wi * slot))
                we = float(w.get("e", ws + slot))
                w_txt = str(w.get("w", "")).strip()
                if we > ws and w_txt:
                    intervals.append((ws, we, len(w_txt)))
        else:
            st_c = float(cap.get("start", 0.0) or 0.0)
            en_c = float(cap.get("end", st_c + 0.5) or (st_c + 0.5))
            if en_c > st_c:
                intervals.append((st_c, en_c, 5))

    curve: list[list[int]] = []
    prev_e = 0.0
    for idx in range(steps):
        t_mid = (idx + 0.5) * step_sec
        if _in_window(t_mid, arabic_window, pad=0.10):
            curve.append([0, 0, 0])
            prev_e = 0.0
            continue
        e_norm = 0.0
        b_norm = 0.0
        for ws, we, wlen in intervals:
            if ws <= t_mid <= we:
                ph = (t_mid - ws) / max(we - ws, 0.06)
                e_norm = 0.38 + 0.60 * math.sin(math.pi * min(max(ph, 0.0), 1.0))
                b_norm = min(1.0, 0.35 + (wlen % 5) * 0.14)
                break
        e_int = int(round(min(1.0, e_norm) * 100))
        p_int = int(round(min(1.0, max(0.0, e_norm - prev_e) * 2.2) * 100))
        b_int = int(round(b_norm * 100)) if e_int > 0 else 0
        curve.append([e_int, p_int, b_int])
        prev_e = e_norm
    return curve


def extract_vo_intonation_curve(
    wav_path: Path | None,
    total_dur: float,
    arabic_window: dict[str, Any] | None = None,
    captions: list[dict[str, Any]] | None = None,
    sample_hz: int = 12,
) -> list[list[int]]:
    """Extract compact `[energy_0_100, peak_0_100, bright_0_100]` speech intonation curve."""
    hz = max(4, min(int(sample_hz), 30))
    step_sec = 1.0 / hz
    steps = max(1, int(math.ceil(max(float(total_dur), 0.5) * hz)))
    if wav_path and Path(wav_path).exists():
        pcm_curve = _extract_from_pcm_wav(Path(wav_path), steps=steps, step_sec=step_sec, arabic_window=arabic_window)
        if pcm_curve is not None:
            return pcm_curve
    return _extract_from_captions(captions=captions, steps=steps, step_sec=step_sec, arabic_window=arabic_window)


def resolve_host_pose_timeline(
    scenes: list[dict[str, Any]],
    captions: list[dict[str, Any]],
    story_acts: dict[str, Any],
    bounds: dict[str, float],
    arabic_window: dict[str, Any] | None = None,
    is_short: bool = True,
) -> list[dict[str, Any]]:
    """Build deterministic script- & act-matched pose cue list `[{t, pose, reason}]`."""
    act1_start = float(bounds.get("act1_start", 0.0))
    act2_start = float(bounds.get("act2_start", 4.0))
    act3_start = float(bounds.get("act3_start", 9.0))
    act4_start = float(bounds.get("act4_start", 16.0))
    total = float(bounds.get("total", max(act4_start + 5.0, 12.0)))

    cues: list[dict[str, Any]] = []

    def _push(t: float, pose: str, reason: str, min_gap: float = 0.0) -> None:
        if pose not in HOST_POSE_NAMES:
            pose = "pose_explain"
        t_clean = round(max(0.0, min(t, total - 0.15)), 3)
        if cues:
            if t_clean < cues[-1]["t"]:
                return
            if cues[-1]["pose"] == pose:
                return
            if min_gap > 0.0 and (t_clean - cues[-1]["t"]) < min_gap:
                return
        cues.append({"t": t_clean, "pose": pose, "reason": reason})

    # Act 1: Confident Hook, optionally shifting to curious Explain on late Act-1 question
    _push(act1_start, "pose_hook", "act1_hook_opening")
    act1_dur = max(act2_start - act1_start, 0.0)
    if act1_dur >= 3.2:
        for cap in captions:
            st = float(cap.get("start", 0.0) or 0.0)
            if (act1_start + 1.8) <= st <= (act2_start - 0.35):
                txt = _caption_text(cap).lower()
                if any(q in txt for q in _QUESTION_CUES):
                    _push(st, "pose_explain", "act1_curiosity_question", min_gap=1.6)
                    break

    # Act 2: Reverent calm reflection during Qur'an / Hadith recitation
    _push(act2_start, "pose_reflect", "act2_sacred_dalil")

    # Act 3: Science & Habit explainer with script-matched mid-act aha/insight cues
    act3_head = ""
    for sc in scenes:
        sc_t = float(sc.get("start", 0.0) or 0.0)
        if (act3_start - 0.5) <= sc_t < (act4_start - 0.5):
            act3_head += " " + str(sc.get("headline") or "")
    if not act3_head.strip() and len(scenes) >= 3:
        act3_head = str(scenes[2].get("headline") or "")
    stat_badge = str((story_acts or {}).get("stat_badge") or "")
    act3_caps = [
        c for c in captions
        if (act3_start - 0.1) <= float(c.get("start", 0.0) or 0.0) < (act4_start - 0.5)
    ]
    first_act3_txt = _caption_text(act3_caps[0]) if act3_caps else ""
    init_act3_pose = _classify_act3_pose(f"{act3_head} {first_act3_txt}".strip(), default_pose="pose_explain")
    _push(act3_start, init_act3_pose, "act3_science_start")

    for cap in act3_caps:
        st = float(cap.get("start", 0.0) or 0.0)
        if st <= (act3_start + 1.9) or st >= (act4_start - 1.2):
            continue
        txt = _caption_text(cap)
        low = f" {txt.lower()} "
        if any(k in low for k in _AHA_CUES) and cues[-1]["pose"] != "pose_aha":
            _push(st, "pose_aha", "act3_breakthrough_cue", min_gap=2.0)
        elif any(k in low for k in _REFLECT_CUES) and cues[-1]["pose"] != "pose_reflect":
            _push(st, "pose_reflect", "act3_spiritual_cue", min_gap=2.0)
        elif any(k in low for k in _EXPLAIN_CUES) and cues[-1]["pose"] != "pose_explain":
            _push(st, "pose_explain", "act3_science_detail", min_gap=2.0)

    # Act 4: Shorts 4-Stage Gamified A/B CTA (or Long core lesson aha)
    if is_short:
        cta_split = float(bounds.get("cta_split") or (act4_start + max(total - act4_start, 2.0) * 0.30))
        rem_cta = max(total - cta_split, 1.8)
        cta_c_start = float(bounds.get("cta_c_start") or (cta_split + rem_cta * 0.34))
        cta_d_start = float(bounds.get("cta_d_start") or (cta_split + rem_cta * 0.68))
        _push(act4_start, "pose_countdown", "act4_countdown_321")
        _push(cta_split, "pose_like_a", "act4_pick_a_like")
        _push(cta_c_start, "pose_subscribe_b", "act4_pick_b_subscribe")
        _push(cta_d_start, "pose_choose_ab", "act4_choose_a_or_b")
    else:
        _push(act4_start, "pose_aha", "long_lesson_climax")

    return cues
