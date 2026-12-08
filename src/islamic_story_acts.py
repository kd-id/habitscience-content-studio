"""Studio v10.5 — 4-Act Visual Storytelling & Animated Science Explainer Library.

Solves the "static Arabic wallpaper" problem across ALL 6 Studio v10 formats by enforcing a true
4-Act cinematic narrative arc where every Act looks completely different and directly visualizes
what the narrator is saying:

  - ACT 1 (`HOOK`,       0s .. ar_start)      : Dramatic full-screen Hook visual action (phone chaos,
                                                racing mind loops, heavy afternoon wall, anger heat,
                                                needle over ocean, flipping calendar, scroll envy).
                                                Arabic Dalil stays HIDDEN -> zero premature spoilers!
  - ACT 2 (`DALIL`,      ar_start .. ar_end)  : Sacred Center-Stage Reveal synced 100% to real Arabic VO
                                                (Syaikh Mishary Alafasy Qari / ar-SA-HamedNeural) with
                                                Amiri calligraphy, citation pill & illuminated translation.
  - ACT 3 (`EXPLAINER`,  ar_end .. climax_t)  : Arabic card EXITS cleanly! Replaced by live animated
                                                visual explainer diagrams directly teaching the brain/habit
                                                science (brain-wave calm curve, charging focus battery,
                                                1/3 balance pie chart, posture anger cool-down, 4-pillar
                                                constellation map, or before-vs-after shift cards).
  - ACT 4 (`CLIMAX`,     climax_t .. end)     : Emotional transformation payoff + unmistakable bold
                                                CORE LESSON takeaway card + soft Save & Share closing!
"""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
from typing import Any

_KIT_DIR = Path(__file__).resolve().parent.parent / "assets" / "papercraft_kit"
_DEFAULT_HISTORY_FILE = Path(__file__).resolve().parent.parent / "output" / "history.json"
_PROP_B64_CACHE: dict[str, str] = {}

_ALL_HERO_PROPS: tuple[str, ...] = (
    "ocean_needle_3d",
    "compass_arch_3d",
    "calendar_3d",
    "water_pitcher_3d",
    "balance_scale_3d",
    "crescent_window_3d",
    "fajr_mosque_3d",
    "storm_to_bloom_3d",
    "hourglass_focus_3d",
    "growing_sapling_3d",
    "brain_bloom_3d",
    "lantern_heart_3d",
    "open_book_3d",
    "dome_medallion_3d",
)


def get_recently_used_props(history_file: Path | None = None, lookback: int = 5) -> set[str]:
    """Read recently used local 3D prop names from the last `lookback` published episodes in history.json."""
    hpath = history_file or _DEFAULT_HISTORY_FILE
    if not hpath.exists():
        return set()
    try:
        rows = json.loads(hpath.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            return set()
        recent: set[str] = set()
        for entry in rows[-max(int(lookback), 1):]:
            if not isinstance(entry, dict):
                continue
            for p in (entry.get("used_props") or []):
                ps = str(p or "").strip()
                if ps and not ps.startswith("fresh_"):
                    recent.add(ps)
        return recent
    except Exception:
        return set()


def _pick_non_repeating(preferred: list[str], used_in_episode: set[str], recently_used: set[str], fp: int) -> str:
    """Pick a prop not used in this episode AND preferably not used in recent published episodes."""
    for cand in preferred:
        if cand not in used_in_episode and cand not in recently_used:
            return cand
    rotated = list(_ALL_HERO_PROPS[fp % len(_ALL_HERO_PROPS):]) + list(_ALL_HERO_PROPS[: fp % len(_ALL_HERO_PROPS)])
    for cand in rotated:
        if cand not in used_in_episode and cand not in recently_used:
            return cand
    for cand in preferred + rotated:
        if cand not in used_in_episode:
            return cand
    return preferred[0] if preferred else "lantern_heart_3d"


def resolve_video_topic_props(
    topic_meta: dict[str, Any] | None,
    scenes_meta: list[dict[str, Any]] | None = None,
    recently_used_props: set[str] | None = None,
) -> dict[str, str]:
    """Select 3 distinct, topic-matched 3D assets (act1_prop, act3_prop, act4_prop) for ANY video episode.

    Guarantees different titles get genuinely different visual centerpieces across ALL 6 video engines,
    Act 1/3/4 never recycle the same hero object within one video, AND fallback local sprites avoid
    repeating props from recently published episodes in `output/history.json`.
    """
    meta = topic_meta or {}
    dalil = meta.get("dalil") if isinstance(meta.get("dalil"), dict) else {}
    topic = str(meta.get("topic") or "")
    angle = str(meta.get("angle") or "")
    citation = str(dalil.get("citation") or "")
    keywords = " ".join(str(k) for k in (meta.get("keywords") or []))
    scene_txt = " ".join(
        f"{s.get('visual_headline', '')} {s.get('narration', '')}"
        for s in (scenes_meta or [])[:3]
        if isinstance(s, dict)
    )
    blob = f"{topic} {angle} {citation} {keywords} {scene_txt}".lower()
    fp = int(hashlib.sha256(f"{topic}|{citation}".encode("utf-8")).hexdigest()[:8], 16)
    recent = set(recently_used_props or set())

    if any(k in blob for k in ("needle", "ocean", "2577", "never make small dua")):
        act1_cands = ["ocean_needle_3d", "lantern_heart_3d", "compass_arch_3d"]
    elif any(k in blob for k in ("al-kahf", "kahf", "6470", "4 modern traps", "niyyah", "bukhari 1", "morning dua", "925", "hasbunallah", "3:173")):
        act1_cands = ["compass_arch_3d", "lantern_heart_3d", "open_book_3d"]
    elif any(k in blob for k in ("friday", "jumu", "854", "monday and thursday", "fasting", "747")):
        act1_cands = ["calendar_3d", "fajr_mosque_3d", "hourglass_focus_3d"]
    elif any(k in blob for k in ("3 calm sips", "drank water", "hydration", "2028", "wudu", "cool water", "223")):
        act1_cands = ["water_pitcher_3d", "storm_to_bloom_3d", "growing_sapling_3d"]
    elif any(k in blob for k in ("1/3", "one-third", "stomach", "2380", "overeating", "perfectionism", "choosing ease", "bukhari 69", "atom's weight", "99:7")):
        act1_cands = ["balance_scale_3d", "hourglass_focus_3d", "growing_sapling_3d"]
    elif any(k in blob for k in ("bedtime", "6324", "sleeping early", "isha", "78:9", "racing mind at night")):
        act1_cands = ["crescent_window_3d", "lantern_heart_3d", "fajr_mosque_3d"]
    elif any(k in blob for k in ("waking up early", "fajr", "2606", "five brief prayer", "prayer pauses", "2:153", "sujood", "482")):
        act1_cands = ["fajr_mosque_3d", "crescent_window_3d", "compass_arch_3d"]
    elif any(k in blob for k in ("worry", "overthinking", "6369", "relief comes with hardship", "94:5", "too heavy", "2:286", "grief", "stuck")):
        act1_cands = ["storm_to_bloom_3d", "lantern_heart_3d", "growing_sapling_3d"]
    elif any(k in blob for k in ("angry", "anger", "4782", "qailulah", "midday rest", "4431", "leaving what", "2317", "speak good", "6018", "silence", "phone", "autopilot")):
        act1_cands = ["hourglass_focus_3d", "water_pitcher_3d", "balance_scale_3d"]
    elif any(k in blob for k in ("istiqamah", "small daily habits", "6464", "shukr", "gratitude", "14:7", "smile", "1956", "comparison", "2963", "walking gently", "25:63")):
        act1_cands = ["growing_sapling_3d", "lantern_heart_3d", "storm_to_bloom_3d"]
    elif any(k in blob for k in ("inner change", "13:11", "dopamine", "14 hours", "1894")):
        act1_cands = ["brain_bloom_3d", "compass_arch_3d", "hourglass_focus_3d"]
    elif any(k in blob for k in ("13:28", "restless", "remembers allah", "dhikr", "tawakkul", "65:3", "6407")):
        act1_cands = ["lantern_heart_3d", "crescent_window_3d", "dome_medallion_3d"]
    else:
        pool = ["lantern_heart_3d", "compass_arch_3d", "growing_sapling_3d", "hourglass_focus_3d", "brain_bloom_3d", "fajr_mosque_3d"]
        start = fp % len(pool)
        act1_cands = pool[start:] + pool[:start]

    used: set[str] = set()
    act1 = _pick_non_repeating(act1_cands, used, recent, fp)
    used.add(act1)

    if any(k in blob for k in ("needle", "ocean", "2577", "tawakkul", "65:3")):
        s3_pool = ["compass_arch_3d", "open_book_3d", "brain_bloom_3d"]
    elif any(k in blob for k in ("3 calm sips", "drank water", "2028", "angry", "4782", "qailulah", "4431", "fajr", "2606")):
        s3_pool = ["hourglass_focus_3d", "brain_bloom_3d", "open_book_3d"]
    elif any(k in blob for k in ("1/3", "ease", "comparison", "atom", "istiqamah")):
        s3_pool = ["balance_scale_3d", "brain_bloom_3d", "growing_sapling_3d"]
    elif any(k in blob for k in ("friday", "al-kahf", "niyyah", "morning dua", "shukr")):
        s3_pool = ["open_book_3d", "compass_arch_3d", "brain_bloom_3d"]
    else:
        s3_pool = ["brain_bloom_3d", "hourglass_focus_3d", "balance_scale_3d", "open_book_3d"]
    act3 = _pick_non_repeating(s3_pool, used, recent, fp + 3)
    used.add(act3)

    s4_pool = ["growing_sapling_3d", "lantern_heart_3d", "fajr_mosque_3d", "crescent_window_3d", "dome_medallion_3d"]
    act4 = _pick_non_repeating(s4_pool, used, recent, fp + 7)
    return {"act1_prop": act1, "act3_prop": act3, "act4_prop": act4}


def load_episode_prop_data_uris(
    story_acts: dict[str, Any] | None,
    fresh_art_paths: dict[str, Path] | None = None,
) -> dict[str, str]:
    """Load episode-specific hero artwork as base64 data URIs.

    Studio v16 priority:
      1. Freshly generated per-episode Cloudflare FLUX artworks (`fresh_art_paths`: act1/act3/act4)
         so EVERY new episode has 100% never-before-seen visuals tailored to its topic & pillar.
      2. Anti-repeat local transparent 3D sprites from `assets/papercraft_kit/*.png` as safe fallback.
    """
    acts = story_acts if isinstance(story_acts, dict) else {}
    out: dict[str, str] = {}
    fresh_loaded = 0

    if isinstance(fresh_art_paths, dict):
        for slot, prop_key in (("act1", "act1_prop"), ("act3", "act3_prop"), ("act4", "act4_prop")):
            raw_p = fresh_art_paths.get(slot)
            if not raw_p:
                continue
            p = Path(raw_p)
            if p.exists() and p.stat().st_size > 4000:
                mime = "image/jpeg" if p.suffix.lower() in (".jpg", ".jpeg") else "image/png"
                fresh_key = f"fresh_{slot}"
                out[fresh_key] = f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode("ascii")
                acts[prop_key] = fresh_key
                fresh_loaded += 1

    if fresh_loaded > 0:
        is_pregen = any(
            "episode_art" in str(fresh_art_paths.get(s, "")).replace("\\", "/")
            for s in ("act1", "act3", "act4")
            if isinstance(fresh_art_paths, dict) and fresh_art_paths.get(s)
        )
        acts["fresh_art_source"] = "nano_banana_pregenerated" if is_pregen else "cloudflare_flux"
    else:
        acts.setdefault("fresh_art_source", "local_3d_kit_antirepeat")

    # Also load any remaining local fallback props referenced by story_acts
    names = {
        str(acts.get("act1_prop") or "").strip(),
        str(acts.get("act3_prop") or "").strip(),
        str(acts.get("act4_prop") or "").strip(),
    }
    for name in sorted(n for n in names if n and not n.startswith("fresh_")):
        if name in _PROP_B64_CACHE:
            out[name] = _PROP_B64_CACHE[name]
            continue
        p = _KIT_DIR / f"{name}.png"
        if p.exists():
            uri = "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode("ascii")
            _PROP_B64_CACHE[name] = uri
            out[name] = uri
    return out


def _clamp_choice_text(val: Any, max_len: int, fallback: str) -> str:
    raw = " ".join(str(val or "").split()).strip()
    if not raw:
        return fallback
    if len(raw) <= max_len:
        return raw
    clipped = raw[:max_len].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return clipped if len(clipped) >= 4 else raw[:max_len].rstrip()


def resolve_ab_reflection_choice(
    topic_meta: dict[str, Any] | None,
    scenes_meta: list[dict[str, Any]] | None = None,
) -> dict[str, str]:
    """Studio v21: Derive crisp topic-matched A/B interactive CTA choices for ALL 6 pillars.

    Mirrors the high-retention gamified CTA DNA (`countdown 3-2-1` -> `A = Like` -> `B = Subscribe` ->
    `dual card A vs B + comment trigger`) while honoring calm Islamic reflection across every topic.
    """
    meta = topic_meta if isinstance(topic_meta, dict) else {}
    dalil = meta.get("dalil") if isinstance(meta.get("dalil"), dict) else {}
    topic = str(meta.get("topic") or "").strip()
    pillar = str(meta.get("pillar") or "").strip().lower()
    cit = str(dalil.get("citation") or "").strip()
    scene_txt = " ".join(
        f"{s.get('visual_headline', '')} {s.get('narration', '')}"
        for s in (scenes_meta or [])[:3]
        if isinstance(s, dict)
    )
    low = f"{topic} {meta.get('angle', '')} {cit} {scene_txt}".lower()

    # Check specific topics BEFORE broad keywords (e.g., 14h fasting before midday!)
    rules: list[tuple[tuple[str, ...], str, str, str]] = [
        (("2565", "forgiving others", "sha'ban heart check"), "LIGHTEN YOUR HEART?", "FORGIVE TONIGHT", "DROP OLD HURTS"),
        (("1970", "fasted more in sha'ban", "more in sha'ban"), "PREPARE IN SHA'BAN?", "FAST MON & THU", "START LIGHT HABIT"),
        (("3513", "laylatul qadr", "melts deep guilt"), "ON SACRED NIGHTS?", "ASK AL-'AFUWW", "LET GUILT GO"),
        (("1923", "suhoor", "pre-dawn fuel"), "BEFORE DAWN FAST?", "WATER + DATES", "WAKE 15M EARLY"),
        (("2:185", "guidance and inner clarity", "revelation of guidance"), "RAMADAN ANCHOR?", "READ 1 PAGE", "PAUSE & REFLECT"),
        (("2:183", "taqwa and self-control", "prescribed for taqwa"), "WHY FASTING HELPS?", "TRAIN SELF-CONTROL", "GUARD IMPULSES"),
        (("1904", "shield of ramadan", "guarding calm"), "WHEN PROVOKED?", "I AM FASTING", "KEEP MY CALM"),
        (("1901", "30 days of ramadan", "ramadan fasting and reflection"), "30-DAY RESET?", "FAITH + REFLECTION", "NIGHT RENEWAL"),
        (("1164", "6 days of shawwal", "six shawwal days"), "AFTER RAMADAN?", "6 SHAWWAL DAYS", "KEEP 1 HABIT"),
        (("15:99", "after ramadan ends", "steady in shawwal"), "KEEP WORSHIP STEADY?", "TINY DAILY STEP", "UNTIL THE END"),
        (("969", "10 days of dhul hijjah", "days of dhul hijjah"), "THESE 10 DAYS?", "DAILY DHIKR", "KINDNESS & PRAYER"),
        (("1162", "day of arafah", "arafah"), "ON DAY OF ARAFAH?", "FAST + DUA", "RESET THIS YEAR"),
        (("2004", "ashura", "deliverance and gratitude"), "THIS ASHURA?", "THANKFUL FASTING", "REMEMBER MERCY"),
        (("1163", "in muharram", "best voluntary fast"), "START HIJRI YEAR?", "MUHARRAM FAST", "FRESH HABIT"),
        (("14 hours", "1894", "sunnah fasting"), "TRY 14H FASTING?", "MON & THURS", "START 1 DAY"),
        (("sujood", "prostration", "482"), "HOLD LONG SUJOOD?", "TONIGHT I WILL", "PAUSE LONGER"),
        (("wudu", "cool water", "223"), "NEXT STRESS SPIKE?", "COOL WUDU", "3 CALM BREATHS"),
        (("3 calm sips", "drank water", "2028"), "NEXT GLASS TODAY?", "3 CALM SIPS", "PAUSE BEFORE"),
        (("angry", "4782", "sit down"), "WHEN ANGER HITS?", "SIT DOWN NOW", "STAY SILENT"),
        (("6114", "real strength", "self-control in anger"), "HEATED MOMENT?", "PAUSE 5 SEC", "WALK AWAY"),
        (("perfectionism", "bukhari 69", "make things easy"), "WHAT STOPS YOU?", "STRICT RULES", "QUITTING EARLY"),
        (("1/3", "one third", "stomach", "2380"), "NEXT MEAL RULE?", "STOP AT 1/3", "EAT SLOWER"),
        (("al-kahf", "kahf", "6470"), "HARDEST LIFE TRAP?", "WEALTH CHASE", "TIME PRESSURE"),
        (("needle", "ocean", "2577", "small dua"), "YOUR NEXT DUA?", "ASK BOLDLY", "TRUST ALLAH"),
        (("3:173", "hasbunallah"), "WHEN PANIC HITS?", "SAY HASBUNALLAH", "STEP BACK"),
        (("2:286", "too heavy"), "TODAY'S REMINDER?", "I CAN CARRY IT", "ONE STEP ONLY"),
        (("13:28", "restless until it remembers"), "CALM YOUR MIND?", "60-SEC DHIKR", "PHONE AWAY"),
        (("94:5", "hardship"), "INSIDE THIS TRIAL?", "EASE IS HERE", "STILL GROWING"),
        (("60 days before ramadan", "60-day habit", "60-day prophetic", "rajab to ramadan", "3-month sacred", "3197", "2:197"), "FOR RAMADAN?", "START IN RAJAB", "1 TINY HABIT"),
        (("7 sunnah morning", "morning habits"), "FIRST MORNING HABIT?", "PHONE-FREE FAJR", "3 CALM SIPS"),
        (("fix your routine", "sleep and fajr"), "FIX NIGHTS FIRST?", "SLEEP AFTER ISHA", "PHONE AWAY"),
        (("5 prophetic habits", "cure burnout"), "STOP BURNOUT NOW?", "5 SALAH PAUSES", "20M QAILULAH"),
        (("neuroscience of dhikr", "racing mind", "6407"), "QUIET RACING THOUGHTS?", "60-SEC DHIKR", "SLOW EXHALE"),
        (("17:1", "night journey", "isra"), "HEAVY SEASON?", "RUN TO SALAH", "QUIET DUA"),
        (("9:36", "4 sacred months", "self-harm behind"), "THIS RAJAB?", "DROP 1 BAD HABIT", "GUARD MY HEART"),
        (("2357", "sha'ban", "shaban"), "IN SHA'BAN?", "FAST MON & THU", "READ MORE QUR'AN"),
        (("21:87", "yunus"), "WHEN YOU SLIP?", "SAY YUNUS DUA", "START FRESH"),
        (("2594", "rifq", "gentleness"), "SELF-TALK TODAY?", "BE GENTLE", "NO HARSH GUILT"),
        (("6412", "free time", "two blessings"), "SPARE 15 MIN?", "REST & REFLECT", "STOP SCROLLING"),
        (("93:3", "ad-duha", "forgotten"), "FEELING ALONE?", "READ AD-DUHA", "TRUST HIS TIMING"),
        (("73:6", "tahajjud", "late-night quiet"), "THIS WEEK?", "2 RAKAAT NIGHT", "10M BEFORE FAJR"),
        (("1968", "body has a right", "hustle burnout"), "FEELING DRAINED?", "HONOR REST", "SET BOUNDARIES"),
        (("2999", "two-way mindset", "unbreakable"), "TODAY'S TEST?", "CHOOSE SHUKR", "CHOOSE SABR"),
        (("2:271", "secret charity"), "NEXT CHARITY?", "KEEP IT HIDDEN", "GIVE QUIETLY"),
        (("bukhari 52", "one organ", "mudghah"), "GUARD FIRST?", "CLEANSE HEART", "GUARD EYES"),
        (("16:69", "pure honey", "honey"), "SUNNAH MORNING?", "WARM HONEY WATER", "3 CALM SIPS"),
        (("science of shukr", "14:7"), "BEFORE SLEEP?", "NAME 3 BLESSINGS", "SAY ALHAMDULILLAH"),
        (("2:153", "5 brief prayer"), "FIVE PAUSES TODAY?", "SLOW EVERY SALAH", "GUARD FOCUS"),
        (("qailulah", "midday", "4431"), "AT THE 2 PM CRASH?", "20M QAILULAH", "NO MORE COFFEE"),
        (("waking up early", "2606", "fajr"), "AFTER FAJR PRAYER?", "20M NO PHONE", "READ & PLAN"),
        (("sleep", "isha", "78:9", "bedtime", "6324"), "AT 10:30 PM?", "PHONE OUTSIDE", "EARLY SLEEP"),
        (("friday", "jumu", "854"), "THIS FRIDAY?", "GO EARLY", "UNPLUG NOISE"),
        (("fasting", "747", "monday"), "THIS MONDAY?", "SUNNAH FAST", "NO SNACKING"),
        (("istiqamah", "6464", "small daily", "99:7", "atom"), "WHICH WINS LIFE?", "1 TINY HABIT", "QUIET CONSISTENCY"),
        (("niyyah", "bukhari 1", "intention"), "BEFORE STARTING?", "3-SEC NIYYAH", "PURE FOCUS"),
        (("smile", "1956", "charity"), "TODAY'S CHARITY?", "WARM SMILE", "KIND WORD"),
        (("speak good", "6018", "concern you", "2317", "25:63"), "NEXT NOISY CHAT?", "STAY SILENT", "WALK AWAY"),
        (("comparison", "2963"), "STOP SCROLLING?", "YES, TONIGHT", "GRATITUDE FIRST"),
        (("worry", "overthinking", "6369", "paralyzed", "stuck"), "WHICH HITS HARDER?", "OVERTHINKING", "PAST REGRET"),
        (("tawakkul", "65:3"), "CARRYING STRESS?", "TRUST ALLAH", "DO MY PART"),
    ]

    q, opt_a, opt_b = "WHICH CHOICE TODAY?", "CALM SUNNAH", "QUIET FOCUS"
    matched = False
    for keys, rq, ra, rb in rules:
        if any(k in low for k in keys):
            q, opt_a, opt_b = rq, ra, rb
            matched = True
            break

    if not matched:
        pillar_defaults: dict[str, tuple[str, str, str]] = {
            "minute_wisdom_dua": ("NEED THIS CALM?", "YES, AMEEN", "SHARE PEACE"),
            "prophetic_habits": ("WHICH SUNNAH FIRST?", "20M QAILULAH", "EARLY FAJR"),
            "quran_mental_peace": ("WHAT STEALS PEACE?", "RACING MIND", "LATE SCROLLING"),
            "sunnah_particle_map": ("WHICH HITS HARDER?", "OVERTHINKING", "DISTRACTION"),
            "hadith_cinematic_story": ("YOUR HEART CHOICE?", "PURE TAWAKKUL", "BRAVE DUA"),
            "islamic_science_qa_pov": ("WHICH TO TEST?", "14H FASTING", "SUJOOD CALM"),
        }
        q, opt_a, opt_b = pillar_defaults.get(pillar, (q, opt_a, opt_b))

    custom_acts = meta.get("story_acts") if isinstance(meta.get("story_acts"), dict) else {}
    raw_ab = custom_acts.get("ab_choice") if isinstance(custom_acts.get("ab_choice"), dict) else {}
    final_q = _clamp_choice_text(raw_ab.get("question"), 28, q).upper()
    final_a = _clamp_choice_text(raw_ab.get("option_a"), 18, opt_a).upper()
    final_b = _clamp_choice_text(raw_ab.get("option_b"), 18, opt_b).upper()
    countdown = _clamp_choice_text(raw_ab.get("countdown_text"), 22, "DON'T RUSH...").upper()
    cta_voice = _clamp_choice_text(
        raw_ab.get("cta_voice"),
        180,
        f"Don't rush. Three, two, one. Pick A, {final_a.lower()}, tap Like. Pick B, {final_b.lower()}, hit Subscribe. Comment A or B!",
    )
    return {
        "question": final_q,
        "option_a": final_a,
        "option_b": final_b,
        "countdown_text": countdown,
        "cta_voice": cta_voice,
    }


def resolve_story_acts(
    topic_meta: dict[str, Any] | None,
    scenes_meta: list[dict[str, Any]] | None = None,
    history_file: Path | None = None,
) -> dict[str, Any]:
    """Derive topic-matched Act 1 Hook visual, Act 3 Science Explainer visual, and Act 4 Core Lesson."""
    meta = topic_meta or {}
    dalil = meta.get("dalil") if isinstance(meta.get("dalil"), dict) else {}
    topic = str(meta.get("topic") or "").strip()
    low = (topic + " " + str(meta.get("angle") or "") + " " + str(dalil.get("citation") or "")).lower()

    # Default sensible narrative visuals (rarely hit because all 61 topics match explicit rules below)
    hook_vis = "racing_mind"
    exp_vis = "brain_wave_calm"
    before_lbl = "NOISY AUTOPILOT"
    after_lbl = "CALM SUNNAH RHYTHM"
    stat_badge = "STRESS LOOP -> CALM CLARITY"
    core_lesson = "One calm sincere step today changes everything."
    hook_kicker = "PROPHETIC BRAIN RESET"
    frame0_headline = "WHY THIS SUNNAH CALMS YOUR MIND FAST"
    scene2_story = "The Prophet taught that tiny sincere steps carry quiet weight far beyond rushing."
    scene3_action = "So start one calm five-minute Sunnah habit tonight and watch your mind soften."

    if any(k in low for k in ("needle", "ocean", "2577", "small dua")):
        hook_vis = "needle_ocean"
        exp_vis = "before_after_cards"
        before_lbl = "SCARCITY & SMALL FEARS"
        after_lbl = "BOUNDLESS TRUST & COURAGE"
        stat_badge = "ABUNDANCE MINDSET UNLOCKED"
        core_lesson = "Ask Allah boldly — His ocean never runs dry."
        hook_kicker = "HADITH QUDSI • MUSLIM 2577"
        frame0_headline = "STOP ASKING ALLAH TOO SMALL!"
        scene2_story = "Imagine dipping one tiny sewing needle into the entire ocean beside Allah's endless mercy."
        scene3_action = "Fear shrinks your prayers, so name your biggest dream boldly in dua tonight."
    elif any(k in low for k in ("2565", "forgiving others", "sha'ban heart check")):
        hook_vis = "heavy_wall"
        exp_vis = "before_after_cards"
        before_lbl = "QUIET GRUDGES BLOCK MERCY"
        after_lbl = "OPEN HEART RELEASED"
        stat_badge = "MERCY FLOWS WHEN YOU FORGIVE"
        core_lesson = "Release silent grudges tonight so mercy reaches your heart freely."
        hook_kicker = "SHA'BAN MERCY • MUSLIM 2565"
        frame0_headline = "1 SILENT GRUDGE BLOCKS FORGIVENESS"
        scene2_story = "Holding quiet anger hurts your own chest while keeping heaven's Monday mercy waiting."
        scene3_action = "Forgive one small past offense tonight to free both your heart and mind."
    elif any(k in low for k in ("1970", "fasted more in sha'ban", "more in sha'ban")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "LAST-MINUTE SPIRITUAL CRASH"
        after_lbl = "STEADY SHA'BAN MOMENTUM"
        stat_badge = "GENTLE PRACTICE LASTS LONGER"
        core_lesson = "Warm up gently in Sha'ban so Ramadan feels natural, not draining."
        hook_kicker = "SHA'BAN PREP • BUKHARI 1970"
        frame0_headline = "WHY SHA'BAN TRAINS YOUR SOUL EARLY"
        scene2_story = "He built gentle Sha'ban momentum steadily so arriving in Ramadan felt totally natural."
        scene3_action = "Warm up with two easy fasting days now before heavy schedules hit later."
    elif any(k in low for k in ("3513", "laylatul qadr", "melts deep guilt")):
        hook_vis = "racing_mind"
        exp_vis = "before_after_cards"
        before_lbl = "SHAME & HEAVY SELF-DOUBT"
        after_lbl = "TOTAL PARDON BY AL-'AFUWW"
        stat_badge = "GUILT WIPED COMPLETELY CLEAN"
        core_lesson = "Ask Allah as Al-'Afuww to erase every trace of past guilt."
        hook_kicker = "LAYLATUL QADR • TIRMIDHI 3513"
        frame0_headline = "THE 1 DUA FOR LAYLATUL QADR"
        scene2_story = "Al-'Afuww doesn't only hide mistakes; He lovingly erases them without lingering shame."
        scene3_action = "Whisper this brief Prophetic pardon dua slowly tonight when heavy guilt wakes you."
    elif any(k in low for k in ("1923", "suhoor", "pre-dawn fuel")):
        hook_vis = "heavy_wall"
        exp_vis = "focus_battery_charge"
        before_lbl = "SKIPPING DAWN -> NOON CRASH"
        after_lbl = "BLESSED PRE-DAWN SUHOOR"
        stat_badge = "STEADY FOCUS & ENDURANCE"
        core_lesson = "Never skip Suhoor—even one glass of water carries real blessing."
        hook_kicker = "SUHOOR SUNNAH • BUKHARI 1923"
        frame0_headline = "NEVER SKIP PRE-DAWN SUHOOR!"
        scene2_story = "Waking early for even water brings calm readiness and quiet spiritual strength."
        scene3_action = "Set out dates and water tonight so pre-dawn energy feels gentle tomorrow morning."
    elif any(k in low for k in ("2:185", "guidance and inner clarity", "revelation of guidance")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "BUSY HUNGER WITHOUT MEANING"
        after_lbl = "DAILY QUR'AN INNER COMPASS"
        stat_badge = "CLARITY GUIDES EVERY CHOICE"
        core_lesson = "Keep Ramadan anchored around quiet time inside Allah's Book."
        hook_kicker = "RAMADAN QUR'AN • QUR'AN 2:185"
        frame0_headline = "WHY RAMADAN CENTERS ON QUR'AN"
        scene2_story = "Ramadan's true gift is clear light guiding choices long past sunset."
        scene3_action = "Read just half one calm page slowly today instead of rushing."
    elif any(k in low for k in ("2:183", "taqwa and self-control", "prescribed for taqwa")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "DRIVEN BY IMPULSE & URGE"
        after_lbl = "MINDFUL TAQWA & PAUSE"
        stat_badge = "PREFRONTAL SELF-CONTROL BUILT"
        core_lesson = "Skipping permissible food proves you can pause harmful impulses easily."
        hook_kicker = "TAQWA SCIENCE • QUR'AN 2:183"
        frame0_headline = "THE REAL GOAL BEHIND FASTING"
        scene2_story = "Leaving allowed food teaches your willpower how effortlessly to say no to harm."
        scene3_action = "Use midday hunger pangs today as calm proof you control your own impulses."
    elif any(k in low for k in ("1904", "shield of ramadan", "guarding calm")):
        hook_vis = "anger_heat"
        exp_vis = "posture_cool_down"
        before_lbl = "HUNGER SNAPPING AT PEOPLE"
        after_lbl = "FASTING AS CALM SHIELD"
        stat_badge = "SILENCE PROTECTS YOUR REWARD"
        core_lesson = "Let fasting act as a quiet shield guarding your words and temper."
        hook_kicker = "THE SHIELD • BUKHARI 1904"
        frame0_headline = "FASTING PROTECTS YOUR TEMPER FIRST"
        scene2_story = "True fasting guards your tongue first, answering sharp words with steady dignity."
        scene3_action = "Remember Allah softly during frustrating afternoon moments before impatience steals your peace."
    elif any(k in low for k in ("1901", "30 days of ramadan", "ramadan fasting and reflection")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "DOING ROUTINE ON AUTOPILOT"
        after_lbl = "FAITH + DEEP SELF-AUDIT"
        stat_badge = "30 DAYS REWIRE YOUR HABITS"
        core_lesson = "Pair fasting with honest evening reflection to renew thirty-day neural paths."
        hook_kicker = "ISLAMIC SCIENCE • BUKHARI 1901"
        frame0_headline = "WHAT 30 DAYS REWIRE INSIDE YOU"
        scene2_story = "Reward belongs to fasting fueled by sincere awareness, never empty mechanical hunger."
        scene3_action = "Pause five quiet evening minutes tonight to notice how steady your focus feels."
    elif any(k in low for k in ("1164", "6 days of shawwal", "six shawwal days")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "POST-RAMADAN SPIRITUAL DROP"
        after_lbl = "6 SHAWWAL DAYS = FULL YEAR"
        stat_badge = "MOMENTUM SEALED FOR LIFE"
        core_lesson = "Follow Ramadan with six gentle Shawwal days to keep calm alive."
        hook_kicker = "SHAWWAL SUNNAH • MUSLIM 1164"
        frame0_headline = "KEEP RAMADAN PEACE ALL YEAR"
        scene2_story = "Tapering gradually through six gentle Shawwal days seals an entire year of steady good."
        scene3_action = "Pick one easy Monday fast inside Shawwal this week so momentum stays effortless."
    elif any(k in low for k in ("15:99", "after ramadan ends", "steady in shawwal")):
        hook_vis = "heavy_wall"
        exp_vis = "brain_wave_calm"
        before_lbl = "SEASON-ONLY WORSHIP BURSTS"
        after_lbl = "LIFELONG STEADY CONNECTION"
        stat_badge = "CALM LASTS BEYOND RAMADAN"
        core_lesson = "Worship continues smoothly after Eid through small steady daily moments."
        hook_kicker = "LIFELONG PEACE • QUR'AN 15:99"
        frame0_headline = "DON'T QUIT WORSHIP AFTER EID"
        scene2_story = "Real devotion belongs to every ordinary day long after Ramadan lights."
        scene3_action = "Keep two quiet daily prayer minutes alive all month with ease."
    elif any(k in low for k in ("969", "10 days of dhul hijjah", "days of dhul hijjah")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "LETTING BEST DAYS PASS BY"
        after_lbl = "10 SACRED DAYS MAXIMIZED"
        stat_badge = "HIGHEST REWARD PER STEP"
        core_lesson = "Make ordinary kindness deliberate during the ten best days of Dhul Hijjah."
        hook_kicker = "10 BEST DAYS • BUKHARI 969"
        frame0_headline = "THE 10 GREATEST DAYS THIS YEAR"
        scene2_story = "Even small acts inside these ten blessed mornings weigh heavier than rare leaps."
        scene3_action = "Turn everyday driving and errands into silent Takbir and patient kindness all week."
    elif any(k in low for k in ("1162", "day of arafah", "arafah")):
        hook_vis = "heavy_wall"
        exp_vis = "before_after_cards"
        before_lbl = "CARRYING YESTERDAY'S WEIGHT"
        after_lbl = "2 YEARS MERCY RESET"
        stat_badge = "DEEP RENEWAL IN ONE DAY"
        core_lesson = "Honor Arafah with sincere fasting and quiet open-hearted dua."
        hook_kicker = "ARAFAH RESET • MUSLIM 1162"
        frame0_headline = "TWO YEARS RESET IN 1 DAY"
        scene2_story = "One sincere fast on Arafah brings hopeful mercy bridging past stumbles and tomorrow."
        scene3_action = "Spend afternoon stillness writing heartfelt prayers you deeply long to see answered."
    elif any(k in low for k in ("2004", "ashura", "deliverance and gratitude")):
        hook_vis = "racing_mind"
        exp_vis = "before_after_cards"
        before_lbl = "FORGETTING PAST DELIVERANCE"
        after_lbl = "GRATITUDE & RESILIENT FAITH"
        stat_badge = "RESCUE ALWAYS ARRIVES"
        core_lesson = "Fast Ashura in grateful confidence that Allah delivers those who stand true."
        hook_kicker = "ASHURA DAY • BUKHARI 2004"
        frame0_headline = "WHY FASTING MARKS REAL VICTORY"
        scene2_story = "Gratitude over parted seas turned remembrance into humble, joyful Prophet-led fasting."
        scene3_action = "Let Ashura remind your heavy heart that locked doors open when Allah wills."
    elif any(k in low for k in ("1163", "in muharram", "best voluntary fast")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "EMPTY NEW-YEAR HYPE"
        after_lbl = "MUHARRAM VOLUNTARY FOCUS"
        stat_badge = "BEST START FOR CLARITY"
        core_lesson = "Open the Hijri year with calm voluntary fasting and steady self-discipline."
        hook_kicker = "MUHARRAM • SAHIH MUSLIM 1163"
        frame0_headline = "WHY MUHARRAM TOPS NEW YEAR"
        scene2_story = "Allah named Muharram His sacred starter, calling voluntary fasting there truly unmatched."
        scene3_action = "Anchor your first month intentionally with one peaceful voluntary fasting day this week."
    elif any(k in low for k in ("wudu", "cool water", "223")):
        hook_vis = "anger_heat"
        exp_vis = "posture_cool_down"
        before_lbl = "HEATED REACTION & BRAIN FOG"
        after_lbl = "30-SEC COOL WATER WUDU RESET"
        stat_badge = "DIVE REFLEX CALMS HEART RATE"
        core_lesson = "Wash with cool water in Wudu to instantly cool anger."
        hook_kicker = "ISLAMIC SCIENCE • MUSLIM 223"
        frame0_headline = "30-SEC WUDU RESETS ANGER & FOG"
        scene2_story = "When anger flares, cool water isn't just ritual; it interrupts heat before regret speaks."
        scene3_action = "Cool water triggers your dive reflex, slowing heart rate within thirty calm seconds."
    elif any(k in low for k in ("6114", "real strength", "self-control in anger")):
        hook_vis = "anger_heat"
        exp_vis = "posture_cool_down"
        before_lbl = "REACTING LOUDLY IN REGRET"
        after_lbl = "5-SECOND SELF-CONTROL POWER"
        stat_badge = "CALM STRENGTH WINS ALWAYS"
        core_lesson = "Pause five seconds when heated — that is real strength."
        hook_kicker = "TRUE STRENGTH • BUKHARI 6114"
        frame0_headline = "REAL STRENGTH IS STAYING CALM"
        scene2_story = "Back then, crowd strength meant wrestling, yet the Prophet pointed straight toward quiet restraint."
        scene3_action = "Wait five slow seconds before answering today and reclaim full prefrontal focus immediately."
    elif any(k in low for k in ("angry", "anger", "4782", "sit down")):
        hook_vis = "anger_heat"
        exp_vis = "posture_cool_down"
        before_lbl = "STANDING IN HEAT & REACTION"
        after_lbl = "SITTING BREAKS THE SURGE"
        stat_badge = "POSTURE SHIFT COOLS THE BRAIN"
        core_lesson = "When anger rises — sit down before you speak."
        hook_kicker = "3-SEC ANGER RESET • ABU DAWUD 4782"
        frame0_headline = "ANGRY? SIT DOWN RIGHT NOW"
        scene2_story = "The Prophet saw heat fueling harsh words, so he gently said sit down."
        scene3_action = "When you sit down, blood pressure steadies and your racing stress loop cools fast."
    elif any(k in low for k in ("2028", "3 calm sips", "drank water", "hydration")):
        hook_vis = "heavy_wall"
        exp_vis = "posture_cool_down"
        before_lbl = "RUSHING WITHOUT BREATHING"
        after_lbl = "3 CALM SIPS + GENTLE BREATHS"
        stat_badge = "PARASYMPATHETIC CALM SHIFT"
        core_lesson = "Pause between sips of water to train mindful calm."
        hook_kicker = "SUNNAH HYDRATION • MUSLIM 2028"
        frame0_headline = "WHY THE PROPHET DRANK IN 3 SIPS"
        scene2_story = "He never gulped water in a rush; he drank calmly in three gentle breaths."
        scene3_action = "Three spaced sips pull your nervous system out of rush mode back into calm."
    elif any(k in low for k in ("bukhari 69", "choosing ease", "perfectionism", "extreme")):
        hook_vis = "heavy_wall"
        exp_vis = "before_after_cards"
        before_lbl = "ALL-OR-NOTHING BURNOUT"
        after_lbl = "PROPHETIC EASE & STEADINESS"
        stat_badge = "GENTLE HABITS NEVER QUIT"
        core_lesson = "Make good habits light enough to keep for life."
        hook_kicker = "PROPHETIC EASE • BUKHARI 69"
        frame0_headline = "WHY HARSH HABITS ALWAYS FAIL"
        scene2_story = "Make faith easy rather than crushing, because cheerful hearts keep walking far longer."
        scene3_action = "Replace impossible perfection goals today with one kind five-minute step you can repeat."
    elif any(k in low for k in ("1/3", "one third", "stomach", "2380", "overeating")):
        hook_vis = "heavy_wall"
        exp_vis = "one_third_pie"
        before_lbl = "HEAVY MEAL -> BRAIN FOG"
        after_lbl = "1/3 FOOD • 1/3 WATER • 1/3 BREATH"
        stat_badge = "LIGHT ENERGY ALL AFTERNOON"
        core_lesson = "Stop at 1/3 food so your mind stays sharp."
        hook_kicker = "SUNNAH 1/3 RULE • TIRMIDHI 2380"
        frame0_headline = "STOP EATING PAST 1/3 FULL!"
        scene2_story = "Leaving a third for water and breath protects your energy from post-meal heaviness."
        scene3_action = "Stop one notch before full today and feel sharp steady focus all afternoon."
    elif any(k in low for k in ("al-kahf", "kahf", "6470", "4 modern traps")):
        hook_vis = "racing_mind"
        exp_vis = "four_pillar_map"
        before_lbl = "4 HIDDEN MODERN TRAPS"
        after_lbl = "FAITH • WEALTH • KNOWLEDGE • POWER"
        stat_badge = "WEEKLY MENTAL COMPASS"
        core_lesson = "Read Al-Kahf every Friday to anchor your heart."
        hook_kicker = "SURAH AL-KAHF • FRIDAY LIGHT"
        frame0_headline = "4 MODERN TRAPS AL-KAHF EXPOSES"
        scene2_story = "Al-Kahf walks us through four real tests: shaken faith, flashy wealth, pride, and power."
        scene3_action = "Reading even ten calm verses every Friday resets your compass before noisy weeks pull."
    elif any(k in low for k in ("friday", "jumuah", "jumu'ah", "854")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "6 DAYS OF NONSTOP NOISE"
        after_lbl = "WEEKLY SPIRITUAL & MIND RESET"
        stat_badge = "CALM BATTERY RESTORED"
        core_lesson = "Pause the rush — honor Friday as your reset."
        hook_kicker = "JUMU'AH • SAHIH MUSLIM 854"
        frame0_headline = "WHY FRIDAY RESETS YOUR WHOLE WEEK"
        scene2_story = "Instead of sprinting seven days straight, Friday was gifted as our weekly heart anchor."
        scene3_action = "Step away from rush for twenty Jumu'ah minutes today and recharge deep mental clarity."
    elif any(k in low for k in ("60 days", "60-day", "rajab to ramadan", "3-month sacred", "3197", "2:197")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "RUSHED RAMADAN EXHAUSTION"
        after_lbl = "60-DAY RAJAB HABIT MOMENTUM"
        stat_badge = "CALM RAMADAN BUILT EARLY"
        core_lesson = "Plant small calm habits in Rajab before Ramadan arrives."
        hook_kicker = "RAJAB TO RAMADAN • 60-DAY RESET"
        frame0_headline = "START IN RAJAB TO CRUSH BURNOUT"
        scene2_story = "Scholars treated Rajab like planting seeds so your heart blooms naturally before Ramadan."
        scene3_action = "Pick just one light five-minute Sunnah habit tonight before exhausting rush even begins."
    elif any(k in low for k in ("17:1", "night journey", "isra")):
        hook_vis = "racing_mind"
        exp_vis = "before_after_cards"
        before_lbl = "DEEP GRIEF & CLOSED DOORS"
        after_lbl = "DIVINE RELIEF & 5 PRAYERS"
        stat_badge = "RELIEF FOLLOWS STEADFASTNESS"
        core_lesson = "In your darkest season, run straight toward Salah."
        hook_kicker = "RAJAB • SURAH AL-ISRA 17:1"
        frame0_headline = "HOW ALLAH LIFTED THE PROPHET'S GRIEF"
        scene2_story = "After crushing grief and closed earthly doors, Allah carried His Messenger upward at night."
        scene3_action = "Your deepest break often arrives right after endurance, so lean into your next Salah."
    elif any(k in low for k in ("9:36", "4 sacred months", "leaving self-harm", "rajab")):
        hook_vis = "rushing_calendar"
        exp_vis = "before_after_cards"
        before_lbl = "EXHAUSTED NOISE & SELF-HARM"
        after_lbl = "RAJAB SACRED PAUSE & MERCY"
        stat_badge = "GUARD YOUR HEART THIS MONTH"
        core_lesson = "Slow down in Rajab — drop one habit draining your soul."
        hook_kicker = "RAJAB • QUR'AN 9:36"
        frame0_headline = "WHY ALLAH MADE RAJAB A SACRED PAUSE"
        scene2_story = "When the Qur'an warned against wronging yourself in Rajab, every hurried habit stood exposed."
        scene3_action = "Cut one draining late-night habit this week and let genuine peace settle back inside."
    elif any(k in low for k in ("2357", "sha'ban", "shaban")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "FORGOTTEN WEEKS BEFORE RAMADAN"
        after_lbl = "QUIET SHA'BAN FASTING & DHIKR"
        stat_badge = "DEEDS RAISED IN STEADY PEACE"
        core_lesson = "Honor Sha'ban quietly while everyone else is distracted."
        hook_kicker = "SHA'BAN • SUNAN AN-NASA'I 2357"
        frame0_headline = "WHY THE PROPHET LOVED SHA'BAN MOST"
        scene2_story = "People overlook Sha'ban between two great months, yet deeds quietly rise to Allah then."
        scene3_action = "Build one quiet habit while nobody is watching so sincerity carries your whole Ramadan."
    elif any(k in low for k in ("7 sunnah morning", "morning habits")):
        hook_vis = "phone_chaos"
        exp_vis = "focus_battery_charge"
        before_lbl = "3-SECOND PHONE SCROLL HIJACK"
        after_lbl = "7 QUIET PROPHETIC MORNING HABITS"
        stat_badge = "CALM FOCUS PROTECTED EARLY"
        core_lesson = "Guard your first ten morning minutes before alerts hit."
        hook_kicker = "7 SUNNAH MORNINGS • ABU DAWUD 2606"
        frame0_headline = "7 MORNING HABITS THAT STOP ANXIETY"
        scene2_story = "Before screens existed, dawn began with quiet gratitude, remembrance, and unhurried morning purpose."
        scene3_action = "Keep your phone face-down for ten dawn minutes tomorrow and own your day calmly."
    elif any(k in low for k in ("925", "10-second morning", "beneficial knowledge")):
        hook_vis = "phone_chaos"
        exp_vis = "before_after_cards"
        before_lbl = "STARTING ON OTHERS' CHAOS"
        after_lbl = "KNOWLEDGE • PURE RIZQ • ACTION"
        stat_badge = "DAILY INTENTION ALIGNED FAST"
        core_lesson = "Ask for beneficial knowledge, pure provision & accepted work."
        hook_kicker = "MORNING DUA • IBN MAJAH 925"
        frame0_headline = "3 GIFTS THE PROPHET ASKED EVERY DAWN"
        scene2_story = "Every morning he asked for three anchors: helpful knowledge, clean provision, and accepted work."
        scene3_action = "Speaking one clear morning prayer sharpens attention and blocks pointless worry before alerts hit."
    elif any(k in low for k in ("16:69", "pure honey", "honey")):
        hook_vis = "heavy_wall"
        exp_vis = "focus_battery_charge"
        before_lbl = "SUGAR CRASHES & GUT FATIGUE"
        after_lbl = "SUNNAH RAW HONEY NOURISHMENT"
        stat_badge = "GENTLE ENERGY & CALM SLEEP"
        core_lesson = "Notice how Qur'anic healing begins in pure simple food."
        hook_kicker = "SUNNAH NUTRITION • QUR'AN 16:69"
        frame0_headline = "WHY QUR'AN CALLS PURE HONEY HEALING"
        scene2_story = "The Qur'an specifically called pure honey a healing while artificial sugar wrecks steady energy."
        scene3_action = "Swap one sugary snack for real whole nourishment today and calm afternoon brain fog."
    elif any(k in low for k in ("qailulah", "midday", "4431", "20-minute prophetic midday")):
        hook_vis = "heavy_wall"
        exp_vis = "focus_battery_charge"
        before_lbl = "2 PM CRASH + CAFFEINE LOOP"
        after_lbl = "20-MINUTE PROPHETIC QAILULAH"
        stat_badge = "AFTERNOON CLARITY RECHARGED"
        core_lesson = "Take a 20-minute midday rest instead of forcing."
        hook_kicker = "SUNNAH QAILULAH • SAHIH AL-JAMI 4431"
        frame0_headline = "BEAT THE 2 PM CRASH WITH 20M REST"
        scene2_story = "He honored a brief midday Qailulah rest so worship and clear thinking stayed bright."
        scene3_action = "Close your eyes for twenty quiet afternoon minutes instead of forcing another sour coffee."
    elif any(k in low for k in ("fix your routine", "sleep", "isha", "78:9", "bedtime", "6324")):
        hook_vis = "phone_chaos"
        exp_vis = "brain_wave_calm"
        before_lbl = "MIDNIGHT SCREEN + RACING MIND"
        after_lbl = "EARLY NIGHT + CALM DUA RESET"
        stat_badge = "DEEP RECOVERY SLEEP UNLOCKED"
        core_lesson = "Close your screen early & surrender the day."
        hook_kicker = "NIGHT SUNNAH • QUR'AN 78:9-10"
        frame0_headline = "SLEEPING AFTER ISHA HEALS YOUR MIND"
        scene2_story = "Sleep is called a mercy cloak in the Qur'an, meant to soften tired nerves."
        scene3_action = "Screen lights at midnight trick your brain awake, so power down early after Isha."
    elif any(k in low for k in ("waking up early", "2606", "early morning", "barakah", "fajr")):
        hook_vis = "phone_chaos"
        exp_vis = "focus_battery_charge"
        before_lbl = "LATE WAKE + INSTANT SCROLL"
        after_lbl = "20 QUIET MINUTES AT DAWN"
        stat_badge = "1 DAWN HOUR > 3 NOISY HOURS"
        core_lesson = "Guard 20 quiet phone-free minutes after Fajr."
        hook_kicker = "FAJR SCIENCE • ABU DAWUD 2606"
        frame0_headline = "WHY WAKING FOR FAJR SHARPENS YOUR BRAIN"
        scene2_story = "Barakah flows over the earliest dawn hours long before noise crowds your attention."
        scene3_action = "One quiet hour after Fajr beats three fragmented afternoon hours for calm deep focus."
    elif any(k in low for k in ("14 hours", "1894", "during 14 hours")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "CONSTANT SNACKING + BRAIN FOG"
        after_lbl = "14-HOUR SUNNAH FASTING CLARITY"
        stat_badge = "BRAIN REPAIR & SHARP FOCUS"
        core_lesson = "Fast gently to clear fog and rebuild sharp focus."
        hook_kicker = "ISLAMIC SCIENCE • BUKHARI 1894"
        frame0_headline = "WHAT 14H FASTING REPAIRS IN YOUR BRAIN"
        scene2_story = "Giving your body a gentle break from constant food frees surprising inward spiritual space."
        scene3_action = "By hour twelve of fasting, your brain shifts fuel and wipes out sticky fog."
    elif any(k in low for k in ("fasting", "747", "monday")):
        hook_vis = "rushing_calendar"
        exp_vis = "focus_battery_charge"
        before_lbl = "CONSTANT SNACKING + FOG"
        after_lbl = "MON & THU SUNNAH FAST CLARITY"
        stat_badge = "SELF-CONTROL & SHARP FOCUS"
        core_lesson = "Try gentle Monday-Thursday fasting to steady energy."
        hook_kicker = "MON & THU SUNNAH • TIRMIDHI 747"
        frame0_headline = "WHY MONDAY FASTING CLEARS BRAIN FOG"
        scene2_story = "The Prophet loved fasting Mondays and Thursdays so steady self-control stayed fresh all week."
        scene3_action = "Try one light Sunnah fast this week and watch afternoon focus clarify almost effortlessly."
    elif any(k in low for k in ("sujood", "prostration", "482")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "RACING STRESS & MENTAL NOISE"
        after_lbl = "CALM SUJOOD PARASYMPATHETIC RESET"
        stat_badge = "STRESS HORMONES DROP FAST"
        core_lesson = "Slow down in Sujood — let your mind exhale fully."
        hook_kicker = "ISLAMIC SCIENCE • MUSLIM 482"
        frame0_headline = "WHY SUJOOD LOWERS STRESS INSTANTLY"
        scene2_story = "A believer stands closest to Allah not while rushing, but resting forehead on earth."
        scene3_action = "Stay three extra slow breaths inside your next Sujood and feel racing stress melt."
    elif any(k in low for k in ("99:7", "zalzalah", "atom's weight")):
        hook_vis = "heavy_wall"
        exp_vis = "before_after_cards"
        before_lbl = "THINKING SMALL STEPS FAIL"
        after_lbl = "EVERY TINY GOOD DEED COUNTS"
        stat_badge = "ATOM'S WEIGHT IS RECORDED"
        core_lesson = "Never dismiss five quiet minutes — Allah sees every atom."
        hook_kicker = "EVERY STEP COUNTS • QUR'AN 99:7"
        frame0_headline = "NOT EVEN AN ATOM OF GOOD IS LOST"
        scene2_story = "You might overlook one quiet kindness, yet Allah records even an atom's weight forever."
        scene3_action = "Give just two honest minutes to good today instead of waiting for free hours."
    elif any(k in low for k in ("3 verified duas",)):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "1 AM OVERTHINKING SPIRAL"
        after_lbl = "3 AUTHENTIC PROPHETIC DUAS"
        stat_badge = "ANXIETY QUIETS FAST AT NIGHT"
        core_lesson = "Whisper these 3 verified Duas when night anxiety hits."
        hook_kicker = "NIGHT RELIEF • 3 VERIFIED DUAS"
        frame0_headline = "3 VERIFIED DUAS TO STOP OVERTHINKING"
        scene2_story = "When late-night thoughts won't quiet down, the Prophet gave real words that release worry."
        scene3_action = "Whisper one short Prophetic dua slowly tonight to turn vague dread into calm trust."
    elif any(k in low for k in ("worry", "overthinking", "6369", "laziness", "stuck")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "WORRY + GRIEF FREEZES ACTION"
        after_lbl = "DUA + ONE CALM 5-MIN START"
        stat_badge = "CALM MIND BREAKS THE FREEZE"
        core_lesson = "Name the worry in Dua, then take 1 tiny step."
        hook_kicker = "PROPHETIC DUA • BUKHARI 6369"
        frame0_headline = "THE DUA THAT BREAKS OVERTHINKING"
        scene2_story = "He sought refuge from worry, grief, and weakness together because anxious minds freeze action."
        scene3_action = "Name what worries you in dua first, then move just one finger toward work."
    elif any(k in low for k in ("21:87", "yunus")):
        hook_vis = "racing_mind"
        exp_vis = "before_after_cards"
        before_lbl = "TRAPPED IN HOPELESS DARKNESS"
        after_lbl = "HONEST SURRENDER & RELIEF"
        stat_badge = "DUA OF PROPHET YUNUS ANSWERED"
        core_lesson = "Own your weakness before Allah — relief finds you there."
        hook_kicker = "DUA OF YUNUS • QUR'AN 21:87"
        frame0_headline = "THE DUA WHISPERED IN TOTAL DARKNESS"
        scene2_story = "Trapped inside three layers of darkness, Yunus didn't bargain; he owned his weakness honestly."
        scene3_action = "Stop pretending you're fine tonight and whisper La ilaha illa Anta with open honesty."
    elif any(k in low for k in ("2594", "rifq", "gentleness")):
        hook_vis = "heavy_wall"
        exp_vis = "before_after_cards"
        before_lbl = "HARSH GUILT & SHAME SPIRALS"
        after_lbl = "GENTLE RIFQ ADORNS EVERYTHING"
        stat_badge = "KINDNESS GROWS LASTING CHANGE"
        core_lesson = "Speak to yourself with gentleness — harshness only breaks."
        hook_kicker = "GENTLENESS (RIFQ) • MUSLIM 2594"
        frame0_headline = "WHY GENTLENESS HEALS FASTER THAN GUILT"
        scene2_story = "Whenever gentleness enters a hard day, it softens tension that harshness only locks tighter."
        scene3_action = "Shame triggers fight-or-flight shutdown, while kind correction keeps your learning brain open for change."
    elif any(k in low for k in ("6412", "two blessings", "free time")):
        hook_vis = "phone_chaos"
        exp_vis = "before_after_cards"
        before_lbl = "SPARE TIME LOST TO SCROLLING"
        after_lbl = "HEALTH & QUIET TIME GUARDED"
        stat_badge = "PRICELESS BLESSINGS PROTECTED"
        core_lesson = "Guard your health and quiet spare minutes before both pass."
        hook_kicker = "TIME & HEALTH • BUKHARI 6412"
        frame0_headline = "2 PRICELESS GIFTS ALMOST ALL WASTE"
        scene2_story = "Most people only realize the value of quiet hours and health after losing both."
        scene3_action = "Claim fifteen screen-free minutes today for something real before tonight steals them silently."
    elif any(k in low for k in ("93:3", "ad-duha", "forgotten")):
        hook_vis = "racing_mind"
        exp_vis = "before_after_cards"
        before_lbl = "SILENT PAIN & LONELINESS"
        after_lbl = "ALLAH NEVER FORSOOK YOU"
        stat_badge = "STEADY HOPE RESTORED FAST"
        core_lesson = "Silent seasons aren't rejection — your Lord is still near."
        hook_kicker = "SURAH AD-DUHA • QUR'AN 93:3"
        frame0_headline = "WHEN YOU FEEL QUIETLY FORGOTTEN"
        scene2_story = "When revelation paused and silence felt scary, Surah Ad-Duha reminded him Allah stayed near."
        scene3_action = "Quiet seasons aren't abandonment; breathe steadily and walk one loyal step through the mist."
    elif any(k in low for k in ("73:6", "tahajjud", "late-night quiet")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "SCATTERED NOISY THOUGHTS"
        after_lbl = "10 QUIET MINUTES IN NIGHT PRAYER"
        stat_badge = "HEART ANCHORED & STEADY"
        core_lesson = "Rise for ten quiet night minutes to steady a scattered soul."
        hook_kicker = "TAHAJJUD CALM • QUR'AN 73:6"
        frame0_headline = "WHY NIGHT QUIET STEADIES YOUR MIND"
        scene2_story = "Standing quietly in deep night lowers outside noise so words finally match your heart."
        scene3_action = "Even five quiet night minutes rewire emotional overwhelm better than another hour of scrolling."
    elif any(k in low for k in ("1968", "body has a right", "cure burnout", "hustle burnout")):
        hook_vis = "heavy_wall"
        exp_vis = "focus_battery_charge"
        before_lbl = "NONSTOP HUSTLE & EXHAUSTION"
        after_lbl = "SOUL • BODY • FAMILY IN BALANCE"
        stat_badge = "SACRED REST CURES BURNOUT"
        core_lesson = "Honor your body's right to rest — balance pleases Allah."
        hook_kicker = "SACRED BALANCE • BUKHARI 1968"
        frame0_headline = "5 PROPHETIC HABITS CURE BURNOUT"
        scene2_story = "Even great devotion stops thriving when you starve rest, family warmth, and quiet sleep."
        scene3_action = "Honor one real pause today because sacred balance keeps your heart strong for years."
    elif any(k in low for k in ("2999", "two-way mindset", "shukr and sabr")):
        hook_vis = "racing_mind"
        exp_vis = "before_after_cards"
        before_lbl = "BROKEN BY UNEXPECTED TRIALS"
        after_lbl = "GRATEFUL IN EASE • STEADY IN PAIN"
        stat_badge = "UNBREAKABLE BELIEVER MINDSET"
        core_lesson = "Everything turns good when answered with Shukr or Sabr."
        hook_kicker = "MUSLIM 2999 • SHUKR & SABR"
        frame0_headline = "HOW BOTH EASE & TRIALS HEAL YOU"
        scene2_story = "Nothing leaves a believer stranded when gladness turns to gratitude and pain turns to patience."
        scene3_action = "Greet good news with Alhamdulillah and sudden delays with calm Sabr to stay unshakeable."
    elif any(k in low for k in ("2:271", "secret charity")):
        hook_vis = "comparison_scroll"
        exp_vis = "before_after_cards"
        before_lbl = "EXHAUSTED CHASING APPLAUSE"
        after_lbl = "HIDDEN CHARITY HEALS SINCERITY"
        stat_badge = "DEEP INNER PEACE UNLOCKED"
        core_lesson = "Give quietly when nobody watches — your heart grows free."
        hook_kicker = "SECRET CHARITY • QUR'AN 2:271"
        frame0_headline = "WHY HIDDEN KINDNESS HEALS DEEPER"
        scene2_story = "Giving quietly while nobody applauds strips away ego and reveals who you truly serve."
        scene3_action = "Do one hidden kindness this week and feel deep unshakeable peace replace validation hunger."
    elif any(k in low for k in ("bukhari 52", "one organ", "mudghah")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "CHASING SURFACE FIXES ONLY"
        after_lbl = "HEALING THE HEART HEALS ALL"
        stat_badge = "HEART-BRAIN CALM ALIGNED"
        core_lesson = "Cleanse your heart first and your entire life steadies."
        hook_kicker = "ISLAMIC SCIENCE • BUKHARI 52"
        frame0_headline = "1 ORGAN SHAPES YOUR WHOLE BODY"
        scene2_story = "Chasing surface fixes fails when the inner heart carries hidden bitterness, rush, or envy."
        scene3_action = "Protect what feeds your heart today because inner stillness quietly aligns your whole body."
    elif any(k in low for k in ("94:5", "with hardship", "ease", "sharh")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "PANIC SEES ONLY WALLS"
        after_lbl = "EASE IS ALREADY WITH HARDSHIP"
        stat_badge = "HOPE CALMS STRESS SIGNALS"
        core_lesson = "Look closely — ease is planted inside the trial."
        hook_kicker = "SURAH ASH-SHARH • QUR'AN 94:5-6"
        frame0_headline = "EASE COMES WITH HARDSHIP, NOT AFTER"
        scene2_story = "Notice the Qur'an wrote with hardship comes ease, meaning relief grows inside the storm."
        scene3_action = "Look for one small mercy sitting inside today's mess and watch panic loosen fast."
    elif any(k in low for k in ("shukr", "gratitude", "14:7", "ibrahim")):
        hook_vis = "comparison_scroll"
        exp_vis = "brain_wave_calm"
        before_lbl = "BRAIN HUNTS WHAT IS MISSING"
        after_lbl = "DAILY SHUKR REWIRES PEACE"
        stat_badge = "GRATITUDE SHIFTS YOUR FOCUS"
        core_lesson = "Name 3 quiet blessings tonight & say Alhamdulillah."
        hook_kicker = "SHUKR SCIENCE • QUR'AN 14:7"
        frame0_headline = "HOW GRATITUDE REWIRES A STRESSED BRAIN"
        scene2_story = "Gratitude doesn't ignore problems; it trains your eyes to spot steady blessings still working."
        scene3_action = "Name three quiet gifts before sleep tonight to literally rewire stress into deep contentment."
    elif any(k in low for k in ("13:11", "inner change")):
        hook_vis = "rushing_calendar"
        exp_vis = "before_after_cards"
        before_lbl = "WAITING FOR LUCK TO CHANGE"
        after_lbl = "INNER HABIT SHIFT FIRST"
        stat_badge = "REAL TRANSFORMATION BEGINS"
        core_lesson = "Start changing small inner habits and watch Allah shift outcomes."
        hook_kicker = "INNER CHANGE • QUR'AN 13:11"
        frame0_headline = "STOP WAITING — CHANGE STARTS INSIDE"
        scene2_story = "Outside doors rarely shift permanently while our inner habits stay chained to yesterday's autopilot."
        scene3_action = "Shift one private daily habit first and watch outer circumstances open around your steadiness."
    elif any(k in low for k in ("13:28", "dhikr", "restless", "6407")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "QUIET ROOM, LOUD MIND"
        after_lbl = "RHYTHMIC DHIKR SETTLES HEART"
        stat_badge = "RACING THOUGHTS -> STILLNESS"
        core_lesson = "Pause for 60 seconds of quiet Dhikr today."
        hook_kicker = "DHIKR SCIENCE • QUR'AN 13:28"
        frame0_headline = "WHY YOUR MIND STAYS LOUD UNTIL DHIKR"
        scene2_story = "An anxious mind keeps sprinting until steady remembrance gives your heart an anchor again."
        scene3_action = "Slow your breathing with thirty calm SubhanAllah phrases right now and feel racing noise drop."
    elif any(k in low for k in ("comparison", "2963", "social media")):
        hook_vis = "comparison_scroll"
        exp_vis = "before_after_cards"
        before_lbl = "SCROLLING HIGHLIGHT REELS"
        after_lbl = "GROUNDING IN GRATITUDE"
        stat_badge = "ENVY FADES -> CONTENTMENT"
        core_lesson = "Look at what you have — stop measuring online."
        hook_kicker = "ENVY CURE • SAHIH MUSLIM 2963"
        frame0_headline = "HOW SCROLLING STEALS YOUR JOY"
        scene2_story = "Measuring upward breeds silent resentment, while looking with gratitude restores joy right where you stand."
        scene3_action = "Mute two comparison accounts today and notice real peace return to your ordinary evening."
    elif any(k in low for k in ("istiqamah", "6464", "small daily", "99:7", "atom")):
        hook_vis = "heavy_wall"
        exp_vis = "focus_battery_charge"
        before_lbl = "BIG BURST -> THURSDAY BURNOUT"
        after_lbl = "SMALL DAILY ISTIQAMAH"
        stat_badge = "TINY CONSISTENT STEPS COMPOUND"
        core_lesson = "Keep 1 tiny good habit alive every single day."
        hook_kicker = "ISTIQAMAH • BUKHARI 6464"
        frame0_headline = "WHY 1 TINY HABIT BEATS BIG GOALS"
        scene2_story = "Huge weekend promises crash by Thursday, while small steady acts quietly shape a lifetime."
        scene3_action = "Shrink your goal to two calm minutes today so you never break your chain."
    elif any(k in low for k in ("niyyah", "bukhari 1", "intention")):
        hook_vis = "phone_chaos"
        exp_vis = "before_after_cards"
        before_lbl = "BUSY HOURS ON AUTOPILOT"
        after_lbl = "3-SECOND SINCERE NIYYAH"
        stat_badge = "ORDINARY WORK -> PURPOSE"
        core_lesson = "Pause 3 seconds to renew your Niyyah before starting."
        hook_kicker = "NIYYAH • SAHIH AL-BUKHARI #1"
        frame0_headline = "THE 3-SECOND PAUSE BREAKS AUTOPILOT"
        scene2_story = "Two identical hours carry totally different weight depending purely on who you intend first."
        scene3_action = "Pause three quiet seconds before opening work today and gift that effort to Allah."
    elif any(k in low for k in ("smile", "1956", "charity")):
        hook_vis = "racing_mind"
        exp_vis = "brain_wave_calm"
        before_lbl = "TENSE FACES & DAILY STRESS"
        after_lbl = "ONE SINCERE SMILE = CHARITY"
        stat_badge = "CALMS TWO MINDS AT ONCE"
        core_lesson = "Offer one genuine warm smile today as charity."
        hook_kicker = "DAILY CHARITY • TIRMIDHI 1956"
        frame0_headline = "1 SMILE CALMS 2 BRAINS AT ONCE"
        scene2_story = "Charity doesn't start with money; the Prophet counted one warm genuine smile among gifts."
        scene3_action = "One sincere smile calms tense mirror neurons in both your brain and someone else's."
    elif any(k in low for k in ("tawakkul", "65:3", "hasbunallah", "3:173", "2:286", "overburdened", "letting go")):
        hook_vis = "racing_mind"
        exp_vis = "before_after_cards"
        before_lbl = "TRYING TO CONTROL OUTCOMES"
        after_lbl = "HONEST EFFORT + PURE TAWAKKUL"
        stat_badge = "MENTAL WEIGHT RELEASED"
        core_lesson = "Give your honest effort — trust Allah with results."
        hook_kicker = "TAWAKKUL • SURAH AT-TALAQ & ALI 'IMRAN"
        frame0_headline = "LETTING GO MELTS MENTAL EXHAUSTION"
        scene2_story = "Trusting Allah doesn't mean sitting passive; it means releasing outcome panic after honest effort."
        scene3_action = "Do today's clean piece of work, hand tomorrow back to Allah, and breathe easy."
    elif any(k in low for k in ("2:153", "sabr", "salah", "5 brief")):
        hook_vis = "rushing_calendar"
        exp_vis = "brain_wave_calm"
        before_lbl = "NONSTOP GRIND -> BURNOUT"
        after_lbl = "5 DAILY PRAYER PAUSES"
        stat_badge = "BUILT-IN STRESS INTERRUPTER"
        core_lesson = "Treat every Salah as a sacred pause for your mind."
        hook_kicker = "SABR & SALAH • QUR'AN 2:153"
        frame0_headline = "5 PRAYER PAUSES STOP DAILY BURNOUT"
        scene2_story = "Allah placed five daily prayer stops inside a busy day so exhaustion never compounds."
        scene3_action = "Walk slowly into your next Salah like a built-in sanctuary breaking work tension fast."
    elif any(k in low for k in ("tongue", "speak good", "6018", "silent", "concern you", "2317", "25:63")):
        hook_vis = "phone_chaos"
        exp_vis = "before_after_cards"
        before_lbl = "REACTING TO EVERY ARGUMENT"
        after_lbl = "DELIBERATE SILENCE & DIGNITY"
        stat_badge = "PROTECTED MENTAL ENERGY"
        core_lesson = "Speak good or keep silent — guard your peace."
        hook_kicker = "PEACE RULE • GUARD WORDS & FOCUS"
        frame0_headline = "WHY SAYING LESS PROTECTS YOUR FOCUS"
        scene2_story = "Every petty argument drains focus you could invest in building real peace at home."
        scene3_action = "Let one unnecessary debate pass unanswered today and guard calm energy for what matters."

    # Allow explicit override from topic_meta / dalil ONLY if genuinely custom (never stale/truncated!)
    custom_acts = meta.get("story_acts") if isinstance(meta.get("story_acts"), dict) else {}
    recent_props = get_recently_used_props(history_file=history_file, lookback=5)
    topic_props = resolve_video_topic_props(
        topic_meta=meta,
        scenes_meta=scenes_meta,
        recently_used_props=recent_props,
    )
    raw_custom_kicker = str(custom_acts.get("hook_kicker") or "").strip()
    use_custom_kicker = (
        bool(raw_custom_kicker)
        and "..." not in raw_custom_kicker
        and raw_custom_kicker.upper() != "STOP & NOTICE THIS"
        and raw_custom_kicker.upper() != frame0_headline.upper()
        and len(raw_custom_kicker) <= 36
    )
    raw_custom_f0 = str(custom_acts.get("frame0_headline") or "").strip()
    use_custom_f0 = bool(raw_custom_f0) and "..." not in raw_custom_f0 and raw_custom_f0.upper() != hook_kicker.upper()
    return {
        "hook_visual": str(custom_acts.get("hook_visual") or hook_vis),
        "explainer_visual": str(custom_acts.get("explainer_visual") or exp_vis),
        "hook_kicker": raw_custom_kicker.upper() if use_custom_kicker else hook_kicker,
        "frame0_headline": raw_custom_f0.upper() if use_custom_f0 else frame0_headline,
        "before_label": str(custom_acts.get("before_label") or before_lbl),
        "after_label": str(custom_acts.get("after_label") or after_lbl),
        "stat_badge": str(custom_acts.get("stat_badge") or stat_badge),
        "core_lesson": str(custom_acts.get("core_lesson") or core_lesson),
        "scene2_story": str(custom_acts.get("scene2_story") or scene2_story),
        "scene3_action": str(custom_acts.get("scene3_action") or scene3_action),
        "act1_prop": str(custom_acts.get("act1_prop") or topic_props["act1_prop"]),
        "act3_prop": str(custom_acts.get("act3_prop") or topic_props["act3_prop"]),
        "act4_prop": str(custom_acts.get("act4_prop") or topic_props["act4_prop"]),
        "fallback_props": [topic_props["act1_prop"], topic_props["act3_prop"], topic_props["act4_prop"]],
        "ab_choice": resolve_ab_reflection_choice(meta, scenes_meta),
    }


# ---------------------------------------------------------------------------
# Reusable HTML5 Canvas JS Library for Act 1 Hook & Act 3 Animated Explainers
# Styled dynamically via a theme palette dict (`{bgCard, border, ink, muted, accent, warn, good, light}`)
# so every one of the 6 formats keeps its 100% distinct visual identity!
# ---------------------------------------------------------------------------

STORY_ACTS_JS = r"""
function clamp01(x) { return Math.min(Math.max(x, 0), 1); }
function easeOutCubic(x) { const c = clamp01(x); return 1 - Math.pow(1 - c, 3); }
function easeInOutQuad(x) { const c = clamp01(x); return c < 0.5 ? 2*c*c : 1 - Math.pow(-2*c + 2, 2)/2; }
function springOut(x) {
  const c = clamp01(x);
  if (c === 0 || c === 1) return c;
  return 1 + Math.pow(2, -9 * c) * Math.sin((c * 10 - 0.75) * (2 * Math.PI / 3)) * -0.78;
}

// Preload episode's 3 topic-specific studio-lit 3D assets (act1_prop, act3_prop, act4_prop)
window._propSprites = window._propSprites || {};
(function initEpisodeProps() {
  if (typeof CFG === 'undefined' || !CFG || !CFG.prop_kit) return;
  const entries = Object.entries(CFG.prop_kit);
  if (!entries.length) return;
  const p = Promise.all(entries.map(([name, uri]) => new Promise((res) => {
    const im = new Image();
    im.onload = () => { window._propSprites[name] = im; res(); };
    im.onerror = () => { window._propSprites[name] = null; res(); };
    im.src = uri;
  })));
  window._assetsReady = window._assetsReady ? Promise.all([window._assetsReady, p]) : p;
})();

function _propRoundRect(ctx, x, y, w, h, r) {
  const rad = Math.min(r, w * 0.5, h * 0.5);
  ctx.beginPath();
  ctx.moveTo(x + rad, y);
  ctx.lineTo(x + w - rad, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rad);
  ctx.lineTo(x + w, y + h - rad);
  ctx.quadraticCurveTo(x + w, y + h, x + w - rad, y + h);
  ctx.lineTo(x + rad, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - rad);
  ctx.lineTo(x, y + rad);
  ctx.quadraticCurveTo(x, y, x + rad, y);
  ctx.closePath();
}

function draw3DTopicProp(ctx, propName, cx, cy, maxW, maxH, lt, t, pal) {
  const im = window._propSprites && window._propSprites[propName];
  if (!im || !im.width || !im.height) return false;
  const pop = springOut(clamp01(lt / 0.24));
  const bob = Math.sin(t * 2.15) * 6.5;
  const tilt = Math.sin(t * 1.35) * 0.018;
  const aspect = im.height / im.width;
  let dw = maxW, dh = maxW * aspect;
  if (dh > maxH) { dh = maxH; dw = maxH / aspect; }
  const isFreshFlux = String(propName || '').startsWith('fresh_');

  ctx.save();
  ctx.translate(cx, cy + bob);
  ctx.rotate(tilt);
  ctx.scale(Math.max(pop, 0.01), Math.max(pop, 0.01));

  // Soft radial studio aura behind the focal artwork
  const auraR = Math.max(dw, dh) * 0.64;
  const ag = ctx.createRadialGradient(0, 0, auraR * 0.1, 0, 0, auraR);
  ag.addColorStop(0, pal.light ? 'rgba(255,250,235,0.56)' : 'rgba(244,201,93,0.32)');
  ag.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = ag;
  ctx.beginPath(); ctx.arc(0, 0, auraR, 0, Math.PI * 2); ctx.fill();

  if (isFreshFlux) {
    // Studio v16: Render fresh per-episode FLUX artwork as a luxury floating 3D rounded editorial card
    // with smooth Ken Burns zoom, subtle inner vignette, and glowing metallic/cream rim!
    const r = Math.min(26, Math.min(dw, dh) * 0.12);
    const x0 = -dw * 0.5, y0 = -dh * 0.5;
    // Outer drop shadow card base
    ctx.save();
    ctx.shadowColor = pal.light ? 'rgba(15,30,46,0.36)' : 'rgba(0,0,0,0.68)';
    ctx.shadowBlur = 32; ctx.shadowOffsetX = 6; ctx.shadowOffsetY = 16;
    ctx.fillStyle = pal.light ? '#FAF6EB' : '#121826';
    _propRoundRect(ctx, x0, y0, dw, dh, r);
    ctx.fill();
    ctx.restore();

    // Clipped artwork with gentle Ken Burns zoom (1.00 -> 1.09) + micro parallax drift
    ctx.save();
    _propRoundRect(ctx, x0, y0, dw, dh, r);
    ctx.clip();
    const kbZoom = 1.0 + clamp01(lt) * 0.09;
    const kbPanX = Math.sin(t * 0.65) * dw * 0.02;
    const kbPanY = Math.cos(t * 0.55) * dh * 0.015;
    const drawW = dw * kbZoom, drawH = dh * kbZoom;
    ctx.drawImage(im, -drawW * 0.5 + kbPanX, -drawH * 0.5 + kbPanY, drawW, drawH);
    // Subtle studio edge vignette for depth
    const vg = ctx.createRadialGradient(0, 0, Math.min(dw, dh) * 0.34, 0, 0, Math.max(dw, dh) * 0.72);
    vg.addColorStop(0, 'rgba(0,0,0,0)');
    vg.addColorStop(1, 'rgba(6,10,18,0.28)');
    ctx.fillStyle = vg;
    ctx.fillRect(x0, y0, dw, dh);
    ctx.restore();

    // Crisp luminous rim border
    ctx.strokeStyle = pal.light ? 'rgba(250,246,235,0.94)' : (pal.accent || 'rgba(244,201,93,0.78)');
    ctx.lineWidth = pal.light ? 4.5 : 3.0;
    _propRoundRect(ctx, x0, y0, dw, dh, r);
    ctx.stroke();
  } else {
    // Transparent studio-lit 3D paper-cutout sprite with directional drop shadow
    ctx.shadowColor = pal.light ? 'rgba(15,30,46,0.34)' : 'rgba(0,0,0,0.62)';
    ctx.shadowBlur = 28; ctx.shadowOffsetX = 8; ctx.shadowOffsetY = 16;
    ctx.drawImage(im, -dw * 0.5, -dh * 0.5, dw, dh);
  }
  ctx.restore();
  return true;
}

function isArabicWordToken(tok) {
  return /[\u0621-\u064A\u0671-\u06D3]/.test(tok || '');
}

function buildArabicKaraokeHTML(arabicText, prefix, cls) {
  const raw = String(arabicText || '').split(/\s+/).filter(Boolean);
  let idx = 0;
  const parts = raw.map((tok) => {
    if (isArabicWordToken(tok)) {
      const html = `<span class="${cls}" id="${prefix}_${idx}">${tok}</span>`;
      idx++;
      return html;
    }
    return `<span class="${cls}-punct">${tok}</span>`;
  });
  return { html: parts.join(' '), count: idx };
}

function updateArabicKaraokeAt(t, arWin, wordCount, prefix, cls, fallbackLocalT) {
  if (!wordCount || wordCount <= 0) return -1;
  let activeIdx = -1;
  const wts = (arWin && Array.isArray(arWin.word_timings) && arWin.word_timings.length > 0)
    ? arWin.word_timings
    : null;

  if (wts) {
    let rawIdx = -1;
    for (let k = 0; k < wts.length; k++) {
      if (t >= (wts[k].s - 0.04)) rawIdx = k;
    }
    if (rawIdx >= 0) {
      if (wts.length === wordCount) {
        activeIdx = rawIdx;
      } else {
        activeIdx = Math.min(Math.floor((rawIdx / wts.length) * wordCount), wordCount - 1);
      }
    }
  } else {
    activeIdx = Math.min(Math.floor(clamp01(fallbackLocalT) * wordCount), wordCount - 1);
  }

  for (let i = 0; i < wordCount; i++) {
    const el = document.getElementById(prefix + '_' + i);
    if (!el) continue;
    el.className = cls + (i === activeIdx ? ' lit' : (i < activeIdx ? ' past' : ''));
  }
  return activeIdx;
}

function animateActCard(el, show, localT, actDurSec, centeredX = true) {
  if (!el) return;
  if (!show) {
    el.style.display = 'none';
    el.style.opacity = '0';
    return;
  }
  const dur = Math.max(actDurSec || 4.0, 0.8);
  const elap = Math.max(localT * dur, 0);
  const rem = Math.max((1 - localT) * dur, 0);
  const inU = clamp01(elap / 0.55);
  const outU = clamp01(rem / 0.32);
  const sc = 0.88 + 0.12 * springOut(inU);
  const dy = (1 - easeOutCubic(inU)) * 22;
  const op = Math.min(easeOutCubic(inU), outU);
  el.style.display = el.dataset.displayMode || 'block';
  el.style.opacity = String(op.toFixed(3));
  const tx = centeredX ? 'translateX(-50%) ' : '';
  el.style.transform = `${tx}translateY(${dy.toFixed(1)}px) scale(${sc.toFixed(3)})`;
}

function computeFourActTiming(cfg) {
  const total = Math.max(cfg.total_dur || 30, 6);
  const ar = cfg.arabic_window;
  let arStart, arEnd;
  if (ar && ar.end > ar.start) {
    arStart = ar.start;
    arEnd = ar.end;
  } else {
    arStart = total * 0.22;
    arEnd = total * 0.46;
  }
  const rem = Math.max(total - arEnd, 3.5);
  let climaxStart = arEnd + rem * 0.66;
  // Snap Act 4 Climax cleanly to the start of the final spoken scene when sensible!
  if (cfg.scenes && cfg.scenes.length >= 3) {
    const lastSc = cfg.scenes[cfg.scenes.length - 1];
    if (lastSc && lastSc.start >= arEnd + 2.2 && lastSc.start <= total - 2.6) {
      climaxStart = lastSc.start;
    }
  }
  return { arStart, arEnd, climaxStart, total };
}

function getCurrentAct(t, acts) {
  if (t < acts.arStart - 0.05) {
    return { name: 'HOOK', num: 1, localT: Math.min(Math.max(t / Math.max(acts.arStart, 0.5), 0), 1) };
  }
  if (t <= acts.arEnd + 0.14) {
    return { name: 'DALIL', num: 2, localT: Math.min(Math.max((t - acts.arStart) / Math.max(acts.arEnd - acts.arStart, 0.5), 0), 1) };
  }
  if (t < acts.climaxStart - 0.04) {
    return { name: 'EXPLAINER', num: 3, localT: Math.min(Math.max((t - acts.arEnd) / Math.max(acts.climaxStart - acts.arEnd, 0.5), 0), 1) };
  }
  return { name: 'CLIMAX', num: 4, localT: Math.min(Math.max((t - acts.climaxStart) / Math.max(acts.total - acts.climaxStart, 0.5), 0), 1) };
}

function _drawHookPill(ctx, text, y, sc, bg, fg) {
  ctx.save();
  ctx.font = `900 ${14 * sc}px 'Segoe UI', sans-serif`;
  const tw = Math.max(150 * sc, ctx.measureText(text).width + 34 * sc);
  ctx.fillStyle = bg;
  ctx.beginPath();
  ctx.roundRect(-tw * 0.5, y - 15 * sc, tw, 30 * sc, 999);
  ctx.fill();
  ctx.fillStyle = fg;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 0, y + 1 * sc);
  ctx.restore();
}

function drawAct1HookVisual(ctx, kind, cx, cy, scale, lt, t, pal) {
  const mode = (typeof CFG !== 'undefined' && CFG && CFG.mode) ? String(CFG.mode) : '';
  const act1Prop = (typeof CFG !== 'undefined' && CFG && CFG.story_acts && CFG.story_acts.act1_prop) || '';
  const story = (typeof CFG !== 'undefined' && CFG && CFG.story_acts) || {};
  const kicker = String(story.hook_kicker || story.before_label || 'PAUSE & REFLECT').replace('->', '→').slice(0, 34);
  const sc = scale;

  // =========================================================================
  // P1: islamic_nature_transform — Panoramic Botanical Archway Editorial Frame
  // =========================================================================
  if (mode === 'islamic_nature_transform') {
    ctx.save();
    ctx.translate(cx, cy);
    const aw = 340 * sc, ah = 270 * sc;
    // Warm sunlit halo behind botanical arch
    const hg = ctx.createRadialGradient(0, -10 * sc, 20 * sc, 0, -10 * sc, aw * 0.72);
    hg.addColorStop(0, 'rgba(253, 224, 71, 0.34)');
    hg.addColorStop(1, 'rgba(253, 224, 71, 0)');
    ctx.fillStyle = hg;
    ctx.beginPath(); ctx.arc(0, -10 * sc, aw * 0.72, 0, Math.PI * 2); ctx.fill();

    // Islamic dome-top arch clip frame (totally different from square box!)
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(-aw * 0.5, ah * 0.46);
    ctx.lineTo(-aw * 0.5, -ah * 0.08);
    ctx.arc(0, -ah * 0.08, aw * 0.5, Math.PI, 0, false);
    ctx.lineTo(aw * 0.5, ah * 0.46);
    ctx.closePath();
    ctx.fillStyle = 'rgba(250, 246, 235, 0.14)';
    ctx.fill();
    ctx.clip();
    const im = act1Prop && window._propSprites && window._propSprites[act1Prop];
    if (im && im.width && im.height) {
      const kb = 1.04 + clamp01(lt) * 0.08;
      const aspect = im.height / im.width;
      let dw = aw * kb, dh = dw * aspect;
      if (dh < ah * kb) { dh = ah * kb; dw = dh / aspect; }
      ctx.drawImage(im, -dw * 0.5, -dh * 0.5 - 6 * sc, dw, dh);
    }
    ctx.restore();

    // Crisp cream & gold double arch stroke
    ctx.strokeStyle = '#FAF6EB';
    ctx.lineWidth = 4 * sc;
    ctx.beginPath();
    ctx.moveTo(-aw * 0.5, ah * 0.46);
    ctx.lineTo(-aw * 0.5, -ah * 0.08);
    ctx.arc(0, -ah * 0.08, aw * 0.5, Math.PI, 0, false);
    ctx.lineTo(aw * 0.5, ah * 0.46);
    ctx.closePath();
    ctx.stroke();

    // Terracotta editorial ribbon bar anchored cleanly to bottom of arch
    ctx.fillStyle = '#B85A3A';
    _propRoundRect(ctx, -aw * 0.44, ah * 0.38, aw * 0.88, 36 * sc, 8 * sc);
    ctx.fill();
    ctx.fillStyle = '#FAF6EB';
    ctx.font = `900 ${14 * sc}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(kicker, 0, ah * 0.38 + 18 * sc, aw * 0.80);
    ctx.restore();
    return;
  }

  // =========================================================================
  // P2: islamic_luminous_sky — Celestial Prayer-Time Horizon Sun-Arc Compass
  // =========================================================================
  if (mode === 'islamic_luminous_sky') {
    ctx.save();
    ctx.translate(cx, cy + 28 * sc);
    const R = 195 * sc;
    // Translucent golden celestial sun-arc spanning across the sky
    ctx.strokeStyle = 'rgba(253, 230, 138, 0.35)';
    ctx.lineWidth = 2.5 * sc;
    ctx.setLineDash([7 * sc, 7 * sc]);
    ctx.beginPath(); ctx.arc(0, 42 * sc, R, Math.PI * 1.05, Math.PI * 1.95); ctx.stroke();
    ctx.setLineDash([]);

    // Active progress arc sweeping along the horizon
    const sweepEnd = Math.PI * (1.08 + clamp01(lt) * 0.80);
    ctx.strokeStyle = '#FDE68A';
    ctx.lineWidth = 4 * sc;
    ctx.beginPath(); ctx.arc(0, 42 * sc, R, Math.PI * 1.05, sweepEnd); ctx.stroke();

    // 5 luminous prayer-time star nodes along the arc
    const times = ['FAJR', 'DHUHR', 'ASR', 'MAGHRIB', 'ISHA'];
    times.forEach((lbl, idx) => {
      const ang = Math.PI * (1.10 + (idx / 4) * 0.80);
      const nx = Math.cos(ang) * R;
      const ny = 42 * sc + Math.sin(ang) * R;
      const active = ang <= sweepEnd + 0.05;
      ctx.fillStyle = active ? '#FDE68A' : 'rgba(255,255,255,0.35)';
      ctx.beginPath(); ctx.arc(nx, ny, (active ? 7 : 4.5) * sc, 0, Math.PI * 2); ctx.fill();
      ctx.font = `800 ${11 * sc}px 'Segoe UI', sans-serif`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(lbl, nx * 1.14, 42 * sc + Math.sin(ang) * (R + 22 * sc));
    });

    // Centered circular medallion inside the celestial arc (no square box!)
    if (act1Prop && window._propSprites && window._propSprites[act1Prop]) {
      draw3DTopicProp(ctx, act1Prop, 0, -26 * sc, 178 * sc, 178 * sc, lt, t, pal);
    }
    // Horizontal golden hairline + sleek subtitle
    ctx.strokeStyle = 'rgba(253,230,138,0.45)';
    ctx.lineWidth = 1.5 * sc;
    ctx.beginPath(); ctx.moveTo(-140 * sc, 82 * sc); ctx.lineTo(140 * sc, 82 * sc); ctx.stroke();
    ctx.fillStyle = '#FEF3C7';
    ctx.font = `800 ${15 * sc}px 'Georgia', serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(kicker, 0, 104 * sc, 340 * sc);
    ctx.restore();
    return;
  }

  // =========================================================================
  // P4: islamic_gold_visualizer — Full 360° Luxury 24k Gold Audio Mandala
  // (ZERO stickers, ZERO boxes — pure sacred gold frequency spectrum!)
  // =========================================================================
  if (mode === 'islamic_gold_visualizer') {
    ctx.save();
    ctx.translate(cx, cy);
    const rmsArr = (typeof CFG !== 'undefined' && CFG && Array.isArray(CFG.rms)) ? CFG.rms : [];
    const fIdx = Math.min(Math.floor(t * ((CFG && CFG.fps) || 24)), Math.max(rmsArr.length - 1, 0));
    const amp = rmsArr.length ? Number(rmsArr[fIdx] || 0.35) : (0.35 + 0.25 * Math.abs(Math.sin(t * 4.2)));

    // Rotating 8-point Islamic geometric octagram (Rub el Hizb) in 24k gold
    ctx.save();
    ctx.rotate(t * 0.14);
    const octR = 132 * sc;
    ctx.strokeStyle = 'rgba(212, 175, 55, 0.42)';
    ctx.lineWidth = 2.2 * sc;
    for (let k = 0; k < 2; k++) {
      ctx.save();
      ctx.rotate((k * Math.PI) / 4);
      ctx.strokeRect(-octR * 0.72, -octR * 0.72, octR * 1.44, octR * 1.44);
      ctx.restore();
    }
    ctx.restore();

    // 64-bar 360° voice-reactive golden sunburst equalizer
    const bars = 64;
    const baseR = 96 * sc;
    for (let i = 0; i < bars; i++) {
      const ang = (i / bars) * Math.PI * 2 - Math.PI * 0.5;
      const wave = Math.abs(Math.sin(i * 0.55 + t * 5.2)) * 0.65 + Math.abs(Math.cos(i * 0.28 - t * 3.1)) * 0.35;
      const len = (18 + wave * (52 + amp * 58)) * sc;
      const x1 = Math.cos(ang) * baseR, y1 = Math.sin(ang) * baseR;
      const x2 = Math.cos(ang) * (baseR + len), y2 = Math.sin(ang) * (baseR + len);
      ctx.strokeStyle = i % 2 === 0 ? '#F4C95D' : 'rgba(244, 201, 93, 0.58)';
      ctx.lineWidth = 3.2 * sc;
      ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    }

    // Center dark obsidian medallion with gleaming 24k gold rim & Surah citation
    ctx.fillStyle = '#090B10';
    ctx.strokeStyle = '#F4C95D';
    ctx.lineWidth = 3.2 * sc;
    ctx.beginPath(); ctx.arc(0, 0, baseR - 6 * sc, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    const cit = String((CFG && CFG.dalil && CFG.dalil.citation) || 'QUR\'AN WISDOM').toUpperCase();
    ctx.fillStyle = '#F4C95D';
    ctx.font = `900 ${16 * sc}px 'Georgia', serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('✦  LISTEN  ✦', 0, -24 * sc);
    ctx.fillStyle = '#FFFBEB';
    ctx.font = `900 ${18 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText(cit, 0, 8 * sc, (baseR - 20 * sc) * 1.8);
    ctx.fillStyle = 'rgba(244, 201, 93, 0.78)';
    ctx.font = `700 ${12 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText(kicker.slice(0, 24), 0, 36 * sc, (baseR - 20 * sc) * 1.8);
    ctx.restore();
    return;
  }

  // =========================================================================
  // P5: islamic_particle_map — Pure Bioluminescent Neural Constellation Graph
  // (ZERO stickers, ZERO boxes — animated glowing synaptic network!)
  // =========================================================================
  if (mode === 'islamic_particle_map') {
    ctx.save();
    ctx.translate(cx, cy);
    const nodes = [];
    const N = 16;
    for (let i = 0; i < N; i++) {
      const ring = i < 6 ? 78 * sc : 158 * sc;
      const baseA = (i / (i < 6 ? 6 : 10)) * Math.PI * 2 + (i < 6 ? t * 0.22 : -t * 0.14);
      const nx = Math.cos(baseA) * ring + Math.sin(t * 1.7 + i) * 10 * sc;
      const ny = Math.sin(baseA) * (ring * 0.72) + Math.cos(t * 1.4 + i) * 10 * sc;
      nodes.push({ x: nx, y: ny, inner: i < 6 });
    }
    // Glowing synaptic connections
    for (let i = 0; i < N; i++) {
      for (let j = i + 1; j < N; j++) {
        const dx = nodes[i].x - nodes[j].x, dy = nodes[i].y - nodes[j].y;
        const dist = Math.hypot(dx, dy);
        if (dist < 145 * sc) {
          const al = (1 - dist / (145 * sc)) * 0.48;
          ctx.strokeStyle = (i + j) % 3 === 0 ? `rgba(56, 189, 248, ${al})` : `rgba(52, 211, 153, ${al})`;
          ctx.lineWidth = 1.6 * sc;
          ctx.beginPath(); ctx.moveTo(nodes[i].x, nodes[i].y); ctx.lineTo(nodes[j].x, nodes[j].y); ctx.stroke();
        }
      }
    }
    // Pulsing neural core & nodes
    const corePulse = 24 * sc + Math.sin(t * 4) * 5 * sc;
    const cg = ctx.createRadialGradient(0, 0, 2, 0, 0, corePulse * 2.4);
    cg.addColorStop(0, 'rgba(56, 189, 248, 0.85)');
    cg.addColorStop(1, 'rgba(56, 189, 248, 0)');
    ctx.fillStyle = cg;
    ctx.beginPath(); ctx.arc(0, 0, corePulse * 2.4, 0, Math.PI * 2); ctx.fill();
    nodes.forEach((nd, i) => {
      const r = (nd.inner ? 6.5 : 4.5) * sc * (0.85 + 0.25 * Math.sin(t * 4 + i));
      ctx.fillStyle = nd.inner ? '#38BDF8' : '#34D399';
      ctx.beginPath(); ctx.arc(nd.x, nd.y, r, 0, Math.PI * 2); ctx.fill();
    });

    // Monospace scientific HUD telemetry readout (no rounded pill!)
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.55)';
    ctx.lineWidth = 1.5 * sc;
    ctx.strokeRect(-185 * sc, 136 * sc, 370 * sc, 34 * sc);
    ctx.fillStyle = '#7DD3FC';
    ctx.font = `700 ${13 * sc}px 'Consolas', 'Courier New', monospace`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(`[ NEURAL SIGNAL :: ${kicker.slice(0, 22)} ]`, 0, 153 * sc, 355 * sc);
    ctx.restore();
    return;
  }

  // =========================================================================
  // P6: islamic_cinematic_metaphor — Anamorphic 2.39:1 Documentary Film Frame
  // =========================================================================
  if (mode === 'islamic_cinematic_metaphor') {
    ctx.save();
    ctx.translate(cx, cy);
    const fw = 450 * sc, fh = 228 * sc;
    // Widescreen letterbox frame with subtle dark film border
    ctx.fillStyle = 'rgba(8, 12, 20, 0.72)';
    ctx.fillRect(-fw * 0.5, -fh * 0.5, fw, fh);

    // Inside widescreen cinema frame: full-bleed artwork or atmospheric horizon
    ctx.save();
    ctx.beginPath(); ctx.rect(-fw * 0.5 + 8 * sc, -fh * 0.5 + 8 * sc, fw - 16 * sc, fh - 16 * sc); ctx.clip();
    const im = act1Prop && window._propSprites && window._propSprites[act1Prop];
    if (im && im.width && im.height) {
      const kb = 1.05 + clamp01(lt) * 0.08;
      const panX = Math.sin(t * 0.5) * 14 * sc;
      const aspect = im.height / im.width;
      let dw = fw * kb, dh = dw * aspect;
      if (dh < fh * kb) { dh = fh * kb; dw = dh / aspect; }
      ctx.drawImage(im, -dw * 0.5 + panX, -dh * 0.5, dw, dh);
    }
    // Warm anamorphic cinema lens flare streak
    const fg = ctx.createLinearGradient(-fw * 0.5, 0, fw * 0.5, 0);
    fg.addColorStop(0, 'rgba(0,0,0,0.45)');
    fg.addColorStop(0.5, 'rgba(245,158,11,0.14)');
    fg.addColorStop(1, 'rgba(0,0,0,0.45)');
    ctx.fillStyle = fg;
    ctx.fillRect(-fw * 0.5, -fh * 0.5, fw, fh);
    ctx.restore();

    // Camera viewfinder corner brackets [ ]
    ctx.strokeStyle = 'rgba(248, 250, 252, 0.80)';
    ctx.lineWidth = 2.6 * sc;
    const bLen = 22 * sc;
    [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([sx, sy]) => {
      const bx = sx * (fw * 0.5 - 6 * sc), by = sy * (fh * 0.5 - 6 * sc);
      ctx.beginPath();
      ctx.moveTo(bx - sx * bLen, by); ctx.lineTo(bx, by); ctx.lineTo(bx, by - sy * bLen);
      ctx.stroke();
    });

    // Documentary REC timecode top-left + subtle caption bar bottom-left
    ctx.fillStyle = '#EF4444';
    ctx.beginPath(); ctx.arc(-fw * 0.5 + 28 * sc, -fh * 0.5 + 24 * sc, 5 * sc, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.88)';
    ctx.font = `700 ${12 * sc}px 'Consolas', monospace`;
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText(`CH.01  •  00:0${Math.min(9, Math.floor(t))}`, -fw * 0.5 + 40 * sc, -fh * 0.5 + 24 * sc);

    ctx.fillStyle = '#FDE68A';
    ctx.font = `800 ${15 * sc}px 'Georgia', serif`;
    ctx.fillText(kicker, -fw * 0.5 + 16 * sc, fh * 0.5 + 26 * sc, fw - 32 * sc);
    ctx.restore();
    return;
  }

  // Fallback for any other mode
  if (act1Prop && window._propSprites && window._propSprites[act1Prop]) {
    ctx.save();
    ctx.translate(cx, cy);
    draw3DTopicProp(ctx, act1Prop, 0, -16 * sc, 278 * sc, 252 * sc, lt, t, pal);
    _drawHookPill(ctx, '✦  ' + kicker, 128 * sc, sc, pal.light ? '#1E2F42' : 'rgba(15,23,42,0.88)', '#FDE68A');
    ctx.restore();
    return;
  }

  ctx.save();
  ctx.translate(cx, cy);
  ctx.textBaseline = 'alphabetic';
  const warnCol = pal.light ? '#DC2626' : '#F87171';
  const pillBg = pal.light ? '#1E2F42' : 'rgba(15, 23, 42, 0.86)';

  if (kind === 'phone_chaos') {
    // Glowing phone with erupting red notification bubbles + draining battery bar!
    const shake = Math.sin(t * 28) * 3.5 * sc;
    ctx.save();
    ctx.translate(shake, -10 * sc);
    ctx.fillStyle = pal.light ? '#1E2F42' : '#0F172A';
    ctx.strokeStyle = pal.accent;
    ctx.lineWidth = 3.2 * sc;
    ctx.beginPath();
    ctx.roundRect(-62 * sc, -102 * sc, 124 * sc, 204 * sc, 20 * sc);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#1E293B';
    ctx.beginPath();
    ctx.roundRect(-52 * sc, -86 * sc, 104 * sc, 168 * sc, 12 * sc);
    ctx.fill();
    for (let i = 0; i < 4; i++) {
      const pop = Math.min(Math.max((lt * 3.2 - i * 0.35 + 0.35), 0), 1);
      if (pop <= 0) continue;
      const y = -70 * sc + i * 36 * sc;
      ctx.fillStyle = i % 2 === 0 ? 'rgba(239,68,68,0.92)' : 'rgba(245,158,11,0.92)';
      ctx.beginPath();
      ctx.roundRect(-44 * sc, y, 88 * sc * pop, 24 * sc, 7 * sc);
      ctx.fill();
    }
    ctx.restore();
    for (let i = 0; i < 5; i++) {
      const ang = (i / 5) * Math.PI * 2 + t * 1.4;
      const rx = Math.cos(ang) * 112 * sc;
      const ry = Math.sin(ang) * 72 * sc - 10 * sc;
      ctx.fillStyle = '#EF4444';
      ctx.beginPath();
      ctx.arc(rx, ry, (13 + Math.sin(t * 6 + i) * 2) * sc, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#FFF';
      ctx.font = `900 ${14 * sc}px 'Segoe UI', sans-serif`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText('!', rx, ry + 1);
    }
    const pct = Math.max(18, Math.round(92 - lt * 68));
    ctx.fillStyle = pillBg;
    ctx.strokeStyle = '#EF4444';
    ctx.lineWidth = 2.2 * sc;
    ctx.beginPath();
    ctx.roundRect(-98 * sc, 114 * sc, 196 * sc, 30 * sc, 9 * sc);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = pct < 45 ? '#EF4444' : '#F59E0B';
    ctx.beginPath();
    ctx.roundRect(-92 * sc, 119 * sc, (184 * (pct / 100)) * sc, 20 * sc, 5 * sc);
    ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `900 ${13 * sc}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText(`FOCUS BATTERY: ${pct}%`, 0, 129 * sc);

  } else if (kind === 'anger_heat') {
    for (let r = 0; r < 4; r++) {
      const cyc = (t * 0.9 + r * 0.25) % 1.0;
      ctx.strokeStyle = `rgba(239, 68, 68, ${(1 - cyc) * 0.72})`;
      ctx.lineWidth = 3.2 * sc;
      ctx.beginPath();
      ctx.arc(0, -14 * sc, (28 + cyc * 102) * sc, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.fillStyle = pal.bgCard;
    ctx.strokeStyle = '#EF4444';
    ctx.lineWidth = 3.2 * sc;
    ctx.beginPath();
    ctx.roundRect(-22 * sc, -104 * sc, 44 * sc, 148 * sc, 22 * sc);
    ctx.fill(); ctx.stroke();
    const fillH = (48 + lt * 88) * sc;
    ctx.fillStyle = '#EF4444';
    ctx.beginPath();
    ctx.roundRect(-13 * sc, 38 * sc - fillH, 26 * sc, fillH, 12 * sc);
    ctx.fill();
    ctx.beginPath();
    ctx.arc(0, 52 * sc, 34 * sc, 0, Math.PI * 2);
    ctx.fill();
    _drawHookPill(ctx, '⚡  STRESS SPIKE RISING', 114 * sc, sc, '#DC2626', '#FFFFFF');

  } else if (kind === 'heavy_wall') {
    const w = 290 * sc, h = 158 * sc;
    ctx.fillStyle = pal.bgCard;
    ctx.strokeStyle = pal.border;
    ctx.lineWidth = 2.4 * sc;
    ctx.beginPath();
    ctx.roundRect(-w * 0.5, -h * 0.5, w, h, 18 * sc);
    ctx.fill(); ctx.stroke();
    ctx.strokeStyle = warnCol;
    ctx.lineWidth = 4.8 * sc;
    ctx.beginPath();
    const steps = 40;
    const drawN = Math.max(8, Math.floor(steps * Math.min(lt * 1.15 + 0.2, 1)));
    for (let i = 0; i <= drawN; i++) {
      const u = i / steps;
      const x = -w * 0.42 + u * w * 0.84;
      const y = -h * 0.28 + Math.pow(u, 2.0) * h * 0.56 + Math.sin(u * 14 + t * 4) * 3 * sc;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
    _drawHookPill(ctx, '▼  ENERGY CRASHING', h * 0.5 + 24 * sc, sc, '#DC2626', '#FFFFFF');

  } else if (kind === 'rushing_calendar') {
    const flipPhase = (t * 4.2) % 1.0;
    ctx.fillStyle = '#F7F3E6';
    ctx.strokeStyle = '#1E2F42';
    ctx.lineWidth = 3.2 * sc;
    ctx.beginPath();
    ctx.roundRect(-88 * sc, -92 * sc, 176 * sc, 178 * sc, 16 * sc);
    ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#DC2626';
    ctx.beginPath();
    ctx.roundRect(-88 * sc, -92 * sc, 176 * sc, 46 * sc, [16 * sc, 16 * sc, 0, 0]);
    ctx.fill();
    const days = ['MON', 'TUE', 'WED', 'THU', 'FRI'];
    const dIdx = lt > 0.65 ? 4 : Math.floor(t * 5) % 5;
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `900 ${15 * sc}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('NONSTOP WEEK', 0, -69 * sc);
    ctx.fillStyle = dIdx === 4 ? '#0F766E' : '#1E2F42';
    ctx.font = `900 ${48 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText(days[dIdx], 0, 14 * sc);
    ctx.fillStyle = `rgba(15,23,42,${0.16 * Math.sin(flipPhase * Math.PI)})`;
    ctx.fillRect(-85 * sc, -45 * sc, 170 * sc, 128 * sc * flipPhase);
    _drawHookPill(ctx, dIdx === 4 ? '✦  STOP & RESET TODAY' : '⏳  DAYS BLURRING PAST', 112 * sc, sc, pillBg, '#FDE68A');

  } else if (kind === 'comparison_scroll') {
    for (let i = 0; i < 3; i++) {
      const yOff = (((i * 82) - t * 62) % 230 + 230) % 230 - 115;
      ctx.fillStyle = pal.bgCard;
      ctx.strokeStyle = i === 1 ? '#F59E0B' : pal.border;
      ctx.lineWidth = 2.2 * sc;
      ctx.beginPath();
      ctx.roundRect(-114 * sc, yOff * sc, 228 * sc, 60 * sc, 12 * sc);
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = pal.accent;
      ctx.beginPath(); ctx.arc(-82 * sc, (yOff + 30) * sc, 14 * sc, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = pal.muted;
      ctx.fillRect(-56 * sc, (yOff + 16) * sc, 142 * sc, 10 * sc);
      ctx.fillRect(-56 * sc, (yOff + 34) * sc, 94 * sc, 8 * sc);
    }
    _drawHookPill(ctx, 'ENDLESS COMPARISON FEED', 124 * sc, sc, '#DC2626', '#FFFFFF');

  } else if (kind === 'needle_ocean') {
    const tipY = -6 * sc + Math.sin(t * 2) * 6 * sc;
    ctx.fillStyle = '#E2E8F0';
    ctx.beginPath();
    ctx.moveTo(-9 * sc, -108 * sc); ctx.lineTo(9 * sc, -108 * sc);
    ctx.lineTo(0, tipY); ctx.closePath(); ctx.fill();
    const g = ctx.createRadialGradient(0, tipY + 26 * sc, 2, 0, tipY + 26 * sc, 48 * sc);
    g.addColorStop(0, 'rgba(255,250,220,0.95)'); g.addColorStop(1, 'rgba(255,250,220,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(0, tipY + 26 * sc, 48 * sc, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#FFFDF5';
    ctx.beginPath(); ctx.arc(0, tipY + 26 * sc, 16 * sc, 0, Math.PI * 2); ctx.fill();
    _drawHookPill(ctx, '1 DROP  VS  ENDLESS OCEAN', 110 * sc, sc, pillBg, '#FDE68A');

  } else {
    // 'racing_mind' — jagged crimson stress waves + spinning thought rings!
    for (let ring = 0; ring < 3; ring++) {
      ctx.save();
      ctx.rotate(t * (ring % 2 === 0 ? 1.15 : -0.85) + ring);
      ctx.strokeStyle = ring === 0 ? 'rgba(248,113,113,0.82)' : 'rgba(251,191,36,0.52)';
      ctx.lineWidth = 2.8 * sc;
      ctx.setLineDash([14 * sc, 10 * sc]);
      ctx.beginPath();
      ctx.arc(0, -8 * sc, (54 + ring * 25) * sc, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
    ctx.strokeStyle = warnCol;
    ctx.lineWidth = 3.6 * sc;
    ctx.beginPath();
    for (let i = 0; i <= 36; i++) {
      const u = i / 36;
      const x = (-72 + u * 144) * sc;
      const amp = Math.sin(u * Math.PI) * 32 * sc;
      const y = -8 * sc + Math.sin(u * 24 + t * 11) * amp;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();
    _drawHookPill(ctx, 'OVERTHINKING LOOP ACTIVE', 120 * sc, sc, '#DC2626', '#FFFFFF');
  }
  ctx.restore();
}

function drawAct3ExplainerVisual(ctx, actsCfg, cx, cy, scale, lt, t, pal) {
  const kind = (actsCfg && actsCfg.explainer_visual) || 'brain_wave_calm';
  ctx.save();
  ctx.translate(cx, cy);
  ctx.textBaseline = 'alphabetic';
  const sc = scale;
  const cardW = 550 * sc, cardH = 308 * sc;
  const warnText = pal.light ? '#B91C1C' : '#FCA5A5';
  const goodText = pal.light ? '#047857' : '#A7F3D0';

  // Clean themed explainer card frame
  ctx.fillStyle = pal.bgCard;
  const mode = (typeof CFG !== 'undefined' && CFG && CFG.mode) ? String(CFG.mode) : '';
  const beforeTxt = String((actsCfg && actsCfg.before_label) || 'NOISY AUTOPILOT').replace('->', '→');
  const afterTxt = String((actsCfg && actsCfg.after_label) || 'CALM SUNNAH RHYTHM').replace('->', '→');
  const statTxt = String((actsCfg && actsCfg.stat_badge) || 'CALM CLARITY UNLOCKED').replace('->', '→');
  const act3Prop = (actsCfg && actsCfg.act3_prop) || (typeof CFG !== 'undefined' && CFG && CFG.story_acts && CFG.story_acts.act3_prop) || '';

  // =========================================================================
  // P1: islamic_nature_transform — 3-Step Organic Botanical Blossom Cards
  // (Light cream parchment cards — ZERO dark box!)
  // =========================================================================
  if (mode === 'islamic_nature_transform') {
    const stepsData = [
      { num: '01', tag: 'NOTICE', txt: beforeTxt, col: '#B85A3A' },
      { num: '02', tag: 'SHIFT', txt: afterTxt, col: '#166534' },
      { num: '03', tag: 'BLOOM', txt: statTxt, col: '#0F766E' },
    ];
    const cw = 158 * sc, ch = 196 * sc, gap = 14 * sc;
    const startX = -((cw * 3 + gap * 2) * 0.5) + cw * 0.5;
    stepsData.forEach((st, idx) => {
      const pop = springOut(clamp01((lt - idx * 0.14) / 0.26));
      if (pop <= 0.01) return;
      const x = startX + idx * (cw + gap);
      ctx.save();
      ctx.translate(x, 0);
      ctx.scale(pop, pop);
      ctx.shadowColor = 'rgba(20, 46, 34, 0.22)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 10;
      ctx.fillStyle = '#FAF6EB';
      _propRoundRect(ctx, -cw * 0.5, -ch * 0.5, cw, ch, 18 * sc);
      ctx.fill();
      ctx.shadowColor = 'rgba(0,0,0,0)';
      // Top botanical accent strip
      ctx.fillStyle = st.col;
      _propRoundRect(ctx, -cw * 0.5, -ch * 0.5, cw, 44 * sc, 18 * sc);
      ctx.fill();
      ctx.fillRect(-cw * 0.5, -ch * 0.5 + 24 * sc, cw, 20 * sc);
      ctx.fillStyle = '#FAF6EB';
      ctx.font = `900 ${15 * sc}px 'Segoe UI', sans-serif`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(`${st.num} • ${st.tag}`, 0, -ch * 0.5 + 22 * sc);

      // Wrapped body copy inside parchment card
      ctx.fillStyle = '#1E3A2F';
      ctx.font = `800 ${14 * sc}px 'Segoe UI', sans-serif`;
      const words = st.txt.split(' ');
      const lines = [];
      let cur = '';
      words.forEach(w => {
        const cand = cur ? cur + ' ' + w : w;
        if (ctx.measureText(cand).width <= cw - 22 * sc) cur = cand;
        else { if (cur) lines.push(cur); cur = w; }
      });
      if (cur) lines.push(cur);
      lines.slice(0, 4).forEach((ln, li) => {
        ctx.fillText(ln, 0, -14 * sc + li * 22 * sc, cw - 20 * sc);
      });
      ctx.restore();
    });
    ctx.restore();
    return;
  }

  // =========================================================================
  // P2: islamic_luminous_sky — Illuminated Vertical 3-Step Sunnah Timeline
  // (Floating over dawn sky — ZERO dark card box!)
  // =========================================================================
  if (mode === 'islamic_luminous_sky') {
    const spineX = -170 * sc;
    const rows = [
      { n: '1', lbl: 'THE TRAP', val: beforeTxt, col: '#FCA5A5' },
      { n: '2', lbl: 'SUNNAH HABIT', val: afterTxt, col: '#FDE68A' },
      { n: '3', lbl: 'BRAIN REWARD', val: statTxt, col: '#6EE7B7' },
    ];
    // Glowing vertical golden spine
    const spineProg = clamp01(lt * 1.4);
    ctx.strokeStyle = 'rgba(253, 230, 138, 0.55)';
    ctx.lineWidth = 3.2 * sc;
    ctx.beginPath();
    ctx.moveTo(spineX, -98 * sc);
    ctx.lineTo(spineX, -98 * sc + 196 * sc * spineProg);
    ctx.stroke();

    rows.forEach((rw, idx) => {
      const u = easeOutCubic(clamp01((lt - idx * 0.16) / 0.25));
      if (u <= 0.01) return;
      const ry = (-92 + idx * 92) * sc;
      ctx.save();
      ctx.globalAlpha = u;
      // Glowing circular node on spine
      ctx.fillStyle = '#0F172A';
      ctx.strokeStyle = rw.col;
      ctx.lineWidth = 3 * sc;
      ctx.beginPath(); ctx.arc(spineX, ry, 20 * sc, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = rw.col;
      ctx.font = `900 ${16 * sc}px 'Segoe UI', sans-serif`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(rw.n, spineX, ry + 1 * sc);

      // Sleek open-sky typography to the right (no heavy box!)
      const tx = spineX + 36 * sc + (1 - u) * 18 * sc;
      ctx.textAlign = 'left';
      ctx.fillStyle = rw.col;
      ctx.font = `900 ${12 * sc}px 'Segoe UI', sans-serif`;
      ctx.fillText(rw.lbl, tx, ry - 12 * sc);
      ctx.fillStyle = '#FFFFFF';
      ctx.font = `800 ${18 * sc}px 'Georgia', serif`;
      ctx.fillText(rw.val, tx, ry + 12 * sc, 340 * sc);
      ctx.restore();
    });
    ctx.restore();
    return;
  }

  // =========================================================================
  // P4: islamic_gold_visualizer — Luxury Obsidian & 24k Gold Waveform Reflection
  // (ZERO boxes, ZERO stickers — pure animated golden soundwave & typography!)
  // =========================================================================
  if (mode === 'islamic_gold_visualizer') {
    const ww = 460 * sc;
    // Ornate top & bottom 24k gold hairline dividers
    ctx.strokeStyle = 'rgba(244, 201, 93, 0.55)';
    ctx.lineWidth = 1.6 * sc;
    ctx.beginPath(); ctx.moveTo(-ww * 0.45, -112 * sc); ctx.lineTo(ww * 0.45, -112 * sc); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-ww * 0.45, 112 * sc); ctx.lineTo(ww * 0.45, 112 * sc); ctx.stroke();

    // Twin sweeping animated 24k gold soundwave ribbons
    for (let layer = 0; layer < 2; layer++) {
      ctx.strokeStyle = layer === 0 ? '#F4C95D' : 'rgba(244, 201, 93, 0.36)';
      ctx.lineWidth = (layer === 0 ? 3.5 : 2.0) * sc;
      ctx.beginPath();
      for (let i = 0; i <= 80; i++) {
        const u = i / 80;
        const x = -ww * 0.48 + u * ww * 0.96;
        const env = Math.sin(u * Math.PI);
        const y = Math.sin(u * 16 + t * (layer === 0 ? 3.4 : -2.6) + layer) * (28 * sc) * env - 34 * sc;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }

    // Illuminated gold serif insight below the golden wave
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#F4C95D';
    ctx.font = `900 ${13 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText('✦  THE SPIRITUAL & NEURAL SHIFT  ✦', 0, 18 * sc);
    ctx.fillStyle = '#FFFBEB';
    ctx.font = `800 ${22 * sc}px 'Georgia', serif`;
    ctx.fillText(afterTxt, 0, 54 * sc, ww * 0.92);
    ctx.fillStyle = 'rgba(253, 230, 138, 0.78)';
    ctx.font = `700 ${14 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText(statTxt, 0, 86 * sc, ww * 0.90);
    ctx.restore();
    return;
  }

  // =========================================================================
  // P5: islamic_particle_map — Live Full-Width Scientific EEG Brain-Wave Graph
  // (Transparent cosmic oscilloscope — ZERO dark card box!)
  // =========================================================================
  if (mode === 'islamic_particle_map') {
    const gw = 460 * sc, gh = 170 * sc;
    // Scientific faint cyan grid lines
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.16)';
    ctx.lineWidth = 1.2 * sc;
    for (let k = -2; k <= 2; k++) {
      ctx.beginPath(); ctx.moveTo(-gw * 0.5, k * 34 * sc); ctx.lineTo(gw * 0.5, k * 34 * sc); ctx.stroke();
    }
    ctx.beginPath(); ctx.moveTo(0, -gh * 0.5); ctx.lineTo(0, gh * 0.5); ctx.stroke();

    // Live EEG curve: LEFT = jagged red/amber stress spikes, RIGHT = smooth emerald alpha calm!
    const reveal = clamp01(lt * 1.25 + 0.12);
    const pts = Math.max(8, Math.floor(90 * reveal));
    for (let i = 1; i <= pts; i++) {
      const u0 = (i - 1) / 90, u1 = i / 90;
      const calcY = (u) => {
        const calm = clamp01((u - 0.38) / 0.28);
        const stressY = Math.sin(u * 56 + t * 9) * 52 * sc;
        const alphaY = Math.sin(u * 14 + t * 2.8) * 18 * sc;
        return stressY * (1 - calm) + alphaY * calm;
      };
      const calm = clamp01((u1 - 0.38) / 0.28);
      ctx.strokeStyle = calm < 0.5 ? '#FB7185' : '#34D399';
      ctx.lineWidth = 4.0 * sc;
      ctx.beginPath();
      ctx.moveTo(-gw * 0.5 + u0 * gw, calcY(u0));
      ctx.lineTo(-gw * 0.5 + u1 * gw, calcY(u1));
      ctx.stroke();
    }

    // Glowing phase labels cleanly below the oscilloscope
    ctx.font = `700 ${13 * sc}px 'Consolas', monospace`;
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#FB7185'; ctx.textAlign = 'left';
    ctx.fillText('▲ STRESS: ' + beforeTxt.slice(0, 22), -gw * 0.5, 108 * sc, gw * 0.48);
    ctx.fillStyle = '#34D399'; ctx.textAlign = 'right';
    ctx.fillText('▼ CALM: ' + afterTxt.slice(0, 22), gw * 0.5, 108 * sc, gw * 0.48);
    ctx.fillStyle = '#7DD3FC'; ctx.textAlign = 'center';
    ctx.fillText(`[ ${statTxt} ]`, 0, -104 * sc, gw * 0.92);
    ctx.restore();
    return;
  }

  // =========================================================================
  // P6: islamic_cinematic_metaphor — Dramatic Horizontal Before/After Split-Screen
  // (Documentary film split — ZERO single dark card!)
  // =========================================================================
  if (mode === 'islamic_cinematic_metaphor') {
    const sw = 470 * sc, sh = 104 * sc;
    const slideIn = easeOutCubic(clamp01(lt / 0.28));
    // TOP STRIP: Warm amber/crimson tension tone (BEFORE)
    ctx.save();
    ctx.translate((1 - slideIn) * -40 * sc, -sh * 0.5 - 6 * sc);
    const tg = ctx.createLinearGradient(-sw * 0.5, 0, sw * 0.5, 0);
    tg.addColorStop(0, 'rgba(127, 29, 29, 0.86)');
    tg.addColorStop(1, 'rgba(30, 20, 24, 0.88)');
    ctx.fillStyle = tg;
    ctx.fillRect(-sw * 0.5, -sh * 0.5, sw, sh);
    ctx.fillStyle = '#FCA5A5';
    ctx.font = `900 ${12 * sc}px 'Consolas', monospace`;
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText('BEFORE  •  AUTOPILOT STATE', -sw * 0.5 + 22 * sc, -22 * sc);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `800 ${20 * sc}px 'Georgia', serif`;
    ctx.fillText(beforeTxt, -sw * 0.5 + 22 * sc, 14 * sc, sw - 44 * sc);
    ctx.restore();

    // Glowing golden horizon split divider
    ctx.fillStyle = '#F59E0B';
    ctx.fillRect(-sw * 0.5, -2 * sc, sw * slideIn, 4 * sc);

    // BOTTOM STRIP: Cool emerald/teal clarity tone (AFTER)
    ctx.save();
    ctx.translate((1 - slideIn) * 40 * sc, sh * 0.5 + 6 * sc);
    const bg = ctx.createLinearGradient(-sw * 0.5, 0, sw * 0.5, 0);
    bg.addColorStop(0, 'rgba(6, 78, 59, 0.88)');
    bg.addColorStop(1, 'rgba(15, 23, 42, 0.90)');
    ctx.fillStyle = bg;
    ctx.fillRect(-sw * 0.5, -sh * 0.5, sw, sh);
    ctx.fillStyle = '#6EE7B7';
    ctx.font = `900 ${12 * sc}px 'Consolas', monospace`;
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
    ctx.fillText('AFTER  •  PROPHETIC SHIFT', -sw * 0.5 + 22 * sc, -22 * sc);
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `800 ${20 * sc}px 'Georgia', serif`;
    ctx.fillText(afterTxt, -sw * 0.5 + 22 * sc, 14 * sc, sw - 44 * sc);
    ctx.restore();
    ctx.restore();
    return;
  }

  // Fallback generic card for any custom mode
  ctx.strokeStyle = pal.border;
  ctx.lineWidth = 2.5 * sc;
  ctx.beginPath();
  ctx.roundRect(-cardW * 0.5, -cardH * 0.5, cardW, cardH, 22 * sc);
  ctx.fill(); ctx.stroke();

  ctx.fillStyle = pal.accent;
  ctx.font = `900 ${15 * sc}px 'Segoe UI', sans-serif`;
  ctx.textAlign = 'center';
  ctx.fillText('✦  HOW IT WORKS IN YOUR MIND  ✦', 0, -cardH * 0.5 + 32 * sc);

  if (act3Prop && window._propSprites && window._propSprites[act3Prop]) {
    draw3DTopicProp(ctx, act3Prop, -cardW * 0.27, 8 * sc, 188 * sc, 180 * sc, lt, t, pal);
    const rx = -cardW * 0.02;
    const rw = cardW * 0.47;
    const pct = Math.round(28 + Math.min(lt * 1.15, 1) * 67);
    ctx.fillStyle = pal.ink;
    ctx.font = `900 ${21 * sc}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'left';
    ctx.fillText(statTxt, rx, -46 * sc, rw);
    ctx.fillStyle = pal.light ? 'rgba(30,47,66,0.14)' : 'rgba(255,255,255,0.12)';
    ctx.beginPath(); ctx.roundRect(rx, -24 * sc, rw, 20 * sc, 10 * sc); ctx.fill();
    ctx.fillStyle = pal.good || '#10B981';
    ctx.beginPath(); ctx.roundRect(rx, -24 * sc, rw * (pct / 100), 20 * sc, 10 * sc); ctx.fill();
    ctx.fillStyle = warnText;
    ctx.font = `700 ${14 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText('✕  ' + beforeTxt, rx, 30 * sc, rw);
    ctx.fillStyle = goodText;
    ctx.font = `800 ${15 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText('✓  ' + afterTxt, rx, 64 * sc, rw);
    ctx.restore();
    return;
  }

  if (kind === 'brain_wave_calm') {
    const calmBlend = Math.min(Math.max((lt - 0.10) / 0.60, 0), 1);
    const waveW = cardW * 0.82;
    ctx.strokeStyle = pal.light ? 'rgba(30,47,66,0.16)' : 'rgba(255,255,255,0.14)';
    ctx.lineWidth = 1.5 * sc;
    ctx.beginPath(); ctx.moveTo(-waveW * 0.5, -14 * sc); ctx.lineTo(waveW * 0.5, -14 * sc); ctx.stroke();

    const rC = Math.round(239 + (16 - 239) * calmBlend);
    const gC = Math.round(68 + (185 - 68) * calmBlend);
    const bC = Math.round(68 + (129 - 68) * calmBlend);
    ctx.strokeStyle = `rgb(${rC},${gC},${bC})`;
    ctx.lineWidth = 4.5 * sc;
    ctx.beginPath();
    for (let i = 0; i <= 80; i++) {
      const u = i / 80;
      const x = -waveW * 0.5 + u * waveW;
      const panicY = Math.sin(u * 42 + t * 10) * 44 * sc * Math.sin(u * Math.PI);
      const calmY = Math.sin(u * 10 + t * 2.5) * 18 * sc * Math.sin(u * Math.PI);
      const y = -14 * sc + panicY * (1 - calmBlend) + calmY * calmBlend;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.stroke();

    ctx.font = `800 ${15 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillStyle = calmBlend < 0.5 ? warnText : pal.muted;
    ctx.textAlign = 'left';
    ctx.fillText('✕  ' + (actsCfg.before_label || '').slice(0, 30), -waveW * 0.5, 62 * sc);
    ctx.fillStyle = calmBlend >= 0.35 ? goodText : pal.muted;
    ctx.textAlign = 'right';
    ctx.fillText('✓  ' + (actsCfg.after_label || '').slice(0, 30), waveW * 0.5, 92 * sc);

  } else if (kind === 'focus_battery_charge') {
    const pct = Math.round(24 + Math.min(lt * 1.15, 1) * 71);
    const bw = 330 * sc, bh = 84 * sc;
    ctx.strokeStyle = pal.accent;
    ctx.lineWidth = 3.5 * sc;
    ctx.beginPath();
    ctx.roundRect(-bw * 0.5, -56 * sc, bw, bh, 16 * sc);
    ctx.stroke();
    ctx.fillStyle = pal.accent;
    ctx.beginPath();
    ctx.roundRect(bw * 0.5 + 4 * sc, -32 * sc, 12 * sc, 36 * sc, 4 * sc);
    ctx.fill();
    ctx.fillStyle = pct < 45 ? '#F59E0B' : pal.good;
    ctx.beginPath();
    ctx.roundRect(-bw * 0.5 + 8 * sc, -48 * sc, ((bw - 16 * sc) * (pct / 100)), bh - 16 * sc, 10 * sc);
    ctx.fill();
    ctx.fillStyle = pal.light ? '#1E2F42' : '#FFFFFF';
    ctx.font = `900 ${32 * sc}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'center';
    ctx.fillText(`${pct}% CLARITY`, 0, 0);
    ctx.fillStyle = goodText;
    ctx.font = `800 ${17 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText('✓  ' + (actsCfg.after_label || ''), 0, 68 * sc);

  } else if (kind === 'one_third_pie') {
    const r = 74 * sc;
    const segs = [
      { col: '#F59E0B', lbl: '1/3 FOOD',   a0: -Math.PI/2, a1: -Math.PI/2 + Math.PI*2/3 },
      { col: '#38BDF8', lbl: '1/3 WATER',  a0: -Math.PI/2 + Math.PI*2/3, a1: -Math.PI/2 + Math.PI*4/3 },
      { col: '#10B981', lbl: '1/3 BREATH', a0: -Math.PI/2 + Math.PI*4/3, a1: -Math.PI/2 + Math.PI*2 },
    ];
    segs.forEach((sg, i) => {
      const reveal = Math.min(Math.max(lt * 2.8 - i * 0.65 + 0.3, 0), 1);
      if (reveal <= 0) return;
      ctx.fillStyle = sg.col;
      ctx.beginPath();
      ctx.moveTo(-92 * sc, 2 * sc);
      ctx.arc(-92 * sc, 2 * sc, r, sg.a0, sg.a0 + (sg.a1 - sg.a0) * reveal);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = sg.col;
      ctx.fillRect(16 * sc, (-42 + i * 38) * sc, 16 * sc, 16 * sc);
      ctx.fillStyle = pal.ink;
      ctx.font = `800 ${18 * sc}px 'Segoe UI', sans-serif`;
      ctx.textAlign = 'left';
      ctx.fillText(sg.lbl, 42 * sc, (-28 + i * 38) * sc);
    });

  } else if (kind === 'posture_cool_down') {
    const cool = Math.min(Math.max((lt - 0.12) / 0.65, 0), 1);
    const barMax = 370 * sc;
    ctx.fillStyle = warnText;
    ctx.font = `800 ${15 * sc}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'left';
    ctx.fillText('STANDING (STRESS SURGE)', -barMax * 0.5, -52 * sc);
    ctx.fillStyle = 'rgba(239,68,68,0.22)';
    ctx.beginPath(); ctx.roundRect(-barMax * 0.5, -42 * sc, barMax, 24 * sc, 8 * sc); ctx.fill();
    ctx.fillStyle = '#EF4444';
    ctx.beginPath(); ctx.roundRect(-barMax * 0.5, -42 * sc, barMax * (0.92 - cool * 0.58), 24 * sc, 8 * sc); ctx.fill();

    ctx.fillStyle = goodText;
    ctx.fillText('SITTING DOWN (CALM CONTROL)', -barMax * 0.5, 22 * sc);
    ctx.fillStyle = 'rgba(16,185,129,0.22)';
    ctx.beginPath(); ctx.roundRect(-barMax * 0.5, 32 * sc, barMax, 24 * sc, 8 * sc); ctx.fill();
    ctx.fillStyle = pal.good;
    ctx.beginPath(); ctx.roundRect(-barMax * 0.5, 32 * sc, barMax * (0.20 + cool * 0.76), 24 * sc, 8 * sc); ctx.fill();

  } else if (kind === 'four_pillar_map') {
    const nodes = [
      { x: 0, y: -62, lbl: 'FAITH' },
      { x: 138, y: 2, lbl: 'WEALTH' },
      { x: 0, y: 68, lbl: 'KNOWLEDGE' },
      { x: -138, y: 2, lbl: 'POWER' },
    ];
    ctx.strokeStyle = pal.border;
    ctx.lineWidth = 2.2 * sc;
    ctx.beginPath();
    ctx.arc(0, 2 * sc, 76 * sc, 0, Math.PI * 2);
    ctx.stroke();
    nodes.forEach((n, i) => {
      const on = (lt * 3.8 + 0.4) >= i;
      ctx.fillStyle = on ? pal.accent : (pal.light ? 'rgba(30,47,66,0.18)' : 'rgba(255,255,255,0.14)');
      ctx.beginPath();
      ctx.roundRect((n.x - 60) * sc, (n.y - 18) * sc, 120 * sc, 34 * sc, 999);
      ctx.fill();
      ctx.fillStyle = on ? '#0B1220' : pal.muted;
      ctx.font = `900 ${14 * sc}px 'Segoe UI', sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText(n.lbl, n.x * sc, (n.y + 4) * sc);
    });

  } else {
    const showAfter = Math.min(Math.max((lt - 0.14) / 0.34, 0), 1);
    const rw = cardW * 0.86, rh = 62 * sc;
    ctx.globalAlpha = 1 - showAfter * 0.32;
    ctx.fillStyle = pal.light ? 'rgba(239, 68, 68, 0.14)' : 'rgba(239, 68, 68, 0.18)';
    ctx.strokeStyle = pal.light ? 'rgba(220, 38, 38, 0.65)' : 'rgba(248, 113, 113, 0.65)';
    ctx.lineWidth = 2 * sc;
    ctx.beginPath(); ctx.roundRect(-rw * 0.5, -72 * sc, rw, rh, 14 * sc); ctx.fill(); ctx.stroke();
    ctx.fillStyle = warnText;
    ctx.font = `800 ${18 * sc}px 'Segoe UI', sans-serif`;
    ctx.textAlign = 'center';
    ctx.fillText('✕   ' + (actsCfg.before_label || ''), 0, -34 * sc);

    ctx.globalAlpha = Math.max(0.20, showAfter);
    const slideY = (1 - showAfter) * 20 * sc;
    ctx.fillStyle = pal.light ? 'rgba(16, 185, 129, 0.20)' : 'rgba(52, 211, 153, 0.18)';
    ctx.strokeStyle = pal.good;
    ctx.lineWidth = 2.6 * sc;
    ctx.beginPath(); ctx.roundRect(-rw * 0.5, 12 * sc + slideY, rw, rh, 14 * sc); ctx.fill(); ctx.stroke();
    ctx.fillStyle = goodText;
    ctx.font = `900 ${19 * sc}px 'Segoe UI', sans-serif`;
    ctx.fillText('✓   ' + (actsCfg.after_label || ''), 0, 50 * sc + slideY);
    ctx.globalAlpha = 1;
  }

  // Crisp bottom takeaway metric pill inside explainer card
  ctx.fillStyle = pal.light ? 'rgba(30,47,66,0.12)' : 'rgba(255,255,255,0.10)';
  ctx.beginPath();
  ctx.roundRect(-cardW * 0.40, cardH * 0.5 - 42 * sc, cardW * 0.80, 28 * sc, 999);
  ctx.fill();
  ctx.fillStyle = pal.light ? '#1E2F42' : pal.accent;
  ctx.font = `900 ${13 * sc}px 'Segoe UI', sans-serif`;
  ctx.textAlign = 'center';
  ctx.fillText(actsCfg.stat_badge || '', 0, cardH * 0.5 - 23 * sc);

  ctx.restore();
}
"""
