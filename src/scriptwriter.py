from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config_loader import slugify
from src.ideation import TopicIdea


# Strictly isolated 6 Format Packages (Anti-Rancu): 1 Pillar = 1 Script Rhythm = 1 Visual Engine = 1 Nature Audio
ISLAMIC_FORMAT_PROFILES: dict[str, dict[str, Any]] = {
    "minute_wisdom_dua": {
        "format_name": "Format 1: Minute Wisdom Transform (Ref #1 — Fire -> Rain -> Blooming Meadow)",
        "visual_style": "islamic_nature_transform",
        "nature_audio": "gentle_rain",
        "rhythm_rules": (
            "- Tone: Gentle, deeply comforting emotional reset—starts with heaviness, worry, or anger, then washes it clean into serene hope.\n"
            "- Visual context: Hexagonal dark ember earth & flames extinguishing with steam -> falling blue teardrop into meadow pool -> sunlit wildflowers & fruit/blossom trees + 1/7..7/7 dots + Amiri Arabic calligraphy.\n"
            "- Headline rule: Keep every `visual_headline` <= 5 words.\n"
            "- Rhythm: 18-24s Viral Sniper Seamless-Loop Shorts (34-46 English words total across 4 tight Grade 4-5 beats: 01 EMOTIONAL PAIN HOOK (7-12w, zero save begging) -> [4-8s Qari / Arabic] -> 02 LIVED SHIFT (8-13w) -> 03 TONIGHT STEP + FIRST-COMMENT TEASE (10-15w) -> 04 SEAMLESS LOOP BRIDGE BACK TO HOOK (6-9w, zero 3-2-1 or Pick A/B quiz))."
        ),
        "long_sections": "THE HEAT / REAL-LIFE MOMENT / VERIFIED PROPHETIC DUA / SUBTLE MEANING / EVERYDAY MIND SCIENCE PT 1 / EVERYDAY MIND SCIENCE PT 2 / COMMON MISTAKE #1 / COMMON MISTAKE #2 / DAILY SHIFT 1 / DAILY SHIFT 2 / 7-DAY RESET / GUIDED 60S PAUSE / CLOSING",
        "short_badge_example": "01 • CALM THE STORM",
    },
    "prophetic_habits": {
        "format_name": "Format 2: Luminous Prayer Sky (Ref #2 — 5-Prayer Sky + Mosque Water Reflection)",
        "visual_style": "islamic_luminous_sky",
        "nature_audio": "dawn_breeze",
        "rhythm_rules": (
            "- Tone: Warm, reassuring, practical step-by-step Prophetic habit coaching.\n"
            "- Visual context: Shifting 5-prayer sky (Fajr -> Dhuhr -> Asr -> Maghrib -> Isha) with mosque & palm silhouette reflected in calm water, showing the verified Amiri Arabic calligraphy card + glowing step dots.\n"
            "- Headline rule: Keep every `visual_headline` <= 5 words so it fits cleanly above the Arabic calligraphy card.\n"
            "- Rhythm: 18-24s Viral Sniper Seamless-Loop Shorts (34-46 English words total across 4 tight Grade 4-5 beats: 01 EMOTIONAL PAIN HOOK (7-12w, zero save begging) -> [4-8s Arabic] -> 02 LIVED SHIFT (8-13w) -> 03 TONIGHT STEP + FIRST-COMMENT TEASE (10-15w) -> 04 SEAMLESS LOOP BRIDGE BACK TO HOOK (6-9w, zero 3-2-1 or Pick A/B quiz))."
        ),
        "long_sections": "REFLECT / THE MODERN STRUGGLE / THE VERIFIED SUNNAH / EVERYDAY BRAIN SCIENCE PT 1 / WHY WILLPOWER FAILS / BRAIN SCIENCE PT 2 / STEP 1 / STEP 2 / STEP 3 / COMMON MISTAKE / 7-DAY CHALLENGE / GUIDED PAUSE / CLOSING",
        "short_badge_example": "01 • REFLECT",
    },
    "sunnah_paper_story": {
        "format_name": "Format 3: Paper-Cutout 3D Craft (Ref #3 — Pastel Sky Diorama & Faceless Narrator)",
        "visual_style": "islamic_paper_craft",
        "nature_audio": "dawn_breeze",
        "rhythm_rules": (
            "- Tone: Friendly, bright, crisp visual explainer—feels like a warm storybook lesson anyone from teen to adult enjoys sharing.\n"
            "- Visual context: Pastel sky-blue 3D layered paper-cutout diorama with curling wall calendar, open 3D paper book, layered emerald paper hills, Islamic arch medallion.\n"
            "- Headline rule: Keep every `visual_headline` bold and <= 4 words (renders as crisp cutout display text at top).\n"
            "- Rhythm: 18-24s Viral Sniper Seamless-Loop Shorts (34-46 English words total across 4 tight Grade 4-5 beats: 01 EMOTIONAL PAIN HOOK (7-12w, zero save begging) -> [4-8s Arabic] -> 02 LIVED SHIFT (8-13w) -> 03 TONIGHT STEP + FIRST-COMMENT TEASE (10-15w) -> 04 SEAMLESS LOOP BRIDGE (6-9w))."
        ),
        "long_sections": "OPENING STORY / EVERYDAY QUESTION / VERIFIED HADITH / WHY IT MATTERS / BRAIN SCIENCE PT 1 / BRAIN SCIENCE PT 2 / COMMON MISTAKE / PRACTICAL STEP 1 / PRACTICAL STEP 2 / PRACTICAL STEP 3 / WEEKLY RHYTHM / GUIDED PAUSE / CLOSING",
        "short_badge_example": "01 • STORY",
    },
    "quran_mental_peace": {
        "format_name": "Format 4: Obsidian & Gold Visualizer (Ref #4 — Luxury 24k Gold Sunburst + Real Qari)",
        "visual_style": "islamic_gold_visualizer",
        "nature_audio": "gentle_rain",
        "rhythm_rules": (
            "- Tone: Deeply serene, intimate, unhurried late-night reflection—every sentence feels like a calm breath of peace.\n"
            "- Visual context: Pitch-black obsidian canvas with a glowing 24k gold voice-reactive radial sunburst visualizer and word-by-word gold Arabic & English karaoke. Real uncut Syaikh Mishary Alafasy Qur'an tilawah plays automatically right after Scene 1!\n"
            "- Headline rule: Keep every `visual_headline` <= 5 words because it displays inside a sleek bottom gold insight pill.\n"
            "- Rhythm: 18-25s Viral Sniper Seamless-Loop Shorts (32-44 English words total so uncut real Qari tilawah stays <=25s total, 4 crisp beats: 01 EMOTIONAL HOOK (7-11w) -> [Uncut Qari <=9.5s] -> 02 AYAH SHIFT (8-12w) -> 03 TONIGHT STEP + FIRST-COMMENT TEASE (10-14w) -> 04 SEAMLESS LOOP BRIDGE (6-8w))."
        ),
        "long_sections": "QUIET PAIN / THE MODERN NOISE / THE AYAH / SUBTLE LINGUISTIC MEANING / CALM MIND SCIENCE PT 1 / HIDDEN NOISE / CALM MIND SCIENCE PT 2 / DAILY ANCHOR 1 / DAILY ANCHOR 2 / LIVING THE VERSE / 7-NIGHT EXPERIMENT / GUIDED BREATH / CLOSING PEACE",
        "short_badge_example": "01 • QUIET PAIN",
    },
    "sunnah_particle_map": {
        "format_name": "Format 5: Cosmic Particle Map (Ref #5 — Al-Kahfi Morphing Particle Constellations)",
        "visual_style": "islamic_particle_map",
        "nature_audio": "calm_water",
        "rhythm_rules": (
            "- Tone: Structured, illuminating wisdom mapping—breaks timeless Prophetic frameworks into crystal-clear mental landmarks.\n"
            "- Visual context: Mood-shifting cosmic canvas where luminous particles morph across symbolic shapes (crescent, cave arch, 1/3 balance rings, brain waves).\n"
            "- Headline rule: Keep every `visual_headline` punchy and <= 5 words (renders in bold uppercase at the top).\n"
            "- Rhythm: 18-24s Viral Sniper Seamless-Loop Shorts (34-46 English words total across 4 tight Grade 4-5 beats: 01 FRAMEWORK PAIN HOOK (7-12w) -> [4-8s Arabic] -> 02 WISDOM SHIFT (8-13w) -> 03 TONIGHT STEP + FIRST-COMMENT TEASE (10-15w) -> 04 SEAMLESS LOOP BRIDGE (6-9w))."
        ),
        "long_sections": "THE FRAMEWORK / WHY THIS TRAP WINS / THE VERIFIED SOURCE / BRAIN SCIENCE PT 1 / THE MODERN TRAP / BRAIN SCIENCE PT 2 / KEY INSIGHT 1 / KEY INSIGHT 2 / DAILY SHIFT 1 / DAILY SHIFT 2 / 7-DAY AUDIT / GUIDED PAUSE / CLOSING",
        "short_badge_example": "01 • FRAMEWORK",
    },
    "hadith_cinematic_story": {
        "format_name": "Format 6: Cinematic Visual Metaphor (Ref #6 — Ocean Needle, Twilight Plains & Sunset)",
        "visual_style": "islamic_cinematic_metaphor",
        "nature_audio": "calm_water",
        "rhythm_rules": (
            "- Tone: Deeply reflective, cinematic storytelling—short poetic spoken lines that paint vivid visual metaphors (needle in the ocean, endless plain, quiet surrender at sunset).\n"
            "- Visual context: Full-bleed atmospheric scenes shifting beat-by-beat with crisp active highlighted storytelling subtitles.\n"
            "- Headline rule: Keep every `visual_headline` <= 5 words.\n"
            "- Rhythm: 18-24s Viral Sniper Seamless-Loop Shorts (34-46 English words total across 4 tight Grade 4-5 beats: 01 EMOTIONAL METAPHOR HOOK (7-12w) -> [4-8s Arabic] -> 02 WISDOM SHIFT (8-13w) -> 03 TONIGHT STEP + FIRST-COMMENT TEASE (10-15w) -> 04 SEAMLESS LOOP BRIDGE (6-9w))."
        ),
        "long_sections": "THE METAPHOR / REAL-LIFE STORY / AUTHENTIC SOURCE / SEEING CLEARLY / MINDSET SCIENCE PT 1 / LETTING GO / MINDSET SCIENCE PT 2 / QUIET COURAGE 1 / QUIET COURAGE 2 / DAILY REFLECTION / 7-DAY SHIFT / GUIDED PAUSE / CLOSING",
        "short_badge_example": "01 • METAPHOR",
    },
}


def _load_competitor_hook_block() -> str:
    """Optionally inject weekly competitor winning hook patterns from output/competitor_insights.json."""
    p = Path(__file__).resolve().parent.parent / "output" / "competitor_insights.json"
    if not p.exists():
        return ""
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        pats = [str(x).strip() for x in (data.get("winning_hook_patterns") or []) if str(x).strip()][:3]
        if not pats:
            return ""
        lines = "\n".join(f"- {x}" for x in pats)
        return f"\nWEEKLY COMPETITOR HOOK INTELLIGENCE (apply style only, never copy titles):\n{lines}\n"
    except Exception:
        return ""


def _build_gemini_prompt(idea: TopicIdea, config: dict[str, Any], include_long: bool = True) -> str:
    channel = config.get("channel", {})
    lang = channel.get("language", "en")
    if lang == "en":
        pillar_id = getattr(idea, "pillar", "prophetic_habits") or "prophetic_habits"
        pillar_label = getattr(idea, "pillar_label", "Prophetic Habits & Daily Sunnah") or "Prophetic Habits & Daily Sunnah"
        dalil = getattr(idea, "dalil", None) or {}
        dalil_block = ""
        if isinstance(dalil, dict) and dalil.get("citation"):
            dalil_block = (
                "\nVERIFIED AUTHENTIC ISLAMIC SOURCE (LOCKED — USE THIS EXACT SOURCE & NEVER INVENT OTHER VERSE/HADITH NUMBERS):\n"
                f"- Arabic: {dalil.get('arabic', '')}\n"
                f"- Transliteration: {dalil.get('transliteration', '')}\n"
                f"- Translation: {dalil.get('translation', '')}\n"
                f"- Verified Citation: {dalil.get('citation', '')}\n"
            )
        dalil_block += _load_competitor_hook_block()
        ch_outline = getattr(idea, "chapter_outline", None) or []
        long_fmt = str(getattr(idea, "long_format", "") or "").strip()
        long_guide_block = ""
        if ch_outline or long_fmt:
            steps_txt = "\n".join(f"  * Scene {i}: {lbl}" for i, lbl in enumerate(ch_outline[:14], start=1))
            long_guide_block = (
                f"\nHIGH-SEARCH YOUTUBE LONG BLUEPRINT ({long_fmt or 'deep_dive_guide'} — 9-11 MIN WATCH-TIME):\n"
                "- Open-Loop 0:00-0:45 Retention Hook: Scene 1 must name the painful loop AND tease the closing step.\n"
                "- Follow these exact search-indexed chapters across `youtube_long.scenes` AND include `Chapters:\\n00:00 ...` inside `youtube_long.description`:\n"
                f"{steps_txt}\n"
            )

        # ANTI-RANCU ISOLATION: Studio v21 Islamic formats get a pure, dedicated prompt with ZERO legacy POV bloat!
        active_profile = ISLAMIC_FORMAT_PROFILES.get(pillar_id)
        if active_profile is None and pillar_id == "islamic_science_qa_pov":
            active_profile = {
                "format_name": "Format 6 (Pillar 6): Islamic Science 3D Diorama Q&A",
                "visual_style": "islamic_science_qa_3d",
                "nature_audio": "dawn_breeze",
                "rhythm_rules": (
                    "- Tone: Curious, crisp, awe-inspiring 3D educational science Q&A — immediately answers what happens in the brain/body when practicing Sunnah.\n"
                    "- Visual context: Clean tactile 3D isometric miniature clay diorama scenes in cobalt blue, soft mint, and warm oak studio lighting.\n"
                    "- Headline rule: Keep every `visual_headline` bold and <= 5 words.\n"
                    "- Rhythm: 18-24s Viral Sniper Seamless-Loop Shorts (34-46 English words total across 4 tight beats: 01 CURIOSITY PAIN HOOK (7-12w) -> [4-8s Arabic] -> 02 BODY-BRAIN SHIFT (8-13w) -> 03 TONIGHT STEP + FIRST-COMMENT TEASE (10-15w) -> 04 SEAMLESS LOOP BRIDGE (6-9w))."
                ),
                "long_sections": "THE SCIENCE QUESTION / EVERYDAY MYTH / VERIFIED ISLAMIC SOURCE / BRAIN & BODY SCIENCE PT 1 / BRAIN & BODY SCIENCE PT 2 / COMMON MISTAKE / PRACTICAL PROTOCOL 1 / PRACTICAL PROTOCOL 2 / 7-DAY CHALLENGE / GUIDED REFLECTION / CLOSING",
                "short_badge_example": "01 • 3D SCIENCE Q&A",
            }
        if active_profile is not None:
            prof = active_profile
            if not include_long:
                return f"""You are a Master Reflective Islamic Wisdom & Everyday Brain Science Storyteller for '{channel.get('name')}' ({channel.get('handle')}).
You are authoring EXCLUSIVELY for ONE locked Format Package (SHORTS-ONLY FAST MODE — omit youtube_long to prevent timeouts).

LOCKED FORMAT PACKAGE:
- Format: {prof['format_name']}
- Pillar: {pillar_label} ({pillar_id})
- Locked Visual Engine: {prof['visual_style']}
- Locked Audio Ambiance: {prof['nature_audio']} (100% instrument-free nature soundscape + calm narrator voice)
- Audience: {channel.get('target_audience')}
- Social CTA: {channel.get('cta_social')}

CORE IDEA:
- Topic: {idea.topic}
- Unique Angle: {idea.angle}
- Opening Hook: {idea.hook}
- Keywords: {", ".join(idea.keywords or [])}
{dalil_block}
LOCKED FORMAT RHYTHM & STRUCTURE:
{prof['rhythm_rules']}

ISLAMIC ACCURACY, ADAB & PLAIN-ENGLISH RULES (NON-NEGOTIABLE):
1. ZERO FABRICATION: NEVER guess or invent Qur'an verse numbers or Hadith numbers. Anchor strictly to the Verified Citation above.
2. ADAB & RESPECT: Speak of Allah and Prophet Muhammad (peace be upon him) with sincere reverence. Strictly NO human faces, NO Prophets, NO text in visual_prompt.
3. PLAIN EVERYDAY ENGLISH (GRADE 4-6 CLARITY): Warm, soulful, short spoken sentences — ZERO textbook jargon ("prefrontal cortex", "amygdala", "neural correlates", "cognitive load", "executive function", "melatonin").
4. WARM HUMAN CONVERSATION: Natural contractions ("you're", "don't", "it's", "let's"), zero robotic clichés, zero copy-paste caption spam.

Return ONLY valid JSON with these exact 3 keys (`shorts_reels_tiktok`, `carousel_social`, `story_acts`):
{{
  "shorts_reels_tiktok": {{
    "title": "Ultra-crisp mobile-safe vertical title strictly MAX 48 chars (ZERO parentheses, ZERO colons, complete phrase)",
    "hook_text": "2-4 word visual hook",
    "caption_yt_shorts": "Unique warm YouTube Shorts caption specific to this topic with verified citation + gentle topic-specific question + 4 relevant hashtags (NO external URLs)",
    "caption_tiktok": "Unique TikTok caption with gentle reflection question + 4 hashtags",
    "caption_ig_reels": "Unique Instagram Reels caption with verified citation + gentle save/share reminder + 4 hashtags",
    "hashtags": ["#IslamicReminders", "#Sunnah", "#QuranWisdom", "#HabitSains"],
    "scenes": [
      {{
        "scene_no": 1,
        "badge": "{prof['short_badge_example']}",
        "visual_headline": "Crisp short vertical headline (max 4 words)",
        "narration": "Warm 1-on-1 conversational storytelling line matching this beat's exact word range.",
        "visual_prompt": "Serene vertical 9:16 luminous Islamic sky/geometry/nature visual (strictly NO prophets, NO faces, NO text)"
      }}
    ]
  }},
  "carousel_social": {{
    "title": "Human editorial title (max 58 chars)",
    "post_threads": "Short warm reflective Threads post (<420 chars) unique to this topic with crisp line breaks, verified wisdom, and 1 gentle question",
    "post_facebook": "Engaging warm Facebook Reel caption unique to this topic with verified citation & question + 4 hashtags",
    "caption_linkedin": "Thoughtful short LinkedIn reflection connecting this Prophetic habit with calm focus",
    "thread_x": ["1/3 Hook", "2/3 Authentic wisdom & citation", "3/3 Tonight's gentle step"],
    "hashtags": ["#IslamicReminders", "#Sunnah", "#QuranWisdom", "#HabitSains"]
  }},
  "story_acts": {{
    "hook_kicker": "2-4 word urgent hook label",
    "before_label": "4-6 word everyday pain contrast",
    "after_label": "4-6 word Sunnah shift contrast",
    "stat_badge": "3-5 word brain/habit benefit badge",
    "core_lesson": "One crystal-clear 8-12 word takeaway sentence",
    "scene2_story": "10-13w warm storytelling sentence unpacking what the Dalil means for real life",
    "scene3_action": "10-13w brain-science AHA + 1 tiny step for tonight"
  }}
}}

Strict Studio v26 18-24s Viral Sniper Seamless-Loop DNA:
- shorts_reels_tiktok.title MUST be <=48 chars, complete phrase, ZERO parentheses, ZERO citations.
- shorts_reels_tiktok.scenes MUST have EXACTLY 4 beats totaling 32-46 spoken English words (~18-24s total runtime including Arabic recitation):
  * Scene 1 (Visceral Pain Hook, 7-12w): Emotional ache in first 2 seconds (ZERO "Hey friend", ZERO "Save this first").
  * Scene 2 (Lived Shift, 8-13w): Plain-English meaning of the Ayah/Hadith (never read verse numbers aloud).
  * Scene 3 (Tonight Step + First-Comment Tease, 10-15w): Tiny 5-second step tonight + "Full words are in the first comment."
  * Scene 4 (Seamless Loop Bridge, 6-9w): Smooth 1-line closer looping right back into Scene 1 (FORBID "Three, two, one" or "Pick A/B").
"""
            return f"""You are a Master Reflective Islamic Wisdom & Everyday Brain Science Storyteller for '{channel.get('name')}' ({channel.get('handle')}).
You are authoring EXCLUSIVELY for ONE locked Format Package—do NOT mix styles from any other format.

LOCKED FORMAT PACKAGE:
- Format: {prof['format_name']}
- Pillar: {pillar_label} ({pillar_id})
- Locked Visual Engine: {prof['visual_style']}
- Locked Audio Ambiance: {prof['nature_audio']} (100% instrument-free nature soundscape + calm narrator voice)
- Audience: {channel.get('target_audience')}
- YouTube CTA: {channel.get('cta_youtube')}
- Social CTA: {channel.get('cta_social')}

CORE IDEA:
- Topic: {idea.topic}
- Unique Angle: {idea.angle}
- Opening Hook: {idea.hook}
- Keywords: {", ".join(idea.keywords or [])}
{dalil_block}{long_guide_block}
LOCKED FORMAT RHYTHM & STRUCTURE:
{prof['rhythm_rules']}

ISLAMIC ACCURACY, ADAB & PLAIN-ENGLISH RULES (NON-NEGOTIABLE):
1. ZERO FABRICATION: NEVER guess or invent Qur'an verse numbers or Hadith numbers. Anchor strictly to the Verified Citation above.
2. ADAB & RESPECT: Speak of Allah and Prophet Muhammad (peace be upon him) with sincere reverence and calm warmth. In EVERY `visual_prompt`, strictly forbid depicting Prophets, sacred figures, or human faces—use luminous mosque silhouettes, twilight skies, water reflections, starlight, Islamic geometry, rain, meadows, or glowing symbolic light instead.
3. PLAIN EVERYDAY ENGLISH (GRADE 6-7 CLARITY): Warm, soulful, short spoken sentences—ZERO textbook jargon! STRICTLY FORBIDDEN words anywhere in titles or narration: "prefrontal cortex", "amygdala", "coupling", "neural correlates", "cognitive load", "memory consolidation", "executive function", "ultradian", "melatonin", "cortical", "bandwidth".
4. WARM FRIENDLY HUMAN CONVERSATION: Write every spoken narration line like a kind, relaxed, encouraging friend sharing peaceful wisdom over tea—never a stiff textbook or shouting hype anchor. Use gentle everyday contractions ("you're", "don't", "it's", "here's", "let's") and clean punctuation pauses where a person naturally breathes.

Return ONLY valid JSON with this exact schema:
{{
  "youtube_long": {{
    "title": "Search-intent SEO + curiosity title strictly MAX 60 chars using real phrases viewers search (e.g. 'Stop Overthinking at Night: Prophetic Calm Science')",
    "alt_titles": ["A/B Alt 1 (max 60 chars)", "A/B Alt 2 (max 60 chars)", "A/B Alt 3 (max 60 chars)"],
    "description": "Warm YouTube description with reflective hook, verified citation, everyday science takeaways, chapter timestamps spanning 8-10 minutes, CTA, and hashtags",
    "tags": ["tag1", "tag2", "tag3", "tag4", "tag5", "tag6", "tag7", "tag8"],
    "thumbnail": {{
      "badge": "1-2 word micro stamp (e.g. QUR'AN 13:28, 1400 YRS AGO, 3-SEC RESET)",
      "headline": "ULTRA-PUNCHY 2-4 WORD CURIOSITY HOOK that NEVER repeats the full title (e.g. STILL LOUD INSIDE?, STOP ASKING TOO SMALL!, 4 HIDDEN TRAPS, ANGRY? SIT DOWN!)",
      "subheadline": "Short 2-word right-side visual stamp (e.g. 1 DROP VS OCEAN, BRAIN REWIRE)",
      "visual_prompt": "High-contrast dramatic luminous Islamic visual metaphor (strictly NO prophets, NO faces, NO text)"
    }},
    "scenes": [
      {{
        "scene_no": 1,
        "section": "{prof['long_sections']}",
        "visual_headline": "Crisp short title (max 5 words)",
        "bullet_points": ["Point 1", "Point 2", "Point 3"],
        "on_screen_callout": "1-line calm insight",
        "narration": "Deep, warm, conversational storytelling narration (90-120 spoken words, ~38-48 seconds when spoken) so all 12 chapters combine to an 8-10 minute YouTube Long video.",
        "visual_prompt": "Serene luminous Islamic landscape or symbolic light illustration (strictly NO prophets, NO faces, NO text)"
      }}
    ]
  }},
  "shorts_reels_tiktok": {{
    "title": "Ultra-crisp mobile-safe vertical title strictly MAX 48 chars so it NEVER cuts off",
    "hook_text": "2-4 word visual hook",
    "caption_yt_shorts": "YouTube Shorts caption with verified citation + A/B question + hashtags",
    "caption_tiktok": "TikTok caption with gentle A/B reflection question + hashtags",
    "caption_ig_reels": "Instagram Reels caption with verified citation + save/share CTA + hashtags",
    "hashtags": ["#IslamicReminders", "#Sunnah", "#QuranWisdom", "#HabitSains", "#MentalPeace"],
    "scenes": [
      {{
        "scene_no": 1,
        "badge": "{prof['short_badge_example']}",
        "visual_headline": "Crisp short vertical headline (max 4 words)",
        "narration": "Warm 1-on-1 conversational Save-First storytelling line matching this beat's exact word range.",
        "visual_prompt": "Serene vertical 9:16 luminous Islamic sky/geometry/nature visual (strictly NO prophets, NO faces, NO text)"
      }}
    ]
  }},
    "carousel_social": {{
    "title": "Human editorial magazine title (max 58 chars)",
    "slides": [
      {{
        "slide_no": 1,
        "badge": "EDITORIAL COVER",
        "headline": "Short soulful editorial cover headline (4-8 words, warm & human — NO clickbait)",
        "body": "1-2 gentle human sentences drawing the reader in (max 24 words)",
        "highlight": "Short quiet kicker (3-5 words)",
        "visual_prompt": "Serene luminous Islamic twilight/geometric art (strictly NO prophets, NO faces, NO text)"
      }},
      {{
        "slide_no": 2,
        "badge": "THE SACRED SOURCE",
        "headline": "Short context title for the verified verse/Hadith",
        "body": "1 short warm reflection sentence explaining the depth of this verified source (Slide 2 auto-renders the verified full-harakat Arabic calligraphy, transliteration & translation above this note)",
        "highlight": "Verified citation",
        "visual_prompt": "Illuminated manuscript framing (NO text)"
      }},
      {{
        "slide_no": 3,
        "badge": "EVERYDAY MIND SCIENCE",
        "headline": "Clear 4-7 word title explaining what changes in the mind",
        "body": "2 plain-English Grade 6-7 sentences explaining why this Sunnah calms the brain (ZERO textbook jargon)",
        "highlight": "Calm clarity insight",
        "visual_prompt": "Minimalist calm mind diagram (NO text)"
      }},
      {{
        "slide_no": 4,
        "badge": "TODAY'S PRACTICE",
        "headline": "How to Live This Today (3-6 words)",
        "body": "1) First gentle 1-sentence step. 2) Second gentle 1-sentence step. 3) Third gentle 1-sentence step.",
        "highlight": "One warm memorable 1-line margin takeaway",
        "visual_prompt": "Pocket journal checklist aesthetic (NO text)"
      }},
      {{
        "slide_no": 5,
        "badge": "KEEPSAKE",
        "headline": "Memorable standalone keepsake quote (8-12 words)",
        "body": "Warm 1-sentence closing inviting readers to bookmark & share peace",
        "highlight": "Save for a noisy day",
        "visual_prompt": "Minimalist keepsake poster art (NO text)"
      }}
    ],
    "caption_instagram": "Warm reflective Instagram carousel caption with verified citation + save/share CTA + hashtags",
    "caption_linkedin": "Thoughtful LinkedIn reflection connecting timeless Prophetic wisdom with everyday focus science + gentle question",
    "thread_x": ["1/5 Reflective hook + 🧵", "2/5 Authentic wisdom & citation", "3/5 Everyday mind science", "4/5 One gentle daily habit", "5/5 Save/share CTA"],
    "post_threads": "Short warm reflective Threads post (<460 chars) with crisp line breaks, verified wisdom, and a gentle question inviting replies",
    "post_facebook": "Engaging warm Facebook Page post with verified citation & question",
    "hashtags": ["#IslamicReminders", "#Sunnah", "#QuranWisdom", "#HabitSains", "#PeaceOfMind"]
  }},
  "story_acts": {{
    "hook_kicker": "2-4 word urgent hook label (e.g. WHY YOU FEEL STUCK)",
    "before_label": "4-6 word everyday pain contrast (e.g. SCROLLING -> RACING MIND)",
    "after_label": "4-6 word Sunnah shift contrast (e.g. 20 QUIET MIN AFTER FAJR)",
    "stat_badge": "3-5 word brain/habit benefit badge (e.g. CALM FOCUS RESTORED)",
    "core_lesson": "One crystal-clear, memorable 8-12 word takeaway sentence",
    "scene2_story": "11-14w warm storytelling sentence unpacking what the Dalil means for real life WITHOUT repeating raw translation",
    "scene3_action": "11-14w brain-science AHA + 1 small practical step in warm 'you' language",
    "ab_choice": {{
      "question": "2-4 WORD INTERACTIVE QUESTION (e.g. WHICH HITS HARDER?)",
      "option_a": "2-3 WORD OPTION A (max 18 chars)",
      "option_b": "2-3 WORD OPTION B (max 18 chars)",
      "countdown_text": "DON'T RUSH..."
    }}
  }}
}}

Strict Studio v26 18-24s Viral Sniper Seamless-Loop DNA (Cinema-Clean + Auto First Comment):
- youtube_long.scenes MUST have 12 to 14 distinct rich chapters (~95-115 spoken words per scene, totaling ~1,200 words = 8-11 minutes!). Cover: Open-Loop Hook (first 45s) -> Modern Pain Loop -> Verified Reference -> Subtle Meaning -> Mind Science Pt 1 -> Why Willpower Fails -> Mind Science Pt 2 -> Common Mistake -> Practical Step 1 -> Step 2 -> 7-Day Challenge -> Guided Breath Reflection -> Closing CTA.
- shorts_reels_tiktok.title MUST be a scroll-stopping <=48-char Pain-Killer curiosity hook with ZERO parentheses, ZERO citations, and ZERO essay colons.
- shorts_reels_tiktok.scenes MUST follow the ultra-tight Viral Sniper Loop DNA across EXACTLY 4 beats totaling 32-46 spoken English words (~18-24s total runtime including 4-9s Arabic recitation, zero 9-box clutter, zero quiz tail):
  * Scene 1 (Visceral Pain Hook, 7-12 words): Name the exact emotional ache in simple Grade 4-5 English in the first 2 seconds (ZERO "Hey friend", ZERO "Save this first", ZERO begging!). Make `visual_headline` a bold 3-5 word hook that NEVER duplicates `story_acts.hook_kicker`.
  * Scene 2 (Lived Shift, 8-13 words): Unpack what the Ayah/Hadith changes in real life in plain human language — never reading citation numbers aloud.
  * Scene 3 (Tonight Step + First-Comment Watch-Time Trigger, 10-15 words): One tiny 5-second step for tonight + `"Full words are in the first comment."`
  * Scene 4 (Seamless Loop Bridge, 6-9 words): Smooth 1-line emotional closer that naturally loops right back into Scene 1's opening ache (FORBID "Three, two, one" and "Pick A/B" quiz tails!).
- carousel_social.slides MUST have exactly 5 slides (Cover, Verified Source/Citation, Everyday Mind Science, Gentle Daily Step, Save/Share CTA).
"""

        # Legacy secular POV/Science prompt path (ONLY used when explicitly invoking legacy pillars!)
        pillar_hint = {
            "pov_survival": "Style focus: Thrilling First-Person 3D POV countdown/survival brain challenge.",
            "everyday_science": "Style focus: Fun, surprising everyday brain/body science.",
            "focus_habits": "Style focus: Relatable everyday phone/focus/procrastination struggle + 1 super-simple habit trick.",
        }.get(pillar_id, "Style focus: Super-simple everyday brain & habit storytelling.")
        return f"""You are a Viral YouTube & Reels Storyteller for '{channel.get('name')}' ({channel.get('handle')}).
Create an original Master Content Blueprint in super-simple everyday spoken English (Grade 6-7 clarity, zero academic jargon).

Channel Profile:
- Scheduled Pillar: {pillar_label} ({pillar_id}) — {pillar_hint}
- Audience: {channel.get('target_audience')}
- Tone: {channel.get('tone')}
- YouTube CTA: {channel.get('cta_youtube')}
- Social CTA: {channel.get('cta_social')}

Core Idea:
- Topic: {idea.topic}
- Unique Angle: {idea.angle}
- Opening Hook: {idea.hook}
- Keywords: {", ".join(idea.keywords or [])}

Return ONLY valid JSON with keys: youtube_long (8 scenes), shorts_reels_tiktok (6 scenes + pov_3d_episode), carousel_social (5 slides).
"""

    lang_label = "Bahasa Indonesia"
    return f"""Kamu adalah Creative Director, YouTube Scriptwriter, dan Social Media Growth Strategist.
Buat Master Content Blueprint lengkap dalam {lang_label} untuk repurpose 1 ide menjadi SEMUA format sekaligus.

Profil Channel:
- Nama: {channel.get('name')} ({channel.get('handle')})
- Niche: {channel.get('niche')}
- Audiens: {channel.get('target_audience')}
- Gaya bahasa: {channel.get('tone')}
- CTA YouTube: {channel.get('cta_youtube')}
- CTA Sosmed: {channel.get('cta_social')}

Ide Utama:
- Topik: {idea.topic}
- Sudut pandang (Angle): {idea.angle}
- Hook awal: {idea.hook}
- Kata kunci: {", ".join(idea.keywords or [])}

Kembalikan HANYA JSON valid dengan struktur persis seperti ini:
{{
  "youtube_long": {{
    "title": "Judul utama SEO + CTR tinggi (max 70 karakter)",
    "alt_titles": ["Alternatif 1", "Alternatif 2", "Alternatif 3"],
    "description": "Deskripsi YouTube lengkap dengan ringkasan, poin penting, CTA, dan hashtag",
    "tags": ["tag1", "tag2", "tag3", "tag4", "tag5", "tag6", "tag7", "tag8"],
    "thumbnail": {{
      "badge": "LABEL SINGKAT (2-3 kata)",
      "headline": "TEKS THUMBNAIL PUNCHY (3-5 kata)",
      "subheadline": "Subteks pendek (4-7 kata)",
      "visual_prompt": "Prompt visual thumbnail cinematic high contrast"
    }},
    "scenes": [
      {{
        "scene_no": 1,
        "section": "HOOK / INTRO / LANGKAH 1 / LANGKAH 2 / STUDI KASUS / CTA",
        "visual_headline": "Judul singkat di layar (max 8 kata)",
        "bullet_points": ["Poin layar 1", "Poin layar 2", "Poin layar 3"],
        "on_screen_callout": "Highlight singkat 1 baris",
        "narration": "Naskah voiceover natural, mengalir, 2-4 kalimat untuk diucapkan narator.",
        "visual_prompt": "Deskripsi visual untuk scene ini"
      }}
    ]
  }},
  "shorts_reels_tiktok": {{
    "title": "Judul Shorts/Reels/TikTok punchy",
    "hook_text": "Teks hook besar 3 detik pertama",
    "caption_yt_shorts": "Caption khusus YouTube Shorts + hashtag",
    "caption_tiktok": "Caption khusus TikTok + CTA komentar + hashtag",
    "caption_ig_reels": "Caption khusus Instagram Reels + CTA save/share + hashtag",
    "hashtags": ["#AI", "#KontenKreator", "#Automasi", "#YouTubeShorts", "#TipsKonten"],
    "scenes": [
      {{
        "scene_no": 1,
        "badge": "01 HOOK",
        "visual_headline": "Headline vertikal singkat",
        "narration": "Narasi padat & cepat 1-2 kalimat.",
        "visual_prompt": "Deskripsi visual 9:16"
      }}
    ]
  }},
  "carousel_social": {{
    "title": "Judul Carousel",
    "slides": [
      {{
        "slide_no": 1,
        "badge": "SLIDE 1/5 • COVER",
        "headline": "Headline cover menarik perhatian",
        "body": "Penjelasan ringkas dan tajam 1-2 kalimat",
        "highlight": "Takeaway / angka kunci",
        "visual_prompt": "Konsep ilustrasi slide"
      }}
    ],
    "caption_instagram": "Caption Instagram carousel storytelling + CTA save & comment + hashtag",
    "caption_linkedin": "Postingan LinkedIn profesional dengan insight terstruktur + pertanyaan diskusi",
    "thread_x": ["Tweet 1 (Hook + 🧵)", "Tweet 2", "Tweet 3", "Tweet 4", "Tweet 5 (CTA)"],
    "post_threads": "Postingan pendek conversational untuk Threads",
    "post_facebook": "Caption ramah diskusi untuk Facebook Page",
    "hashtags": ["#ContentAutomation", "#AIUntukKreator", "#StrategiKonten", "#Produktivitas"]
  }}
}}

Aturan penting:
- youtube_long.scenes HARUS berisi 5 scene terstruktur (Hook, Masalah & Peluang, Framework 3 Tahap, Eksekusi Praktis, Ringkasan & CTA).
- shorts_reels_tiktok.scenes HARUS berisi 4 scene cepat (Hook, Masalah, Solusi Inti, CTA) dengan total durasi baca ~35-50 detik.
- carousel_social.slides HARUS berisi tepat 5 slide (Cover, 3 Insight Inti, Penutup & CTA).
"""


def _strip_json_fences(raw_text: str) -> str:
    txt = (raw_text or "").strip()
    if txt.startswith("```"):
        lines = txt.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        txt = "\n".join(lines).strip()
    return txt


def _generate_with_gemini(
    idea: TopicIdea,
    config: dict[str, Any],
    include_long: bool = True,
) -> tuple[dict[str, Any] | None, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("[scriptwriter] GEMINI_API_KEY not set; using local fallback.", flush=True)
        return None, ""

    import time
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=75000))
    ai_cfg = config.get("ai", {})
    primary_model = str(ai_cfg.get("text_model", "gemini-3.8-flash")).strip()
    candidate_models = list(dict.fromkeys([primary_model, "gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.7-flash"]))
    prompt = _build_gemini_prompt(idea, config, include_long=include_long)
    temp = float(ai_cfg.get("temperature", 0.7))
    required_keys = ("youtube_long", "shorts_reels_tiktok", "carousel_social") if include_long else ("shorts_reels_tiktok", "carousel_social")

    def _try_model(model_name: str) -> dict[str, Any] | None:
        resp = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=temp,
            ),
        )
        cleaned = _strip_json_fences(resp.text or "")
        parsed = json.loads(cleaned)
        if all(k in parsed for k in required_keys):
            return parsed
        print(f"[scriptwriter] Gemini model {model_name} returned incomplete keys: {list(parsed.keys())}", flush=True)
        return None

    for model_name in candidate_models:
        for attempt in range(2):
            try:
                parsed = _try_model(model_name)
                if parsed is not None:
                    print(f"[scriptwriter] Gemini API succeeded with model: {model_name} (include_long={include_long})", flush=True)
                    return parsed, model_name
                break
            except Exception as exc:
                err_s = str(exc)
                print(f"[scriptwriter] Gemini model {model_name} failed (try {attempt+1}, {type(exc).__name__}): {err_s[:180]}", flush=True)
                if attempt == 0 and any(code in err_s for code in ("503", "504", "429", "DEADLINE_EXCEEDED", "UNAVAILABLE")):
                    time.sleep(2.5)
                    continue
                break

    # Auto-discover up to 2 recent text Flash models (skipping image/tts/audio/exp/deprecated 2.5 models)
    try:
        discovered = []
        for m in client.models.list():
            mname = getattr(m, "name", "") or ""
            methods = getattr(m, "supported_actions", None) or getattr(m, "supported_generation_methods", None) or []
            low = mname.lower()
            if (
                "gemini" in low
                and "flash" in low
                and not any(x in low for x in ("image", "tts", "audio", "exp", "2.5", "2.0"))
                and (not methods or any("generateContent" in str(a) for a in methods))
            ):
                discovered.append(mname.replace("models/", ""))
        for model_name in reversed(discovered[-2:]):
            if model_name in candidate_models:
                continue
            try:
                parsed = _try_model(model_name)
                if parsed is not None:
                    print(f"[scriptwriter] Gemini API succeeded with auto-discovered model: {model_name}", flush=True)
                    return parsed, model_name
            except Exception as exc:
                print(f"[scriptwriter] Auto-discovered model {model_name} failed ({type(exc).__name__}): {exc}", flush=True)
    except Exception as exc:
        print(f"[scriptwriter] Model discovery failed: {exc}", flush=True)

    return None, ""


def _truncate_words(text: str, max_len: int) -> str:
    clean = " ".join(text.split())
    if len(clean) <= max_len:
        return clean
    clipped = clean[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return (clipped or clean[: max_len - 3]) + "..."


def _clean_complete_title(text: str, max_len: int = 78) -> str:
    """Trim a video title at natural clause/word boundaries WITHOUT trailing '...' ellipses."""
    clean = " ".join(re.sub(r"\.{2,}|…", "", str(text or "")).split()).strip(" ,;:-—–")
    if not clean:
        return "HabitSains Prophetic Focus"
    if len(clean) <= max_len:
        return clean

    min_head = 10 if max_len <= 40 else 18
    for sep in (" (", " — ", " - ", ": "):
        if sep in clean:
            head = clean.split(sep, 1)[0].strip(" ,;:-—–")
            if min_head <= len(head) <= max_len:
                if head.endswith(("?", "!")) or sep in (" (", " — "):
                    return head
                words_h = head.split()
                while len(words_h) > 3:
                    last_bare = re.sub(r"[^a-zA-Z0-9']", "", words_h[-1]).lower()
                    if last_bare in _DANGLING_TAIL_WORDS:
                        words_h.pop()
                    else:
                        break
                return " ".join(words_h).rstrip(" ,;:-—–")

    prefix = clean[: max_len + 1].rsplit(" ", 1)[0].strip(" ,;:-—–")
    if not prefix or len(prefix) > max_len:
        prefix = clean[:max_len].strip(" ,;:-—–")
    words_p = prefix.split()
    while len(words_p) > 3:
        last_bare = re.sub(r"[^a-zA-Z0-9']", "", words_p[-1]).lower()
        if last_bare in _DANGLING_TAIL_WORDS:
            words_p.pop()
        else:
            break
    result = " ".join(words_p).rstrip(" ,;:-—–&")
    # Clean trailing em-dash + stopword / ampersand artifacts like "Mental &" or "Good Habits—and"
    while re.search(r"(?:[—–\-&]+\s*(?:and|or|the|your|how|why)?|(?:\s+(?:and|or|the|a|an|for|to|of|in|on|with|your|his|its|mental)))$", result, flags=re.IGNORECASE):
        if len(result.split()) <= 3:
            break
        result = re.sub(r"(?:\s*[—–\-&]+\s*[a-zA-Z']*|\s+[a-zA-Z']+)$", "", result).strip(" ,;:-—–&")
    return result or clean[:max_len].strip()


_DANGLING_TAIL_WORDS: frozenset[str] = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "because", "been", "being",
    "but", "by", "can", "could", "did", "do", "does", "for", "from", "had",
    "has", "have", "her", "his", "if", "in", "into", "is", "it", "its", "made",
    "never", "not", "of", "on", "onto", "or", "our", "so", "than", "that",
    "the", "their", "these", "this", "those", "to", "was", "we", "were",
    "which", "while", "who", "whom", "whose", "will", "with", "would", "yet",
    "you", "your",
    "actually", "also", "always", "every", "each", "even", "just", "most",
    "more", "only", "really", "very", "quietly", "slowly", "gently", "instantly",
    "completely", "steals", "builds", "calms", "leaving", "carrying", "making",
    "seeking", "shining", "trying", "beyond", "between", "against", "before",
    "after", "inside", "outside", "without", "within", "through", "about",
    "say", "says", "said", "calls", "called", "change", "changes", "sharpens",
    "steadies", "interrupts", "remembers", "creates", "frees", "restores",
    "brings", "aligns", "proclaimed", "hidden", "morning", "afternoon",
    "entire", "one", "own", "alone", "could", "might", "would", "should", "must", "may", "long", "five",
    "exact", "mature", "daily", "mental", "emotional", "lasting",
    "beneficial", "pure", "accepted", "natural", "physical", "massive",
    "precise", "whole", "entirely", "fast", "closer",
    "blood", "pressure", "kind", "slow", "down", "up", "out", "off", "back", "forward", "through",
    "feels", "feel", "stay", "stays", "turn", "turns", "keep", "keeps", "pull", "pulls", "hits",
})
_SUBORD_STARTERS: tuple[str, ...] = (
    "when ", "while ", "after ", "before ", "if ", "although ", "though ", "because ", "since ", "unless ",
)
_QUESTION_STARTERS: tuple[str, ...] = (
    "why ", "what ", "how ", "when ", "where ", "who ", "which ", "ever ",
    "do ", "does ", "did ", "have ", "has ", "can ", "could ", "would ", "will ",
    "is ", "are ", "was ", "were ", "should ",
)
_ISLAMIC_PILLARS_ALL: frozenset[str] = frozenset(ISLAMIC_FORMAT_PROFILES.keys()) | {"islamic_science_qa_pov"}


def _clean_complete_sentence(text: str, max_words: int = 12) -> str:
    """Return a natural, grammatically complete sentence within `max_words` — zero ellipses cutoffs."""
    raw = re.sub(r"\.{2,}|…", ".", str(text or ""))
    clean = " ".join(raw.split()).strip()
    if not clean:
        return "Take a quiet breath today."

    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]
    cand = sents[0] if sents else clean
    if len(sents) >= 2:
        w0 = len(cand.split())
        w1 = len(sents[1].split())
        if w0 <= 8 and (w0 + w1) <= max_words:
            cand = f"{cand} {sents[1]}"
        elif w0 > max_words and 8 <= w1 <= max_words:
            cand = sents[1]

    orig_is_q = cand.rstrip().endswith("?")

    def _finish(phrase: str, force_period: bool = False) -> str:
        out = " ".join(phrase.split()).strip()
        if not force_period and out.endswith((".", "!", "?")):
            return out
        out = out.rstrip(" .,!?;:-—–")
        if not out:
            return "Take a quiet breath today."
        return out + ("?" if (orig_is_q and not force_period and out.lower().startswith(_QUESTION_STARTERS)) else ".")

    words = cand.split()
    if len(words) <= max_words:
        return _finish(cand)

    low_cand = cand.lower()
    is_subord_lead = low_cand.startswith(_SUBORD_STARTERS)

    # Prefer clause breaks at strong punctuation or subordinating conjunctions with `, `
    for pat in (
        r"\s*[—–;:]+\s*",
        r",\s+(?:and|so|while|because|until|for)\s+",
        r",\s+",
        r"\s+(?:because|instead of)\s+",
    ):
        matches = list(re.finditer(pat, cand, flags=re.IGNORECASE))
        for m in reversed(matches):
            tail_preview = cand[m.end() :]
            if pat == r",\s+":
                if is_subord_lead:
                    continue
                if re.match(r"^[a-zA-Z0-9'-]+,\s+(?:and|or)\b", tail_preview) or re.match(r"^(?:and|or)\b", tail_preview, flags=re.IGNORECASE):
                    continue
            prefix = cand[: m.start()].strip().rstrip(" ,;:-—–")
            pw = prefix.split()
            if 5 <= len(pw) <= max_words:
                last_bare = re.sub(r"[^a-zA-Z0-9']", "", pw[-1]).lower()
                if last_bare not in _DANGLING_TAIL_WORDS:
                    keep_q_p = orig_is_q and prefix.lower().startswith(_QUESTION_STARTERS)
                    return _finish(prefix, force_period=(not keep_q_p and not prefix.endswith("?")))

    if is_subord_lead and "," in cand:
        # Preserve dependent + main clause after `, ` by trimming redundant adjectives if close, or using main clause
        after_c = cand.split(",", 1)[1].strip()
        if 5 <= len(after_c.split()) <= max_words:
            ac_cap = after_c[0].upper() + after_c[1:]
            return _finish(ac_cap, force_period=(not orig_is_q))

    trimmed = words[:max_words]
    while len(trimmed) > 5:
        tail = re.sub(r"[^a-zA-Z0-9']", "", trimmed[-1]).lower()
        if tail in _DANGLING_TAIL_WORDS or tail == "":
            trimmed.pop()
        else:
            break
    trim_sent = " ".join(trimmed)
    keep_q = orig_is_q and trim_sent.lower().startswith(_QUESTION_STARTERS)
    return _finish(trim_sent, force_period=(not keep_q))


def _readable_ab_text(val: str) -> str:
    txt = " ".join(str(val or "").split()).strip()
    if not txt:
        return ""
    if txt.isupper():
        txt = txt.lower()
    txt = re.sub(r"\bi\b", "I", txt)
    for proper, disp in (
        ("allah", "Allah"), ("quran", "Qur'an"), ("qur'an", "Qur'an"), ("sunnah", "Sunnah"),
        ("rajab", "Rajab"), ("shaban", "Sha'ban"), ("sha'ban", "Sha'ban"), ("ramadan", "Ramadan"),
        ("yunus", "Yunus"), ("ad-duha", "Ad-Duha"), ("shukr", "Shukr"), ("sabr", "Sabr"),
        ("fajr", "Fajr"), ("sujood", "Sujood"), ("wudu", "Wudu"), ("dhikr", "Dhikr"),
        ("dua", "Dua"), ("salah", "Salah"), ("qailulah", "Qailulah"), ("friday", "Friday"),
        ("monday", "Monday"), ("hasbunallah", "Hasbunallah"), ("alhamdulillah", "Alhamdulillah"),
        ("ameen", "Ameen"), ("islam", "Islam"), ("mon", "Mon"), ("thurs", "Thurs"), ("thu", "Thu"),
        ("niyyah", "Niyyah"), ("his", "His"),
    ):
        txt = re.sub(rf"\b{re.escape(proper)}\b", disp, txt, flags=re.IGNORECASE)
    return txt


def _clean_dalil_scene2_text(translation: str) -> str:
    """Keep authentic Dalil quotes complete and reverent inside <=15 words (zero mid-verse chops)."""
    clean = " ".join(re.sub(r"\.{2,}|…", ".", str(translation or "")).split()).strip()
    if not clean:
        return "Sincere Prophetic habits anchor your heart in calm."
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if s.strip()]
    if sents and 5 <= len(sents[0].split()) <= 15:
        return _clean_complete_sentence(sents[0], 15)
    words = clean.split()
    if len(words) <= 15:
        return _clean_complete_sentence(clean, 15)
    if "; " in clean:
        head = clean.split("; ", 1)[0].strip()
        if ": " in head:
            head_after = head.split(": ", 1)[1].strip()
            if 6 <= len(head_after.split()) <= 15:
                return head_after[0].upper() + head_after[1:] + ("" if head_after.endswith((".", "!", "?")) else ".")
        if 6 <= len(head.split()) <= 15:
            return head[0].upper() + head[1:] + ("" if head.endswith((".", "!", "?")) else ".")
    for sep in (" — ", ": "):
        if sep in clean:
            parts = [p.strip().rstrip(" ,;:-—–") for p in clean.split(sep) if p.strip()]
            for p in reversed(parts):
                pw = p.split()
                if 6 <= len(pw) <= 15:
                    p_cap = p[0].upper() + p[1:]
                    return p_cap if p_cap.endswith((".", "!", "?")) else f"{p_cap}."
    for m in reversed(list(re.finditer(r",\s+", clean))):
        prefix = clean[: m.start()].strip()
        tail_p = clean[m.end() :]
        if re.match(r"^(?:and|or)\b", tail_p, flags=re.IGNORECASE):
            continue
        if 7 <= len(prefix.split()) <= 15:
            tail = re.sub(r"[^a-zA-Z0-9']", "", prefix.split()[-1]).lower()
            if tail not in _DANGLING_TAIL_WORDS:
                return prefix if prefix.endswith((".", "!", "?")) else f"{prefix}."
    trimmed = _clean_complete_sentence(clean, 15)
    if 6 <= len(trimmed.split()) <= 15:
        return trimmed
    return "Let this Prophetic wisdom anchor your heart in calm today."


def _clean_angle_scene3_text(angle: str) -> str:
    """Turn an editorial `angle` into one crisp, complete plain-English spoken sentence (<=13w)."""
    clean = " ".join(str(angle or "").split()).strip()
    if not clean:
        return "Quiet steady steps calm stress signals and restore focus."
    for sep in ("—and ", "—"):
        if sep in clean:
            head = clean.split(sep, 1)[0].strip().rstrip(" ,;:-—–")
            if 6 <= len(head.split()) <= 13:
                clean = head
                break
    words = clean.split()
    if clean.lower().startswith(("how ", "why ")):
        if len(words) <= 10:
            clean = f"This shows {clean[0].lower() + clean[1:]}"
        else:
            rest = " ".join(words[1:])
            clean = rest[:1].upper() + rest[1:]
    return _clean_complete_sentence(clean, 13)


_PROPER_KEEP_RE = re.compile(
    r"^(?:Allah|Al-|Qur['\u2019]?an|Quran|Prophet|Ramadan|Rajab|Sha['\u2019]?ban|Shaban|Shawwal|Dhul|"
    r"Muharram|Fajr|Dhuhr|Asr|Maghrib|Isha|Wudu|Sujood|Suhoor|Jumu['\u2019]?ah|Friday|Monday|"
    r"Thursday|God|He\b|His\b|I\b|I['\u2019]|Islam|Muslim|Bukhari|Tirmidhi|Sunnah|Ya\b)"
)


def _lowercase_leading_word(sent: str) -> str:
    txt = " ".join(str(sent or "").split()).strip()
    if not txt:
        return txt
    if _PROPER_KEEP_RE.match(txt):
        return txt
    return txt[0].lower() + txt[1:]


def _pain_phrase_from_acts(story_acts: dict[str, Any] | None, dalil: dict[str, Any] | None = None) -> str:
    acts = story_acts if isinstance(story_acts, dict) else {}
    d = dalil if isinstance(dalil, dict) else {}
    raw = " ".join([
        str(acts.get("before_label") or ""),
        str(d.get("translation") or ""),
    ]).lower()
    if any(k in raw for k in ("anger", "temper", "argument", "snapping", "heated", "regret")):
        return "sudden anger"
    if any(k in raw for k in ("overthink", "racing", "loud mind", "1 am", "thoughts", "scattered")):
        return "racing thoughts"
    if any(k in raw for k in ("grief", "sad", "lonely", "pain", "heavy", "closed doors")):
        return "a heavy day"
    if any(k in raw for k in ("guilt", "shame")):
        return "quiet guilt"
    if any(k in raw for k in ("burnout", "exhaust", "tired", "fatigue", "crash", "rush", "hustle")):
        return "daily burnout"
    if any(k in raw for k in ("scroll", "phone", "screen", "noise", "autopilot", "distract")):
        return "endless distraction"
    if any(k in raw for k in ("snack", "meal", "hunger", "brain fog", "fog")):
        return "afternoon brain fog"
    if any(k in raw for k in ("fear", "panic", "worry", "doubt", "scarcity", "anxiety")):
        return "quiet anxiety"
    if any(k in raw for k in ("grudge", "compar", "applause")):
        return "comparison stress"
    if any(k in raw for k in ("freeze", "lazy", "stuck", "wait", "control")):
        return "mental freeze"
    return "daily stress"


def _build_viral_sniper_short_title(
    topic: str,
    dalil: dict[str, Any] | None = None,
    story_acts: dict[str, Any] | None = None,
) -> str:
    """Turn dense essay topics into crisp <=48-char Pain-Killer curiosity Shorts titles."""
    clean = re.sub(r"\([^)]*\)", "", str(topic or "")).strip()
    clean = " ".join(re.sub(r"\.{2,}|…", "", clean).split()).strip(" ,;:-—–")
    if ":" in clean:
        left, right = [p.strip() for p in clean.split(":", 1)]
        low_l = left.lower()
        generic_prefixes = (
            "welcome rajab", "rajab is here", "rajab reflection", "rajab to ramadan",
            "rajab spiritual reset", "the science of", "the 3-month", "the night journey",
            "prophetic ", "authentic ", "minute wisdom",
        )
        if len(right) >= 16 and (any(low_l.startswith(g) for g in generic_prefixes) or "?" in right or len(left) > 36):
            clean = right
        elif len(left) >= 18 and (len(left) <= 44 or len(right) < 16):
            clean = left
        elif len(right) >= 16:
            clean = right
    for sep in ("—and ", " — ", " - "):
        if len(clean) > 46 and sep in clean:
            parts = [p.strip(" ,;:-—–") for p in clean.split(sep) if p.strip()]
            fit_parts = [p for p in parts if 16 <= len(p) <= 48]
            if fit_parts:
                clean = fit_parts[0]
                break
    res = _clean_complete_title(clean, 48)
    if len(res) < 12:
        fallback_h = str((story_acts or {}).get("frame0_headline") or clean).strip()
        res = _clean_complete_title(fallback_h.title() if fallback_h.isupper() else fallback_h, 48)
    return res or "Prophetic Calm Reset"


def _build_sniper_s1_hook(
    nar_s1: str,
    story_acts: dict[str, Any] | None = None,
    dalil: dict[str, Any] | None = None,
) -> str:
    raw = re.sub(r"\s*Save\s+(?:this\s+first\s+)?and\s+share.*$", "", str(nar_s1 or ""), flags=re.IGNORECASE).strip()
    raw = re.sub(r"\s*Want to know why\?\s*$", "", raw, flags=re.IGNORECASE).strip()
    raw = " ".join(re.sub(r"\.{2,}|…", ".", raw).split()).strip()
    # Strip multi-question dash halves cleanly when >13w so questions keep full subject + '?'
    if "—" in raw and len(raw.split()) > 13:
        head_h = raw.split("—", 1)[0].strip().rstrip(",;:-—–")
        if 6 <= len(head_h.split()) <= 12:
            raw = head_h + ("?" if head_h.lower().startswith(_QUESTION_STARTERS) else ".")
    hook = _clean_complete_sentence(raw or "Why does your mind stay loud at night?", 15)
    if len(hook.split()) <= 5 and not hook.endswith(("?", "!")):
        hook = f"{hook} Listen closely."
    return hook


def _build_sniper_s2_shift(nar_s2: str, default_s2: str) -> str:
    cleaned = re.sub(r"^(?:morning,\s*noon,\s*or\s*night|anytime\s+of\s+day|day\s+or\s+night)[—\-\s:,]+", "", str(nar_s2 or ""), flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"^[A-Za-z0-9\s\'\-:().]+reminds us:\s*", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = re.sub(
        r"^(?:this prophetic guidance gently|prophetic wisdom)\s+(?:reminds us|teaches):\s*",
        "",
        cleaned,
        flags=re.IGNORECASE,
    ).strip()
    if not cleaned:
        cleaned = default_s2
    core = _clean_complete_sentence(cleaned, 15)
    if len(core.split()) < 6 and default_s2:
        core = _clean_complete_sentence(default_s2, 15)
    for kw in ("sit down", "breath"):
        if kw in default_s2.lower() and kw not in core.lower():
            core = _clean_complete_sentence(default_s2, 15)
            break
    return core


def _build_sniper_s3_comment_cta(nar_s3: str, story_acts: dict[str, Any] | None = None) -> str:
    raw = re.sub(r"^busy(?:\s+right)?\s+now\?\s*save(?:\s+it)?\s+first[—\-\s:,]+", "", str(nar_s3 or ""), flags=re.IGNORECASE).strip()
    raw = re.sub(r"\bsave\s+(?:this|it)\s+first[.,;:\-\s]*", "", raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r"\s*Full\s+(?:words|text)\s+(?:are\s+)?in\s+(?:the\s+)?first\s+comment\.?", "", raw, flags=re.IGNORECASE).strip()
    raw = " ".join(re.sub(r"\.{2,}|…", ".", raw).split()).strip()
    acts_d = story_acts if isinstance(story_acts, dict) else {}
    lesson = str(acts_d.get("core_lesson") or "").replace(" & ", " and ").strip()
    if lesson and 6 <= len(lesson.split()) <= 12:
        core = lesson if lesson.endswith((".", "!", "?")) else f"{lesson}."
    else:
        core = _clean_complete_sentence(raw or "Try this quiet five-second reset tonight.", 11)
    core = core[0].upper() + core[1:]
    return f"{core} Full text in the first comment."


def _build_sniper_s4_loop_bridge(
    nar_s4: str = "",
    story_acts: dict[str, Any] | None = None,
    dalil: dict[str, Any] | None = None,
) -> str:
    raw = " ".join(re.sub(r"\.{2,}|…", ".", str(nar_s4 or "")).split()).strip()
    low = raw.lower()
    if (
        raw
        and 5 <= len(raw.split()) <= 9
        and "three" not in low
        and "pick a" not in low
        and "don't rush" not in low
        and "comment" not in low
    ):
        return _clean_complete_sentence(raw, 9)
    pain = _pain_phrase_from_acts(story_acts, dalil)
    return f"Come back whenever you face {pain}."


def _build_save_first_s1(
    nar_s1: str,
    story_acts: dict[str, Any] | None = None,
    dalil: dict[str, Any] | None = None,
) -> str:
    return _build_sniper_s1_hook(nar_s1, story_acts=story_acts, dalil=dalil)


def _build_save_first_s2(nar_s2: str, default_s2: str) -> str:
    return _build_sniper_s2_shift(nar_s2, default_s2=default_s2)


def _build_save_first_s3(nar_s3: str, s3_cap: int = 22) -> str:
    return _build_sniper_s3_comment_cta(nar_s3)


def _tighten_shorts_narration(
    scenes: list[dict[str, Any]],
    ab_choice: dict[str, str],
    dalil: dict[str, Any] | None = None,
    pillar_id: str = "",
    story_acts: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Enforce Studio v26 18-24s Viral Sniper Seamless-Loop cadence (4 scenes, 32-52w, zero quiz tail)."""
    if not isinstance(scenes, list) or len(scenes) < 4:
        return scenes
    if pillar_id and pillar_id not in _ISLAMIC_PILLARS_ALL:
        return scenes

    default_s2 = str((story_acts or {}).get("scene2_story") or (dalil or {}).get("translation") or "Sincere habits calm your heart.")
    base_scenes = [dict(s) if isinstance(s, dict) else s for s in scenes[:4]]
    out: list[dict[str, Any]] = []
    for idx, sc in enumerate(base_scenes):
        if not isinstance(sc, dict):
            out.append(sc)
            continue
        item = dict(sc)
        nar = " ".join(str(item.get("narration") or "").split()).strip()
        if idx == 0:
            item["narration"] = _build_sniper_s1_hook(nar, story_acts=story_acts, dalil=dalil)
        elif idx == 1:
            item["narration"] = _build_sniper_s2_shift(nar, default_s2=default_s2)
        elif idx == 2:
            item["narration"] = _build_sniper_s3_comment_cta(nar, story_acts=story_acts)
        elif idx == 3:
            item["scene_no"] = 4
            item["badge"] = "04 • LOOP"
            item["visual_headline"] = "FULL TEXT IN COMMENT"
            item["narration"] = _build_sniper_s4_loop_bridge(nar, story_acts=story_acts, dalil=dalil)
        out.append(item)

    if len(out) == 4:
        max_total_words = 48 if pillar_id == "quran_mental_peace" else 52

        def _tot_words() -> int:
            return sum(len(str(x.get("narration") or "").split()) for x in out if isinstance(x, dict))

        if isinstance(out[1], dict) and _tot_words() > max_total_words:
            s2_cur = str(out[1].get("narration") or "")
            trimmed_s2 = _clean_complete_sentence(s2_cur, 12)
            if not any(k in s2_cur.lower() and k not in trimmed_s2.lower() for k in ("sit down", "breath")):
                out[1]["narration"] = trimmed_s2
        if isinstance(out[2], dict) and _tot_words() > max_total_words:
            s3_cur = str(out[2].get("narration") or "")
            core3 = re.sub(r"\s*Full (?:words|text) (?:are )?in (?:the )?first comment\.?", "", s3_cur, flags=re.IGNORECASE).strip()
            out[2]["narration"] = f"{core3} Full text in first comment." if core3 else "Full text in first comment."
        if isinstance(out[0], dict) and _tot_words() > max_total_words:
            out[0]["narration"] = _clean_complete_sentence(str(out[0].get("narration") or ""), 12)
    return out


REQUIRED_POV_BEATS: tuple[str, ...] = (
    "intro",
    "trap",
    "explain",
    "timer_react",
    "scan",
    "desk",
    "agree",
    "ping",
)
_BEAT_SPEAKERS: dict[str, str] = {
    "intro": "pov",
    "trap": "partner",
    "explain": "partner",
    "timer_react": "pov",
    "scan": "partner",
    "desk": "partner",
    "agree": "pov",
    "ping": "partner",
}
_BADGE_COLORS: tuple[str, ...] = (
    "#E11D48",
    "#F59E0B",
    "#3B82F6",
    "#EC4899",
    "#8B5CF6",
    "#F43F5E",
)


def _clamp_prop(val: Any, max_len: int, fallback: str) -> str:
    raw = " ".join(str(val or "").split()).strip()
    if not raw:
        raw = fallback
    if len(raw) <= max_len:
        return raw
    clipped = raw[:max_len].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return clipped if len(clipped) >= max(4, max_len // 2) else raw[:max_len].rstrip()


def _extract_series_title(topic: str) -> str:
    clean = re.sub(r"\([^)]*\)", "", topic or "")
    clean = re.sub(r"[^A-Za-z0-9\s\-]", " ", clean)
    stop = {
        "why", "how", "the", "your", "what", "does", "do", "is", "are", "of", "to", "in", "for",
        "and", "a", "an", "on", "supports", "support", "affects", "affect", "causes", "cause",
        "makes", "make", "helps", "help", "shows", "show", "secretly", "actually", "really",
        "related", "behind", "about", "into", "with", "from",
    }
    words = [w for w in clean.split() if w]
    key_words = [w for w in words if w.lower() not in stop]
    chosen = (key_words[:3] if len(key_words) >= 2 else words[:3]) or ["FOCUS", "TRAP"]
    title = " ".join(chosen).upper()
    if len(title) > 20:
        title = " ".join(chosen[:2]).upper()[:20].strip()
    return title or "THE FOCUS TRAP"


def _extract_spoken_topic(topic: str) -> str:
    clean = re.sub(r"\([^)]*\)", "", topic or "").strip().rstrip("?!.")
    if ":" in clean:
        left, right = [p.strip() for p in clean.split(":", 1)]
        clean = left if 2 <= len(left.split()) <= 6 else right
    words = clean.split()
    if len(words) > 7:
        clean = " ".join(words[:7])
    return clean or "deep focus"


_VALID_SCENE_ENVS: tuple[str, ...] = (
    "sunrise_bedroom",
    "midnight_study",
    "sunny_cafe_desk",
    "survival_bunker",
    "focus_lab",
)
_VALID_ACTION_PATTERNS: tuple[str, ...] = (
    "nightstand_to_desk",
    "desk_face_down",
    "partner_first_confrontation",
    "coffee_window_pan",
)
_VALID_HERO_PROPS: tuple[str, ...] = (
    "alarm_phone",
    "face_down_phone",
    "coffee_mug",
    "hazard_beacon",
)


def _pick_3d_world_and_action(topic: str, low_blob: str, pillar: str = "") -> tuple[str, str, str]:
    """Select distinct (scene_env, action_pattern, hero_prop) tailored to THIS episode's exact topic & action."""
    if pillar == "pov_survival" or any(k in low_blob for k in ("72 hour", "24 hour", "survive", "challenge", "resets the clock", "locked in", "brain battery", "zero screen", "no phone")):
        return "survival_bunker", "partner_first_confrontation", "hazard_beacon"
    if any(k in low_blob for k in ("coffee", "caffeine")):
        return "sunny_cafe_desk", "coffee_window_pan", "coffee_mug"
    if any(k in low_blob for k in ("face down", "arm's reach", "arm reach", "nearby", "desk", "messy", "clutter", "to-do", "to do", "procrastin", "boring", "lazy")):
        return "midnight_study", "desk_face_down", "face_down_phone"
    if any(k in low_blob for k in ("multitask", "switch", "23-minute", "23 min", "text", "tab", "interrupt", "notification", "lyrics", "reading")):
        return "focus_lab", "desk_face_down", "face_down_phone"
    if any(k in low_blob for k in ("sleep", "insomnia", "bedtime", "midnight", "night", "exhausted", "8 hours", "1 hour later")):
        return "midnight_study", "nightstand_to_desk", "alarm_phone"
    if any(k in low_blob for k in ("morning", "7 am", "7:00", "wake", "sunlight", "alarm")):
        return "sunrise_bedroom", "nightstand_to_desk", "alarm_phone"
    if any(k in low_blob for k in ("shower", "nap", "break", "fried", "tired", "reset", "rest", "doorway")):
        return "sunny_cafe_desk", "partner_first_confrontation", "coffee_mug"

    # Deterministic per-title variety hash so even general topics vary world & camera blocking!
    h = sum(ord(ch) * (i + 1) for i, ch in enumerate((topic or "focus").lower()))
    env = _VALID_SCENE_ENVS[h % len(_VALID_SCENE_ENVS)]
    act = _VALID_ACTION_PATTERNS[(h // 3) % len(_VALID_ACTION_PATTERNS)]
    prop = {
        "sunrise_bedroom": "alarm_phone",
        "midnight_study": "face_down_phone" if act == "desk_face_down" else "alarm_phone",
        "sunny_cafe_desk": "coffee_mug",
        "survival_bunker": "hazard_beacon",
        "focus_lab": "face_down_phone",
    }[env]
    return env, act, prop


def build_topic_matched_pov_3d_episode(
    topic: str,
    angle: str = "",
    hook: str = "",
    scenes_meta: list[dict[str, Any]] | None = None,
    config: dict[str, Any] | None = None,
    pillar: str = "",
) -> dict[str, Any]:
    """Synthesize a plain-English, zero-jargon, beat-locked 8-line 2-speaker 3D POV script & 3D props.

    Designed for instant Grade 6-7 comprehension across ALL 3 rotating pillars:
      - focus_habits: everyday phone, procrastination, distraction & motivation fixes
      - everyday_science: surprising daily brain facts (coffee crash, tired after 8h sleep, shower ideas, naps, lyrics)
      - pov_survival: thrilling @you.have.72hours countdown brain-survival challenges
    """
    cfg = config or {}
    handle = str(cfg.get("branding", {}).get("watermark_text", "@HabitSains"))
    scenes = scenes_meta or []
    blob = " ".join(
        [
            topic or "",
            angle or "",
            hook or "",
            *[f"{s.get('visual_headline', '')} {s.get('on_screen_callout', '')} {s.get('narration', '')}" for s in scenes],
        ]
    )
    low = blob.lower()
    series_title = _extract_series_title(topic)
    spoken_topic = _extract_spoken_topic(topic)
    clean_laptop_title = (
        spoken_topic
        if len(spoken_topic) <= 26
        else _clamp_prop(f"{series_title.title()} Goal", 26, "Today's Big Goal")
    )
    end_sub_line = f"Part 2 reveals what happens next • {handle}"

    stat_match = re.search(r"(\d{1,3}\s?%|\d{1,2}\s?(?:min|minutes|hours|hrs))", blob, re.IGNORECASE)
    extracted_num = ""
    if stat_match:
        extracted_num = stat_match.group(1).upper().replace("MINUTES", "MIN").replace("HOURS", "HRS").strip()

    is_islamic_qa = (
        pillar == "islamic_science_qa_pov"
        or any(k in low for k in ("fajr", "sujood", "prostration", "wudu", "sunnah fasting", "dhikr", "islamic science", "prophetic", "qur'an", "quran"))
    )
    if is_islamic_qa:
        is_fajr = "fajr" in low or "early morning" in low
        is_fast = "fast" in low or "14 hour" in low or "1894" in low
        is_sujood = "sujood" in low or "prostrat" in low or "482" in low
        is_wudu = "wudu" in low or "cool water" in low or "223" in low
        if is_fajr:
            q_loc, q_time, q_stat, q_why = "YOUR BEDROOM • 5:10 AM", "05:10", "3X CLARITY", "Waking before noise aligns your body clock and locks in calm morning barakah."
            opt_a, opt_b = "Wake for Fajr & stay off phone", "Hit snooze for 40 more minutes"
        elif is_fast:
            q_loc, q_time, q_stat, q_why = "STUDY DESK • HOUR 12", "12:15", "SHARP MIND", "Steady fasting stops sugar crashes and flips your brain into clean repair mode."
            opt_a, opt_b = "Keep the Sunnah fast steady", "Break rhythm for quick snacks"
        elif is_sujood:
            q_loc, q_time, q_stat, q_why = "QUIET ROOM • STRESS PEAK", "16:30", "CALM RESET", "Lowering your forehead slows your breathing and signals instant safety to your brain."
            opt_a, opt_b = "Take 2 quiet minutes in Sujood", "Keep scrolling through stress"
        elif is_wudu:
            q_loc, q_time, q_stat, q_why = "MORNING RESET • 30 SEC", "08:05", "COOL SWITCH", "Cool water on your face and wrists triggers your body's natural calm reflex fast."
            opt_a, opt_b = "Pause & make calm Wudu", "Push through with brain fog"
        else:
            q_loc, q_time, q_stat, q_why = "QUIET EVENING • 9:15 PM", "21:15", "CALM HEART", "Slow rhythmic Dhikr lengthens your exhale and shuts down racing worry loops."
            opt_a, opt_b = "Whisper 60 seconds of Dhikr", "Keep overthinking in bed"

        props = {
            "loc_main": q_loc,
            "loc_sub": f"{handle} • Islamic Science Q&A",
            "series_eyebrow": "ISLAMIC SCIENCE Q&A",
            "series_title": series_title,
            "timer_label": "SUNNAH WINDOW",
            "phone_time": q_time,
            "phone_norm_hdr": "CURIOUS QUESTION",
            "phone_norm_cards": [
                ["#0EA5E9", "THE QUESTION", _clamp_prop(spoken_topic, 26, "Why Sunnah Works")],
                ["#10B981", "PROPHETIC WISDOM", "Authentic Sunnah habit"],
                ["#F59E0B", "BRAIN SCIENCE", "Measured calm & clarity"],
            ],
            "phone_cta_norm": "SEE THE SCIENCE",
            "phone_urgent_hdr": "DAILY DISTRACTIONS!",
            "phone_urgent_cards": [
                ["#E11D48", "AUTO-SCROLL", "Steals your quiet window"],
                ["#F59E0B", "NOISE SPIKE", "Stress climbs right back up"],
                ["#3B82F6", "YOUR CHOICE", "Sunnah calm or autopilot?"],
            ],
            "phone_cta_urgent": "CHOOSE CALM",
            "swarm_badges": ["NOISE", "STRESS", "RUSH", "FOG", "DOUBT", "SCROLL"],
            "scan_title": "SUNNAH × BRAIN SCAN",
            "scan_stat": _clamp_prop(q_stat, 14, "CALM RESET"),
            "scan_sub": "PROPHETIC HABIT -> CALM MIND",
            "scan_left_lbl": "DAILY NOISE",
            "scan_right_lbl": "SUNNAH CALM",
            "scan_footer": "VERIFIED SUNNAH + SCIENCE",
            "laptop_hdr": "TODAY • SUNNAH SHIFT",
            "laptop_due": "TRY TODAY",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Clear mind, peaceful focus)",
            "laptop_callout": "1 QUIET SUNNAH = REAL CLARITY",
            "end_top": "PART 1 • WHICH WILL YOU TRY?",
            "option_a": _clamp_prop(opt_a.upper(), 44, "TRY THE SUNNAH HABIT TODAY"),
            "option_b": _clamp_prop(opt_b.upper(), 44, "STAY ON AUTOPILOT & SCROLL"),
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": f"Wait a second — {spoken_topic}? Does it really change how my brain feels?"},
            {"beat": "trap", "speaker": "partner", "text": "Yes! Most people miss this, so they stay stuck in nonstop noise and fatigue."},
            {"beat": "explain", "speaker": "partner", "text": q_why},
            {"beat": "timer_react", "speaker": "pov", "text": "No way — so that simple Sunnah habit was protecting our mind all along?"},
            {"beat": "scan", "speaker": "partner", "text": f"Look at the scan: {q_stat.lower()} — calm breathing, lower stress, sharper focus."},
            {"beat": "desk", "speaker": "partner", "text": "Try it calmly once today before touching your phone and feel the shift yourself."},
            {"beat": "agree", "speaker": "pov", "text": "Okay, I am actually trying this today — no more running on autopilot."},
            {"beat": "ping", "speaker": "partner", "text": "Hold on — what will you choose right now? Comment A or B below!"},
        ]
    elif (
        pillar == "pov_survival"
        or any(k in low for k in ("72 hour", "24 hour", "survive", "challenge", "resets the clock", "locked in", "brain battery", "zero screen", "no phone"))
    ):
        is_night = any(k in low for k in ("midnight", "11:42", "sleep", "night", "tomorrow"))
        loc_main = "YOUR BEDROOM • 11:42 PM" if is_night else "CHALLENGE • HOUR 1"
        phone_time = "11:42" if is_night else "01:00"
        stat_str = extracted_num if extracted_num else "1 TAP = FAIL"
        props = {
            "loc_main": loc_main,
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "3D POV CHALLENGE",
            "series_title": series_title,
            "timer_label": "SURVIVAL CLOCK",
            "phone_time": phone_time,
            "phone_norm_hdr": "CHALLENGE ACTIVE",
            "phone_norm_cards": [
                ["#E11D48", "RULE #1", "Do NOT touch your phone"],
                ["#F59E0B", "BRAIN BATTERY", "Drops every time you peek"],
                ["#3B82F6", "NEW MESSAGES", "14 people just texted you"],
            ],
            "phone_cta_norm": "TAP TO QUIT",
            "phone_urgent_hdr": "3 FINAL TEMPTATIONS!",
            "phone_urgent_cards": [
                ["#E11D48", "URGENT TEXT", "Open this right now?!"],
                ["#F59E0B", "VIRAL VIDEO", "Everyone is watching it"],
                ["#E11D48", "GROUP CHAT", "99+ unread messages!"],
            ],
            "phone_cta_urgent": "GIVE IN NOW",
            "swarm_badges": ["QUIT?", "TAP!", "99+", "PING!", "FAIL", "TRAP"],
            "scan_title": "BRAIN BATTERY SCAN",
            "scan_stat": _clamp_prop(stat_str, 14, "1 TAP = FAIL"),
            "scan_sub": "MOST PEOPLE QUIT FAST",
            "scan_left_lbl": "1 QUICK PEEK",
            "scan_right_lbl": "FOCUS AT 0%",
            "scan_footer": "CHALLENGE: AT RISK",
            "laptop_hdr": "MISSION • FINISH TODAY",
            "laptop_due": "TIME RUNNING OUT",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Stay locked in to win)",
            "laptop_callout": "IGNORE THE PHONE = YOU WIN",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "IGNORE ALL 3 ALERTS & SURVIVE THE CLOCK",
            "option_b": "PEEK FOR 5 SECONDS & FAIL THE CHALLENGE",
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Okay... the timer just started. One quick peek at my phone can't really ruin the whole challenge, right?"},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Pull your hand back! One tap on that glowing screen resets your entire focus clock!"},
            {"beat": "explain", "speaker": "partner", "text": "Here is the rule. Every time you cave in to a quick ping, your brain craves ten more—and your focus battery tanks almost instantly."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... so even a five-second peek really wipes out my battery?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. Most people fold right here in the first hour because boredom feels scary for five minutes."},
            {"beat": "desk", "speaker": "partner", "text": "Look at your desk. Survive just ten quiet minutes on your real goal, and the urge to check your phone drops fast."},
            {"beat": "agree", "speaker": "pov", "text": "Alright, hands off the phone. I'm surviving this clock."},
            {"beat": "ping", "speaker": "partner", "text": "Uh-oh—three loud alerts just hit at once! Your hand is already reaching back toward the screen!"},
        ]
    elif any(k in low for k in ("coffee", "caffeine")):
        props = {
            "loc_main": "YOUR BEDROOM • 7:01 AM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "EVERYDAY SCIENCE",
            "series_title": series_title,
            "timer_label": "ENERGY CLOCK",
            "phone_time": "7:01",
            "phone_norm_hdr": "MORNING ROUTINE",
            "phone_norm_cards": [
                ["#F59E0B", "7:01 AM COFFEE", "Feels great right now..."],
                ["#E11D48", "2:00 PM WALL", "Massive energy crash later"],
                ["#3B82F6", "SLEEPY SIGNAL", "Only paused, not gone"],
            ],
            "phone_cta_norm": "DRINK NOW",
            "phone_urgent_hdr": "2 PM CRASH ALERT!",
            "phone_urgent_cards": [
                ["#E11D48", "EYES HEAVY", "Coffee just wore off!"],
                ["#F59E0B", "CUP #2?", "Ruins your sleep tonight"],
                ["#E11D48", "BRAIN FOG", "Can't focus on work"],
            ],
            "phone_cta_urgent": "MORE COFFEE",
            "swarm_badges": ["CRASH", "TIRED", "2 PM!", "FOG", "TRAP", "LOW"],
            "scan_title": "DAILY ENERGY SCAN",
            "scan_stat": "2 PM CRASH",
            "scan_sub": "SLEEPY SIGNAL FLOODS BACK",
            "scan_left_lbl": "7 AM COFFEE",
            "scan_right_lbl": "2 PM WALL",
            "scan_footer": "WAIT 60-90 MIN AFTER WAKING",
            "laptop_hdr": "AFTERNOON • BIG TASK",
            "laptop_due": "DUE 5:00 PM",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Hard to think at 2 PM)",
            "laptop_callout": "WATER FIRST -> COFFEE LATER",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "DRINK WATER FIRST & WAIT 60 MIN FOR COFFEE",
            "option_b": "CHUG COFFEE AT 7 AM & CRASH AT 2 PM",
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Seven AM already... I feel half asleep. Let me grab coffee right now before I even wake up."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Don't drink coffee the second you open your eyes! That's why you crash hard at two PM!"},
            {"beat": "explain", "speaker": "partner", "text": "Here is why. Coffee doesn't actually erase tiredness—it just hits pause on your brain's sleepy chemical. Drink it too early, and all that tiredness piles up behind a dam."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... so my morning cup is what causes my two PM wall?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. The moment that early caffeine wears off, the dam breaks and your energy drops off a cliff."},
            {"beat": "desk", "speaker": "partner", "text": "Look at the work waiting on your desk. Drink water first, get light in your eyes, and wait an hour for coffee so your energy stays smooth."},
            {"beat": "agree", "speaker": "pov", "text": "Okay, water first... I'll wait an hour for coffee."},
            {"beat": "ping", "speaker": "partner", "text": "Three morning alerts just hit and your brain is begging for instant caffeine—can you really hold out?"},
        ]
    elif any(k in low for k in ("shower", "nap", "lyrics", "music", "doorway", "walking into a room", "time feels faster", "junk food", "crave")):
        is_shower = "shower" in low
        is_nap = "nap" in low
        is_lyrics = "lyrics" in low or "music" in low
        is_door = "doorway" in low or "walking into a room" in low
        props = {
            "loc_main": "YOUR DESK • 2:14 PM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "EVERYDAY SCIENCE",
            "series_title": series_title,
            "timer_label": "BRAIN MODE",
            "phone_time": "2:14",
            "phone_norm_hdr": "WHY DOES THIS HAPPEN?",
            "phone_norm_cards": [
                ["#3B82F6", "NONSTOP NOISE", "Crowds your thinking space"],
                ["#F59E0B", "ZERO QUIET", "Blocks sudden great ideas"],
                ["#E11D48", "BRAIN OVERLOAD", "Makes simple things blurry"],
            ],
            "phone_cta_norm": "KEEP SCROLLING",
            "phone_urgent_hdr": "3 NOISE TRAPS!",
            "phone_urgent_cards": [
                ["#E11D48", "LOUD FEED", "Kills quiet thinking"],
                ["#F59E0B", "NEW VIDEO", "Fills every silent gap"],
                ["#E11D48", "PING ALERT", "Breaks your train of thought"],
            ],
            "phone_cta_urgent": "TAP NOISE",
            "swarm_badges": ["NOISE", "FOG", "PING!", "BUSY", "LOST", "TRAP"],
            "scan_title": "EVERYDAY BRAIN SCAN",
            "scan_stat": "20 MIN MAX" if is_nap else ("NO LYRICS" if is_lyrics else "QUIET = IDEAS"),
            "scan_sub": "WHY YOUR BRAIN ACTS WEIRD",
            "scan_left_lbl": "OVERLOADED",
            "scan_right_lbl": "CRYSTAL CLEAR",
            "scan_footer": "GIVE YOUR BRAIN ROOM TO BREATHE",
            "laptop_hdr": "SMART HABIT • TRY TODAY",
            "laptop_due": "SIMPLE FIX",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Works the very first day)",
            "laptop_callout": "LESS NOISE = SHARPER BRAIN",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "TRY THIS SIMPLE BRAIN FIX TODAY",
            "option_b": "KEEP DOING IT THE OLD TIRED WAY",
            "end_sub": end_sub_line,
        }
        if is_shower:
            explain = "Your brain only connects creative dots when you stop feeding it nonstop noise. In the shower, there's no phone—so your hidden ideas finally pop up."
            scan_line = "Look at this scan. Staring at a screen locks your brain in tunnel vision, while five quiet minutes spark twice as many fresh ideas."
            desk_line = "Look at that stuck task on your desk. Step away for five silent minutes without your phone, and watch the answer hit you."
        elif is_nap:
            explain = "After twenty minutes, your brain drops into super-deep sleep. Wake up in the middle of that at forty-five minutes, and you feel drunk and groggy for hours."
            scan_line = "Look at this scan. A twenty-minute nap refreshes your energy cleanly—while a forty-five minute nap leaves you in heavy brain fog."
            desk_line = "Look at your desk. Set a strict twenty-minute alarm before you lie down so you wake up sharp instead of wrecked."
        elif is_lyrics:
            explain = "Your brain uses the exact same reading zone to process sung words. So when lyrics play, your brain has to keep switching back and forth."
            scan_line = "Look at this scan. Songs with lyrics cut reading speed sharply—forcing you to re-read the exact same sentence three times."
            desk_line = "Look at that work on your desk. Switch to instrumental music or quiet beats and watch how much faster you finish."
        elif is_door:
            explain = "Every time you walk through a doorway, your brain treats the new room like a brand-new chapter—and quietly closes the mental tab from the last room."
            scan_line = "Look at this scan. Crossing a doorway clears short-term memory on purpose so your brain can focus on the new space."
            desk_line = "Look at your desk. Say the one thing you need out loud before standing up, and your brain won't wipe it at the door."
        else:
            explain = f"It feels random, right? With {spoken_topic.lower()}, your brain is just taking a shortcut to save energy—and constant phone noise makes it ten times worse."
            scan_line = "Look at this scan. When your mind is flooded with alerts and stress, clear thinking drops fast and autopilot takes over."
            desk_line = "Look over at your desk. Give yourself ten minutes of calm focus without your phone and notice how fast your head clears."
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Wait a second... why does my brain always do this to me? Let me scroll my phone while I think."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Put that phone down! Your brain isn't broken—there's a crazy simple reason this happens!"},
            {"beat": "explain", "speaker": "partner", "text": explain},
            {"beat": "timer_react", "speaker": "pov", "text": "No way... THAT is actually why that keeps happening to me?!"},
            {"beat": "scan", "speaker": "partner", "text": scan_line},
            {"beat": "desk", "speaker": "partner", "text": desk_line},
            {"beat": "agree", "speaker": "pov", "text": "Whoa, that actually makes total sense. I'll try it now."},
            {"beat": "ping", "speaker": "partner", "text": "Too late—three notifications just buzzed! Your hand is already reaching right back for the screen!"},
        ]
    elif any(k in low for k in ("sleep", "insomnia", "bedtime", "midnight", "night", "exhausted", "8 hours", "1 hour later")):
        props = {
            "loc_main": "YOUR BEDROOM • 11:42 PM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "EVERYDAY SCIENCE",
            "series_title": series_title,
            "timer_label": "SLEEP BATTERY",
            "phone_time": "11:42",
            "phone_norm_hdr": "LATE-NIGHT LOOP",
            "phone_norm_cards": [
                ["#E11D48", "ONE MORE VIDEO", "Tricks brain into daytime"],
                ["#3B82F6", "LATE CHATS", "Keeps your mind racing"],
                ["#F59E0B", "LIGHT SLEEP", "Wake up tired after 8 hrs"],
            ],
            "phone_cta_norm": "WATCH 1 MORE",
            "phone_urgent_hdr": "3 MIDNIGHT TRAPS!",
            "phone_urgent_cards": [
                ["#E11D48", "NEXT EPISODE", "Just 10 minutes more?"],
                ["#F59E0B", "FRIEND TAGGED", "Tap before sleeping"],
                ["#E11D48", "LATE PING", "Steals deep recharge"],
            ],
            "phone_cta_urgent": "OPEN SCREEN",
            "swarm_badges": ["AWAKE", "TIRED", "1 AM!", "PING!", "LATE", "FOG"],
            "scan_title": "DEEP SLEEP SCAN",
            "scan_stat": extracted_num if "%" in extracted_num else "-35% ENERGY",
            "scan_sub": "8 HOURS IN BED, STILL TIRED",
            "scan_left_lbl": "11:42 PM PHONE",
            "scan_right_lbl": "GROGGY MORNING",
            "scan_footer": "DEEP RECHARGE: BLOCKED",
            "laptop_hdr": "TOMORROW • BIG DAY",
            "laptop_due": "STARTS 9 AM",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Needs a rested brain)",
            "laptop_callout": "PHONE OUTSIDE = REAL ENERGY",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "CHARGE PHONE OUTSIDE & SLEEP DEEPLY",
            "option_b": '"JUST ONE MORE VIDEO" UNTIL 1:00 AM',
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Eleven forty-two already... I should sleep, let me just watch one short video first."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Put that glowing screen down! That's why you wake up tired even after eight hours!"},
            {"beat": "explain", "speaker": "partner", "text": "Here is why. Bright late-night videos tell your brain it's still daytime, shutting off your sleep chemical so you stay stuck in light, shallow sleep."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... ten minutes on my phone ruins my sleep quality all night?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. Late scrolling cuts deep recharge sharply—leaving you foggy and cranky all next afternoon."},
            {"beat": "desk", "speaker": "partner", "text": "Look at the work waiting on your desk for tomorrow. Charge your phone outside the bedroom tonight so your brain actually recharges."},
            {"beat": "agree", "speaker": "pov", "text": "Okay, fair point... lights out, phone stays away."},
            {"beat": "ping", "speaker": "partner", "text": "Hear those three midnight pings? One tap right now and you'll still be scrolling at one AM!"},
        ]
    elif any(k in low for k in ("morning", "7 am", "7:00", "wake", "sunlight", "alarm")):
        props = {
            "loc_main": "YOUR BEDROOM • 7:01 AM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "HABITSAINS POV",
            "series_title": series_title,
            "timer_label": "FOCUS WINDOW",
            "phone_time": "7:01",
            "phone_norm_hdr": "19 NOTIFICATIONS",
            "phone_norm_cards": [
                ["#E11D48", "SOCIAL FEED", "14 new likes & comments"],
                ["#3B82F6", "MESSAGES", "3 unread group chats"],
                ["#F59E0B", "SHORT VIDEOS", "Just 2 minutes? Tap now"],
            ],
            "phone_cta_norm": "SWIPE TO SCROLL",
            "phone_urgent_hdr": "3 URGENT ALERTS!",
            "phone_urgent_cards": [
                ["#E11D48", "BOSS • URGENT", "Can you reply right now?!"],
                ["#F59E0B", "VIRAL REEL", "You were tagged in 4 posts"],
                ["#E11D48", "BREAKING NEWS", "Tap to see what happened"],
            ],
            "phone_cta_urgent": "OPEN NOW",
            "swarm_badges": ["99+", "PING!", "MSG", "LIVE", "LIKE", "TRAP"],
            "scan_title": "MORNING FOCUS SCAN",
            "scan_stat": extracted_num if "%" in extracted_num else "-40% FOCUS",
            "scan_sub": "BRAIN FOG FOR 6 HOURS",
            "scan_left_lbl": "7:01 AM SCROLL",
            "scan_right_lbl": "3:00 PM FOG",
            "scan_footer": "FOCUS FUEL: BURNED EARLY",
            "laptop_hdr": "TODAY • BIG PRIORITY",
            "laptop_due": "DUE 5:00 PM",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (0 words written...)",
            "laptop_callout": "PROTECT YOUR FIRST 30 MINUTES",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "LEAVE PHONE AWAY FOR THE FIRST 30 MINUTES",
            "option_b": '"JUST TWO MINUTES" OF BED SCROLLING',
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Ugh... seven AM already. Let me just check my phone for two minutes before getting up."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Don't touch that screen! You're walking straight into the seven AM focus trap!"},
            {"beat": "explain", "speaker": "partner", "text": "Listen closely. You wake up with fresh focus fuel. One bed-scroll burns it on fake excitement—making normal work feel painfully boring all day."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... six whole hours ruined from just two minutes in bed?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. Your focus drops forty percent right after morning scrolling, and brain fog hangs on till afternoon."},
            {"beat": "desk", "speaker": "partner", "text": "Look at that work on your desk. Keep the phone away for your first thirty minutes so your brain stays sharp."},
            {"beat": "agree", "speaker": "pov", "text": "Okay, okay... I won't check it yet."},
            {"beat": "ping", "speaker": "partner", "text": "There it goes—three loud alerts hitting at once! Your hand is already reaching back for it!"},
        ]
    elif any(k in low for k in ("multitask", "switch", "23-minute", "23 min", "text", "interrupt", "notification", "tab")):
        props = {
            "loc_main": "YOUR DESK • 2:14 PM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "HABITSAINS POV",
            "series_title": series_title,
            "timer_label": "FOCUS CLOCK",
            "phone_time": "2:14",
            "phone_norm_hdr": "1 TEXT = 23 MIN LOST",
            "phone_norm_cards": [
                ["#3B82F6", "QUICK TEXT", "Takes 10 sec, costs 23 min"],
                ["#F59E0B", "NEW EMAIL", "Pulls mind off your work"],
                ["#E11D48", "APP PING", "Resets your whole flow"],
            ],
            "phone_cta_norm": "PEEK 10 SECS",
            "phone_urgent_hdr": "3 DISTRACTION PINGS!",
            "phone_urgent_cards": [
                ["#E11D48", "TEAM CHAT", "Quick question right now"],
                ["#F59E0B", "INBOX +4", "Urgent? Or just noise?"],
                ["#E11D48", "APP ALERT", "1 glance = 23 min lost"],
            ],
            "phone_cta_urgent": "CHECK NOW",
            "swarm_badges": ["23 MIN", "PING!", "TEXT", "TAB+", "NOISE", "LOST"],
            "scan_title": "FOCUS LOSS SCAN",
            "scan_stat": "23 MIN LOST",
            "scan_sub": "FROM ONE 10-SEC CHECK",
            "scan_left_lbl": "10 SEC TEXT",
            "scan_right_lbl": "23 MIN GONE",
            "scan_footer": "BRAIN STUCK ON OLD MESSAGE",
            "laptop_hdr": "ONE TASK • ZERO PINGS",
            "laptop_due": "DUE 5:00 PM",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (1 tab open, phone silent)",
            "laptop_callout": "ONE TASK AT A TIME = 2X FASTER",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "AIRPLANE MODE & FINISH THIS ONE TASK",
            "option_b": "PEEK AT 1 TEXT & LOSE 23 MINUTES",
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Ooh, my phone lit up. Let me reply for ten seconds, then jump right back to work."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Don't touch that text! A ten-second glance is way more expensive than you think!"},
            {"beat": "explain", "speaker": "partner", "text": "Here is why. Your brain can't really multitask. Even after you put the phone down, half your mind stays stuck on that text while you try to work."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... ten seconds really costs how much of my focus time?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. Studies show it takes twenty-three full minutes to get back into deep flow after one tiny interruption."},
            {"beat": "desk", "speaker": "partner", "text": "Look at that work on your desk. Put your phone on airplane mode until this one task is finished."},
            {"beat": "agree", "speaker": "pov", "text": "Got it... airplane mode on. One task only."},
            {"beat": "ping", "speaker": "partner", "text": "Uh-oh—three loud pings just lit up your phone! Your hand is already reaching to take a peek!"},
        ]
    elif any(k in low for k in ("procrastin", "boring", "lazy", "laziness", "to-do", "to do", "starting", "start", "messy desk", "clutter")):
        props = {
            "loc_main": "YOUR DESK • 2:14 PM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "HABITSAINS POV",
            "series_title": series_title,
            "timer_label": "ACTION WINDOW",
            "phone_time": "2:14",
            "phone_norm_hdr": "WHY YOU CAN'T START",
            "phone_norm_cards": [
                ["#E11D48", "EASY ESCAPE", "Hides task stress fast"],
                ["#F59E0B", "SCROLL FEED", "Feels good, breeds guilt"],
                ["#3B82F6", "DO IT LATER", "Makes starting 2x harder"],
            ],
            "phone_cta_norm": "AVOID WORK",
            "phone_urgent_hdr": "3 ESCAPE BAITS!",
            "phone_urgent_cards": [
                ["#E11D48", "NEW VIDEO", "Instant mood relief!"],
                ["#F59E0B", "GROUP MEME", "Just laugh for 1 min"],
                ["#E11D48", "EASY SCROLL", "Put off work again"],
            ],
            "phone_cta_urgent": "ESCAPE NOW",
            "swarm_badges": ["LATER", "AVOID", "SCROLL", "STRESS", "GUILT", "TRAP"],
            "scan_title": "BRAIN ALARM SCAN",
            "scan_stat": "NOT LAZY!",
            "scan_sub": "BRAIN TREATS WORK AS STRESS",
            "scan_left_lbl": "BIG TASK",
            "scan_right_lbl": "PHONE ESCAPE",
            "scan_footer": "START TINY TO CALM YOUR BRAIN",
            "laptop_hdr": "5-MINUTE START TRICK",
            "laptop_due": "DUE TODAY",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Just do 5 ugly minutes)",
            "laptop_callout": "5 MINUTES BREAKS THE FREEZE",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "DO JUST 5 EASY MINUTES ON THE DESK NOW",
            "option_b": "SCROLL FOR RELIEF & FEEL GUILTY LATER",
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "I know I need to start this... I just don't feel motivated at all. Maybe a quick phone break first."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Drop that phone! You're not lazy—your brain is trying to escape stress!"},
            {"beat": "explain", "speaker": "partner", "text": "Here is what's happening. When a task feels big or boring, your brain's alarm button fires—and pushes you toward your phone for quick comfort."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... so putting work off isn't laziness—my brain just wants quick relief?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. Every avoidance scroll feels good for two minutes, then piles on stress and makes starting twice as hard."},
            {"beat": "desk", "speaker": "partner", "text": "Look at that laptop on your desk. Tell yourself you'll only do five tiny, ugly minutes—once you start, the freeze vanishes."},
            {"beat": "agree", "speaker": "pov", "text": "Okay... just five tiny minutes. No phone."},
            {"beat": "ping", "speaker": "partner", "text": "Three notifications just buzzed right on cue! Your brain is begging your hand to escape again!"},
        ]
    elif any(k in low for k in ("break", "fried", "tired", "burnout", "fatigue", "reset", "rest", "energy")):
        props = {
            "loc_main": "YOUR DESK • 2:14 PM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "EVERYDAY SCIENCE",
            "series_title": series_title,
            "timer_label": "ENERGY BATTERY",
            "phone_time": "2:14",
            "phone_norm_hdr": "FAKE BREAK TRAP",
            "phone_norm_cards": [
                ["#E11D48", "SCROLL BREAK", "Drains battery even more"],
                ["#F59E0B", "FAST VIDEOS", "Zero real mental rest"],
                ["#3B82F6", "MORE NOISE", "Triggers 3 PM brain fog"],
            ],
            "phone_cta_norm": "FAKE REST",
            "phone_urgent_hdr": "3 BATTERY DRAINS!",
            "phone_urgent_cards": [
                ["#E11D48", "RAPID CLIPS", "Overloads tired brain"],
                ["#F59E0B", "NEW ALERTS", "Stops your recharge"],
                ["#E11D48", "ENDLESS FEED", "Leaves you more tired"],
            ],
            "phone_cta_urgent": "DRAIN NOW",
            "swarm_badges": ["TIRED", "CRASH", "NOISE", "DRAIN", "FOG", "LOW"],
            "scan_title": "BRAIN BATTERY SCAN",
            "scan_stat": "0% RECHARGE",
            "scan_sub": "SCROLLING IS NOT REST",
            "scan_left_lbl": "PHONE BREAK",
            "scan_right_lbl": "STILL TIRED",
            "scan_footer": "REAL REST = NO SCREENS",
            "laptop_hdr": "10-MINUTE BRAIN RESET",
            "laptop_due": "SIMPLE FIX",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Step away for 10 quiet min)",
            "laptop_callout": "QUIET EYES = FAST RECHARGE",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "TAKE 10 QUIET MINUTES WITH ZERO SCREENS",
            "option_b": "SCROLL YOUR PHONE & COME BACK MORE TIRED",
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Ugh, my head feels totally fried. Let me take a quick five-minute break on my phone."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Put that phone down! Scrolling on your break actually makes your brain MORE tired!"},
            {"beat": "explain", "speaker": "partner", "text": "Think about it. Fast videos force your tired brain to process hundreds of flashing clips in minutes—so your battery never actually recharges."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... so my phone breaks aren't resting my brain at all?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. Screen breaks give you zero real recharge, which is why you come back feeling even heavier."},
            {"beat": "desk", "speaker": "partner", "text": "Look back at your desk. Walk away from every screen for ten quiet minutes, and watch your energy snap right back."},
            {"beat": "agree", "speaker": "pov", "text": "Alright... ten quiet minutes off-screen first."},
            {"beat": "ping", "speaker": "partner", "text": "Hear those three buzzes? Your tired brain is already pulling your hand right back to the phone!"},
        ]
    else:
        # Universal 100% plain-English everyday focus & phone trap (zero academic jargon!)
        stat_str = extracted_num if extracted_num else "-40% FOCUS"
        props = {
            "loc_main": "YOUR DESK • 2:14 PM",
            "loc_sub": f"{handle} • Part 1",
            "series_eyebrow": "HABITSAINS POV",
            "series_title": series_title,
            "timer_label": "FOCUS BATTERY",
            "phone_time": "2:14",
            "phone_norm_hdr": "14 FOCUS TRAPS",
            "phone_norm_cards": [
                ["#E11D48", "SHORT CLIPS", "Burns your focus fuel"],
                ["#3B82F6", "GROUP CHAT", "12 unread pings waiting"],
                ["#F59E0B", "SOCIAL FEED", "Makes real work feel dull"],
            ],
            "phone_cta_norm": "CHECK QUICKLY",
            "phone_urgent_hdr": "3 FOCUS TRAPS!",
            "phone_urgent_cards": [
                ["#E11D48", "VIRAL CLIP", "Instant fake excitement"],
                ["#F59E0B", "NEW REPLY", "Pulls you off track"],
                ["#E11D48", "TRENDING NOW", "Just 60 seconds?"],
            ],
            "phone_cta_urgent": "TAP NOW",
            "swarm_badges": ["SPIKE", "DRIFT", "PING!", "NOISE", "TRAP", "FOG"],
            "scan_title": "FOCUS BATTERY SCAN",
            "scan_stat": _clamp_prop(stat_str, 14, "-40% FOCUS"),
            "scan_sub": "EASY SCROLL -> REAL FOG",
            "scan_left_lbl": "QUICK SCROLL",
            "scan_right_lbl": "BRAIN FOG",
            "scan_footer": "FOCUS FUEL: DRAINED FAST",
            "laptop_hdr": "TODAY • BIG GOAL",
            "laptop_due": "DUE 5:00 PM",
            "laptop_title": clean_laptop_title,
            "laptop_status": "|  (Ready for clean focus)",
            "laptop_callout": "PHONE OUT OF SIGHT = EASY FOCUS",
            "end_top": "PART 1 • YOU DECIDE",
            "option_a": "PUT PHONE IN ANOTHER ROOM & LOCK IN",
            "option_b": "TAP ONE ALERT & LOSE YOUR WHOLE HOUR",
            "end_sub": end_sub_line,
        }
        dialogue = [
            {"beat": "intro", "speaker": "pov", "text": "Two fourteen already... my focus is slipping. Maybe one quick scroll will wake my brain up."},
            {"beat": "trap", "speaker": "partner", "text": "STOP! Drop that phone! That two-minute scroll is the exact reason you can't focus!"},
            {"beat": "explain", "speaker": "partner", "text": "Here is the simple truth. Your brain runs on natural focus fuel. Fast feeds burn it on fake excitement—making real work feel ten times harder."},
            {"beat": "timer_react", "speaker": "pov", "text": "Wait... one tiny check really drains my whole focus battery?!"},
            {"beat": "scan", "speaker": "partner", "text": "Look at this scan. Right after a quick scroll, your focus drops forty percent and leaves your head stuck in fog."},
            {"beat": "desk", "speaker": "partner", "text": "Look over at your desk. Put your phone in another room for thirty minutes—once it's out of sight, focus comes back fast."},
            {"beat": "agree", "speaker": "pov", "text": "Okay, phone stays out of sight. Locking in now."},
            {"beat": "ping", "speaker": "partner", "text": "Hear those three alerts hitting at once? Your hand is already reaching straight back for the phone!"},
        ]

    scene_env, action_pattern, hero_prop = _pick_3d_world_and_action(topic, low, pillar)
    props["scene_env"] = scene_env
    props["action_pattern"] = action_pattern
    props["hero_prop"] = hero_prop
    return {"props": props, "dialogue": dialogue}


def normalize_pov_3d_episode(
    raw_ep: dict[str, Any] | None,
    topic: str,
    angle: str = "",
    hook: str = "",
    scenes_meta: list[dict[str, Any]] | None = None,
    config: dict[str, Any] | None = None,
    pillar: str = "",
) -> dict[str, Any]:
    """Validate & length-clamp a Gemini or fallback pov_3d_episode so 3D props and 8 beats NEVER break."""
    base = build_topic_matched_pov_3d_episode(
        topic=topic, angle=angle, hook=hook, scenes_meta=scenes_meta, config=config, pillar=pillar
    )
    if not isinstance(raw_ep, dict):
        return base

    base_props = base["props"]
    raw_props = raw_ep.get("props") if isinstance(raw_ep.get("props"), dict) else {}
    str_limits = {
        "loc_main": 26,
        "loc_sub": 26,
        "series_eyebrow": 20,
        "series_title": 22,
        "timer_label": 18,
        "phone_time": 6,
        "phone_norm_hdr": 20,
        "phone_cta_norm": 16,
        "phone_urgent_hdr": 20,
        "phone_cta_urgent": 16,
        "scan_title": 24,
        "scan_stat": 15,
        "scan_sub": 25,
        "scan_left_lbl": 16,
        "scan_right_lbl": 16,
        "scan_footer": 26,
        "laptop_hdr": 24,
        "laptop_due": 14,
        "laptop_title": 28,
        "laptop_status": 30,
        "laptop_callout": 32,
        "end_top": 24,
        "option_a": 48,
        "option_b": 48,
        "end_sub": 48,
    }
    clean_props: dict[str, Any] = {}
    for k, lim in str_limits.items():
        clean_props[k] = _clamp_prop(raw_props.get(k), lim, str(base_props[k]))

    raw_env = str(raw_props.get("scene_env") or "").strip().lower()
    clean_props["scene_env"] = raw_env if raw_env in _VALID_SCENE_ENVS else str(base_props.get("scene_env", "sunrise_bedroom"))
    raw_act = str(raw_props.get("action_pattern") or "").strip().lower()
    clean_props["action_pattern"] = raw_act if raw_act in _VALID_ACTION_PATTERNS else str(base_props.get("action_pattern", "nightstand_to_desk"))
    raw_hp = str(raw_props.get("hero_prop") or "").strip().lower()
    clean_props["hero_prop"] = raw_hp if raw_hp in _VALID_HERO_PROPS else str(base_props.get("hero_prop", "alarm_phone"))

    # Sanitize 3-row phone notification card arrays
    for card_key in ("phone_norm_cards", "phone_urgent_cards"):
        raw_cards = raw_props.get(card_key)
        fallback_cards = base_props[card_key]
        out_cards: list[list[str]] = []
        if isinstance(raw_cards, list):
            for idx in range(3):
                item = raw_cards[idx] if idx < len(raw_cards) else fallback_cards[idx]
                fb = fallback_cards[idx]
                if isinstance(item, (list, tuple)) and len(item) >= 3:
                    col = str(item[0]).strip()
                    if not re.match(r"^#[0-9A-Fa-f]{6}$", col):
                        col = fb[0]
                    out_cards.append([col, _clamp_prop(item[1], 16, fb[1]), _clamp_prop(item[2], 26, fb[2])])
                else:
                    out_cards.append(list(fb))
        clean_props[card_key] = out_cards if len(out_cards) == 3 else [list(c) for c in fallback_cards]

    # Sanitize 6 floating 3D badge labels
    raw_badges = raw_props.get("swarm_badges")
    fb_badges = base_props["swarm_badges"]
    out_badges: list[str] = []
    if isinstance(raw_badges, list):
        for idx in range(6):
            raw_b = raw_badges[idx] if idx < len(raw_badges) else fb_badges[idx]
            if isinstance(raw_b, (list, tuple)) and len(raw_b) >= 2:
                raw_b = raw_b[1]
            out_badges.append(_clamp_prop(raw_b, 7, fb_badges[idx]).upper())
    clean_props["swarm_badges"] = out_badges if len(out_badges) == 6 else list(fb_badges)

    # Validate & align all 8 required beats in exact visual choreography order
    raw_dlg = raw_ep.get("dialogue")
    by_beat: dict[str, dict[str, str]] = {}
    if isinstance(raw_dlg, list):
        for item in raw_dlg:
            if not isinstance(item, dict):
                continue
            b = str(item.get("beat", "")).strip().lower()
            txt = " ".join(str(item.get("text", "")).split()).strip()
            if b in _BEAT_SPEAKERS and len(txt) >= 6:
                # Cap individual line length at 28 words so total runtime stays snappy (< 58s)
                words = txt.split()
                if len(words) > 28:
                    txt = " ".join(words[:28]).rstrip(" ,;:-") + "."
                by_beat[b] = {
                    "beat": b,
                    "speaker": _BEAT_SPEAKERS[b],
                    "text": txt,
                }

    base_by_beat = {d["beat"]: d for d in base["dialogue"]}
    clean_dialogue = [by_beat.get(b, base_by_beat[b]) for b in REQUIRED_POV_BEATS]

    return {"props": clean_props, "dialogue": clean_dialogue}


def _build_english_fallback(idea: TopicIdea, config: dict[str, Any]) -> dict[str, Any]:
    channel = config.get("channel", {})
    topic = idea.topic
    cta_yt = channel.get("cta_youtube", "Subscribe to HabitSains for daily Prophetic habits, Qur'an peace, and calm focus science.")
    cta_soc = channel.get("cta_social", "Save this Sunnah reminder for your week and share it with someone who needs calm today.")
    short_title = _clean_complete_title(topic, 58)
    short_sub = _clean_complete_title(topic, 48)
    dalil = getattr(idea, "dalil", None) if isinstance(getattr(idea, "dalil", None), dict) else None
    keywords = idea.keywords or ["sunnah", "quran", "prophetic habits", "mental peace", "brain science"]
    hashtags_list = [f"#{slugify(k, 22).replace('-', '')}" for k in keywords[:4] if slugify(k, 22)]
    for tag in ("#IslamicReminders", "#Sunnah", "#HabitSains"):
        if tag not in hashtags_list:
            hashtags_list.append(tag)

    if dalil:
        from src.islamic_story_acts import resolve_ab_reflection_choice, resolve_story_acts

        citation = str(dalil.get("citation") or "AUTHENTIC SUNNAH")
        translation = str(dalil.get("translation") or "")
        translit = str(dalil.get("transliteration") or "")
        pillar_lbl = getattr(idea, "pillar_label", "Prophetic Wisdom & Science")
        resolved_acts = resolve_story_acts(
            {"topic": topic, "angle": idea.angle, "pillar": getattr(idea, "pillar", ""), "dalil": dalil},
            [],
        )
        ab = resolved_acts.get("ab_choice") or resolve_ab_reflection_choice(
            {"topic": topic, "angle": idea.angle, "pillar": getattr(idea, "pillar", ""), "dalil": dalil}
        )
        ch_outline = list(getattr(idea, "chapter_outline", None) or [])
        long_scenes_fb = [
            {
                "scene_no": 1,
                "section": "THE QUIET HOOK",
                "visual_headline": short_sub,
                "bullet_points": ["A struggle almost everyone feels", "Why willpower runs dry", "What 1,400 years of wisdom sees"],
                "on_screen_callout": citation,
                "narration": f"{idea.hook} Take one slow breath right now and picture how often a normal day leaves your chest tight and your thoughts loud before evening even arrives. Most of us assume the problem is weak discipline, yet timeless Islamic wisdom points straight to a calmer design.",
                "visual_prompt": "Serene twilight sky transitioning over calm water and distant mosque silhouette, strictly NO faces, NO text",
            },
            {
                "scene_no": 2,
                "section": "THE MODERN NOISE",
                "visual_headline": "Why Modern Minds Stay Tired",
                "bullet_points": ["Nonstop alerts drain calm fuel", "Comparing highlights steals quiet joy", "Fatigue masquerades as laziness"],
                "on_screen_callout": "Tired brains chase distraction before peace",
                "narration": "Think about what your day actually feels like from morning until night. You open dozens of tiny tabs in your mind—messages, bills, unfinished goals, and endless news feeds—until even a quiet room feels noisy inside your own head. No wonder ordinary advice to just try harder runs out of steam by afternoon.",
                "visual_prompt": "Soft twilight clouds drifting above quiet ripples in calm water, strictly NO faces, NO text",
            },
            {
                "scene_no": 3,
                "section": "THE VERIFIED SOURCE",
                "visual_headline": f"Authentic Guidance: {citation}",
                "bullet_points": [citation, translit[:60], "Direct peace for a busy heart"],
                "on_screen_callout": translation[:72],
                "narration": f"Long before modern habit apps existed, {citation} left us this clear, steady anchor: {translation}. Sit with the rhythm of those words for a few seconds—there is no panic, no harsh shaming, only a gentle doorway back to balance.",
                "visual_prompt": "Antique gold geometric starlight radiating softly in obsidian night sky, strictly NO faces, NO text",
            },
            {
                "scene_no": 4,
                "section": "DEEPER NUANCE",
                "visual_headline": "Look Closer at the Promise",
                "bullet_points": ["Calmness precedes lasting strength", "Mercy trains consistency faster", "Heart intention shapes every hour"],
                "on_screen_callout": "Sunnah works with human nature, never against it",
                "narration": f"When you slow down to look closely at {citation}, something beautiful stands out. Prophetic guidance never asks you to run like a machine; it meets you right inside everyday tiredness and turns one small sincere action into real inner relief.",
                "visual_prompt": "Luminous warm lantern glow reflected cleanly in dark stone courtyard water, strictly NO faces, NO text",
            },
            {
                "scene_no": 5,
                "section": "BRAIN SCIENCE PART 1",
                "visual_headline": "How Peace Resets Your Mind",
                "bullet_points": ["Lowers racing stress alarms", "Clears fog from scattered focus", "Signals safety to the body"],
                "on_screen_callout": idea.angle[:72],
                "narration": f"Now look at what everyday brain science shows us about this exact habit. {idea.angle}. Whenever you pause, breathe steadily, and trade frantic urgency for calm intention, your body steps out of survival mode and lets clear thinking return.",
                "visual_prompt": "Luminous glowing particles forming calm balanced waves over deep indigo sky, strictly NO faces, NO text",
            },
            {
                "scene_no": 6,
                "section": "BRAIN SCIENCE PART 2",
                "visual_headline": "Why Tiny Pauses Rewire Days",
                "bullet_points": ["Small wins train steady confidence", "Lower friction beats rare intensity", "Rest restores emotional patience"],
                "on_screen_callout": "Consistency comes from calm design, not pressure",
                "narration": "Your brain learns far more from what feels easy to repeat every single day than from dramatic once-a-year promises. A calm two-minute Sunnah habit lowers internal friction so completely that your mind stops fighting you before you even begin.",
                "visual_prompt": "Glowing constellations forming an orderly balanced ring in twilight sky, strictly NO faces, NO text",
            },
            {
                "scene_no": 7,
                "section": "COMMON MISTAKE #1",
                "visual_headline": "The All-or-Nothing Trap",
                "bullet_points": ["Waiting for huge free hours", "Quitting after one imperfect day", "Mistaking intensity for sincerity"],
                "on_screen_callout": "Perfectionism quietly kills gentle consistency",
                "narration": "One huge mistake holds good people back: believing a spiritual or mental habit only counts if it looks massive. That all-or-nothing mindset makes you skip small sincere moments on busy days, leaving guilt where calm progress should have grown.",
                "visual_prompt": "Dark storm clouds gently parting to reveal warm morning light, strictly NO faces, NO text",
            },
            {
                "scene_no": 8,
                "section": "COMMON MISTAKE #2",
                "visual_headline": "Screens Disguised as Rest",
                "bullet_points": ["Fast clips leave eyes restless", "Late scrolling steals tomorrow's calm", "True recovery needs quiet space"],
                "on_screen_callout": "Quiet minutes heal faster than endless scrolling",
                "narration": "Another quiet trap is trying to heal a tired mind with thirty minutes of fast short clips. Instead of giving your brain real rest, rapid feeds keep your stress signals buzzing late into the night—stealing peace before the next day even begins.",
                "visual_prompt": "Gentle rain falling onto dark earth turning into peaceful rippling water, strictly NO faces, NO text",
            },
            {
                "scene_no": 9,
                "section": "STEP 1 • TODAY",
                "visual_headline": "Anchor One Quiet Minute First",
                "bullet_points": ["Pick one fixed daily trigger", "Phone out of reach first", "Renew Niyyah gently in silence"],
                "on_screen_callout": "Connect the habit to prayer or water",
                "narration": "Let us make this effortless to start today. Choose one quiet moment linked to something you already do—right after prayer, before a glass of water, or at dusk—and keep your phone out of reach for sixty calm seconds.",
                "visual_prompt": "Minimalist sunlit Andalusian courtyard archway with calm shade, strictly NO faces, NO text",
            },
            {
                "scene_no": 10,
                "section": "STEP 2 • THIS WEEK",
                "visual_headline": "Shrink the Bar Until It Feels Light",
                "bullet_points": ["Two peaceful minutes beat zero", "Gentle focus restores self-trust", "Consistency invites genuine Barakah"],
                "on_screen_callout": "Keep the step small enough for tired days",
                "narration": "Second, shrink the practice on heavy days until it feels lighter than resistance. Even one sincere verse reflected on slowly or one short calm pause trains your mind to stay steady when the week turns noisy.",
                "visual_prompt": "Soft golden dawn sunrise rising over lush peaceful meadow, strictly NO faces, NO text",
            },
            {
                "scene_no": 11,
                "section": "GUIDED 60S RESET",
                "visual_headline": "Pause Together Right Now",
                "bullet_points": ["Drop tense shoulders gently", "Exhale slower than you inhale", "Let today's worry soften"],
                "on_screen_callout": "Sixty calm seconds resets racing thoughts",
                "narration": "Before finishing this episode, let us practice for ten quiet seconds right here together. Unclench your jaw, drop your shoulders down from your ears, take one slow breath in, and let a long calm exhale carry today's rush away.",
                "visual_prompt": "Mirror-still lake at golden hour reflecting crescent sky, strictly NO faces, NO text",
            },
            {
                "scene_no": 12,
                "section": "CLOSING",
                "visual_headline": "Carry This Peace Forward",
                "bullet_points": ["Try it for 7 quiet days", "Comment your reflection below", "Share with someone who needs calm"],
                "on_screen_callout": cta_soc[:72],
                "narration": f"Try this gentle Sunnah shift for the next seven days and notice how much lighter your afternoons feel. Let me know in the comments which habit resonated most with you today, and {cta_yt}",
                "visual_prompt": "Tranquil starry crescent moon glowing gently over calm reflective horizon, strictly NO faces, NO text",
            },
        ]
        for idx_ch, sc_l in enumerate(long_scenes_fb):
            if idx_ch < len(ch_outline):
                raw_ch = str(ch_outline[idx_ch]).strip()
                clean_ch = re.sub(r"^\d{1,2}:\d{2}\s+", "", raw_ch).strip()
                if clean_ch:
                    sc_l["section"] = clean_ch[:42].upper()
                    if idx_ch >= 1:
                        sc_l["visual_headline"] = _clean_complete_title(clean_ch, 54)
        chapters_desc = ("Chapters:\n" + "\n".join(ch_outline[:12]) + "\n\n") if ch_outline else ""
        return {
            "youtube_long": {
                "title": _clean_complete_title(topic, 78),
                "alt_titles": [
                    _clean_complete_title(f"{short_title} ({citation})", 78),
                    _clean_complete_title(f"How Sunnah Calms Your Mind: {short_sub}", 78),
                    _clean_complete_title(f"{short_title} — Prophetic Brain Science", 78),
                ],
                "description": (
                    f"{idea.hook}\n\n"
                    f"Authentic Reference ({citation}):\n"
                    f"\"{translation}\"\n"
                    f"({translit})\n\n"
                    f"In this 9-minute deep dive on {channel.get('name', 'HabitSains')}, we explore {topic}—connecting timeless Islamic wisdom with simple everyday brain and habit science.\n\n"
                    f"{chapters_desc}"
                    f"{cta_yt}\n\n"
                    + " ".join(hashtags_list)
                ),
                "tags": list(dict.fromkeys(keywords + ["islamic habits", "sunnah", "quran wisdom", "mental peace", "habit science"])),
                "thumbnail": {
                    "badge": _truncate_words(pillar_lbl, 20).upper(),
                    "headline": _truncate_words(topic, 26).upper(),
                    "subheadline": citation,
                    "visual_prompt": f"Luminous serene Islamic twilight mosque dome reflected in calm water with soft antique gold glow, representing {topic}, strictly NO prophets, NO faces, NO text",
                },
                "scenes": long_scenes_fb,
            },
            "shorts_reels_tiktok": {
                "title": _build_viral_sniper_short_title(topic, dalil=dalil, story_acts=resolved_acts),
                "hook_text": _clean_complete_title(topic, 38).upper(),
                "caption_yt_shorts": f"{idea.hook}\nFull Arabic + meaning pinned in the first comment ({citation}). {' '.join(hashtags_list[:4])} #Shorts",
                "caption_tiktok": f"{idea.hook}\nFull Dua in first comment ({citation}). {' '.join(hashtags_list[:5])}",
                "caption_ig_reels": f"{idea.hook}\n\n\"{translation}\"\n— {citation}\n\nFull text pinned in comments.\n\n{' '.join(hashtags_list[:5])}",
                "hashtags": hashtags_list,
                "scenes": _tighten_shorts_narration(
                    [
                        {
                            "scene_no": 1,
                            "badge": "01 • HOOK",
                            "visual_headline": resolved_acts["frame0_headline"],
                            "narration": _build_sniper_s1_hook(idea.hook, story_acts=resolved_acts, dalil=dalil),
                            "visual_prompt": "Vertical serene twilight sky and crescent over calm water, strictly NO faces, NO text",
                        },
                        {
                            "scene_no": 2,
                            "badge": "02 • WISDOM",
                            "visual_headline": citation,
                            "narration": _build_sniper_s2_shift(
                                str(resolved_acts.get("scene2_story") or _clean_dalil_scene2_text(translation)),
                                default_s2=str(resolved_acts.get("scene2_story") or _clean_dalil_scene2_text(translation)),
                            ),
                            "visual_prompt": "Vertical luminous antique gold starlight on dark obsidian backdrop, strictly NO faces, NO text",
                        },
                        {
                            "scene_no": 3,
                            "badge": "03 • PRACTICE",
                            "visual_headline": "Why Your Mind Calms Fast",
                            "narration": _build_sniper_s3_comment_cta(
                                str(resolved_acts.get("scene3_action") or _clean_angle_scene3_text(idea.angle)),
                                story_acts=resolved_acts,
                            ),
                            "visual_prompt": "Vertical golden particles flowing into peaceful concentric ripples, strictly NO faces, NO text",
                        },
                        {
                            "scene_no": 4,
                            "badge": "04 • LOOP",
                            "visual_headline": "FULL TEXT IN COMMENT",
                            "narration": _build_sniper_s4_loop_bridge("", story_acts=resolved_acts, dalil=dalil),
                            "visual_prompt": "Vertical serene twilight crescent over calm reflective water matching opening shot, strictly NO faces, NO text",
                        },
                    ],
                    ab,
                    dalil=dalil,
                    pillar_id=getattr(idea, "pillar", ""),
                    story_acts=resolved_acts,
                ),
                "pov_3d_episode": build_topic_matched_pov_3d_episode(
                    topic=topic,
                    angle=idea.angle,
                    hook=idea.hook,
                    scenes_meta=None,
                    config=config,
                    pillar=getattr(idea, "pillar", ""),
                ),
            },
            "carousel_social": {
                "title": short_title,
                "slides": [
                    {
                        "slide_no": 1,
                        "badge": "SLIDE 1/5 • COVER",
                        "headline": short_title,
                        "body": idea.hook,
                        "highlight": f"Verified Source: {citation} ->",
                        "visual_prompt": "Luminous midnight and antique gold Islamic architectural cover, strictly NO faces, NO text",
                    },
                    {
                        "slide_no": 2,
                        "badge": "SLIDE 2/5 • VERIFIED SOURCE",
                        "headline": citation,
                        "body": f"\"{translation}\"",
                        "highlight": translit[:72],
                        "visual_prompt": "Minimalist antique gold Islamic geometry on deep indigo, strictly NO faces, NO text",
                    },
                    {
                        "slide_no": 3,
                        "badge": "SLIDE 3/5 • MIND SCIENCE",
                        "headline": "Why Everyday Science Agrees",
                        "body": f"{idea.angle}. Quiet, steady habits protect your mental battery far better than nonstop rushing.",
                        "highlight": "Inner calm unlocks sharper daily clarity",
                        "visual_prompt": "Glowing peaceful waves and starlight on deep night sky, strictly NO faces, NO text",
                    },
                    {
                        "slide_no": 4,
                        "badge": "SLIDE 4/5 • DAILY STEP",
                        "headline": "How to Practice Gently Today",
                        "body": "Pause for one calm minute, renew your intention sincerely, and keep the habit small enough to repeat every day.",
                        "highlight": "Small consistent steps change everything",
                        "visual_prompt": "Soft golden dawn horizon over calm water, strictly NO faces, NO text",
                    },
                    {
                        "slide_no": 5,
                        "badge": "SLIDE 5/5 • REMINDER",
                        "headline": "Save & Share the Peace",
                        "body": "Keep this reminder close on heavy days and share it with a friend who needs a moment of calm.",
                        "highlight": cta_soc,
                        "visual_prompt": "Serene crescent moon above tranquil meadow, strictly NO faces, NO text",
                    },
                ],
                "caption_instagram": f"{idea.hook}\n\n\"{translation}\"\n— {citation}\n\nSwipe through to see how this timeless Islamic guidance aligns with everyday mind & habit science.\n\n{cta_soc}\n\n{' '.join(hashtags_list)}",
                "caption_linkedin": f"{idea.hook}\n\nTimeless reminder ({citation}): \"{translation}\"\n\nWhy this matters for daily clarity: {idea.angle}.\n\nWhich small calm habit anchors your workday the most?\n\n{' '.join(hashtags_list)}",
                "thread_x": [
                    f"1/5 {idea.hook} 🧵",
                    f"2/5 Verified reminder ({citation}): \"{translation}\"",
                    f"3/5 Why your mind responds so deeply: {idea.angle}.",
                    "4/5 Start small today: one quiet minute, sincere intention, gentle daily consistency.",
                    f"5/5 {cta_soc}",
                ],
                "post_threads": (
                    f"{idea.hook}\n\n\"{translation[:220]}\" ({citation})\n\n"
                    f"Which feels closer to your week: {ab['option_a']} or {ab['option_b']}? Let's talk below."
                )[:480].strip(),
                "post_facebook": f"{idea.hook}\n\n\"{translation}\"\n— {citation}\n\n{idea.angle}.\n\n{cta_soc}\n{' '.join(hashtags_list)}",
                "hashtags": hashtags_list,
            },
            "story_acts": {
                "hook_kicker": resolved_acts["hook_kicker"],
                "frame0_headline": resolved_acts["frame0_headline"],
                "before_label": resolved_acts["before_label"],
                "after_label": resolved_acts["after_label"],
                "stat_badge": resolved_acts["stat_badge"],
                "core_lesson": resolved_acts["core_lesson"],
                "scene2_story": resolved_acts["scene2_story"],
                "scene3_action": resolved_acts["scene3_action"],
                "ab_choice": ab,
            },
        }

    return {
        "youtube_long": {
            "title": f"{short_title} (Science Explained)",
            "alt_titles": [
                f"The Neuroscience Behind {short_sub}",
                f"{short_title} — The 3-Step Protocol",
                f"Why Most People Miss This: {short_sub}",
            ],
            "description": (
                f"{idea.hook}\n\n"
                f"In this episode of {channel.get('name', 'HabitScience Lab')}, we break down {topic} through a practical, science-backed lens for {channel.get('target_audience', 'ambitious learners')}.\n\n"
                "Chapters:\n"
                "00:00 The Core Problem\n"
                "00:18 Part 1: The Brain Mechanism\n"
                "00:38 Part 2: The Hidden Trap\n"
                "00:58 Part 3: The 3-Step Lab Protocol\n"
                "01:18 Your 7-Day Experiment\n\n"
                f"{cta_yt}\n\n"
                + " ".join(hashtags_list)
            ),
            "tags": list(dict.fromkeys(keywords + ["neuroscience of focus", "habit science", "deep work", "brain performance"])),
            "thumbnail": {
                "badge": "NEUROSCIENCE LAB",
                "headline": _truncate_words(topic, 26).upper(),
                "subheadline": short_sub,
                "visual_prompt": f"Dark editorial neuroscience illustration about {topic}, glowing teal neural geometry, amber highlight",
            },
            "scenes": [
                {
                    "scene_no": 1,
                    "section": "HOOK",
                    "visual_headline": short_sub,
                    "bullet_points": [
                        "Why forcing yourself keeps failing",
                        "The simple reason your brain does this",
                        "3 easy habits you can try today",
                    ],
                    "on_screen_callout": "Work with your brain instead of fighting it",
                    "narration": f"{idea.hook} In the next two minutes, let's break down what is actually going on inside your head—and three dead-simple habits that fix it fast.",
                    "visual_prompt": f"Warm cozy editorial illustration about {topic}",
                },
                {
                    "scene_no": 2,
                    "section": "PART 1 • WHY IT HAPPENS",
                    "visual_headline": "What Actually Happens in Your Head",
                    "bullet_points": [
                        "Your focus battery runs out faster than you think",
                        "Quick phone hits burn your best energy early",
                        "Quiet breaks recharge your mind way faster",
                    ],
                    "on_screen_callout": "Your brain runs like a battery, not a nonstop machine",
                    "narration": f"Here is the simple truth behind {topic}. Your brain wakes up with a fresh focus battery every day—and tiny hidden habits quietly drain it before you even start your real work.",
                    "visual_prompt": "Glowing teal brain battery meter draining under phone alerts",
                },
                {
                    "scene_no": 3,
                    "section": "PART 2 • THE HIDDEN TRAP",
                    "visual_headline": "Why Common Advice Backfires",
                    "bullet_points": [
                        "Working longer hours creates heavier brain fog",
                        "Scrolling on breaks doesn't actually rest your mind",
                        "Keeping your phone nearby steals focus on autopilot",
                    ],
                    "on_screen_callout": "Pushing harder with an empty battery only makes you slower",
                    "narration": "Most advice just tells you to try harder and force more discipline. But when you take fake breaks on your phone and keep switching tabs, longer hours just leave you more exhausted.",
                    "visual_prompt": "Contrast graphic showing messy tangled focus vs calm steady clarity",
                },
                {
                    "scene_no": 4,
                    "section": "PART 3 • 3 SIMPLE FIXES",
                    "visual_headline": "3 Easy Shifts to Try Today",
                    "bullet_points": [
                        "Keep your phone in another room for 30 minutes",
                        "Take 10-minute breaks with zero screens",
                        "Start any scary task with just 5 ugly minutes",
                    ],
                    "on_screen_callout": "Make the right habit easier than the distraction",
                    "narration": "Try three tiny changes starting today. Put your phone in another room while you work, take real screen-free breaks, and shrink any hard task down to five easy minutes.",
                    "visual_prompt": "Three clean glowing steps leading from phone clutter to calm workspace",
                },
                {
                    "scene_no": 5,
                    "section": "7-DAY CHALLENGE",
                    "visual_headline": "Try the 7-Day Reset",
                    "bullet_points": [
                        "Test just one clean focus block each day",
                        "Notice how much lighter afternoons feel by Day 4",
                        "Keep the simple routine that works best for you",
                    ],
                    "on_screen_callout": "Tiny daily tweaks beat willpower every single time",
                    "narration": f"Test this for just seven days and notice how much clearer your head feels by day four. {cta_yt}",
                    "visual_prompt": "Calm 7-day progress trail glowing in warm amber and teal",
                },
            ],
        },
        "shorts_reels_tiktok": {
            "title": _truncate_words(topic, 56),
            "hook_text": "YOUR BRAIN ISN'T LAZY—HERE'S WHY",
            "caption_yt_shorts": f"{idea.hook} Watch the full breakdown on {channel.get('name', 'HabitSains')}! {' '.join(hashtags_list[:4])} #Shorts",
            "caption_tiktok": f"{idea.hook} Comment A or B below! {cta_soc} {' '.join(hashtags_list[:5])}",
            "caption_ig_reels": f"Save this for when you can't focus! {idea.hook} {cta_soc} {' '.join(hashtags_list[:5])}",
            "hashtags": hashtags_list,
            "scenes": [
                {
                    "scene_no": 1,
                    "badge": "01 • HOOK",
                    "visual_headline": _truncate_words(topic, 34),
                    "narration": f"{idea.hook}",
                    "visual_prompt": "Vertical bold everyday brain habit hook visual",
                },
                {
                    "scene_no": 2,
                    "badge": "02 • WHY",
                    "visual_headline": "Your Focus Runs Like a Battery",
                    "narration": "Quick phone checks and fake breaks drain your focus fuel early—making normal work feel way harder than it should.",
                    "visual_prompt": "Vertical glowing brain battery meter graphic",
                },
                {
                    "scene_no": 3,
                    "badge": "03 • THE FIX",
                    "visual_headline": "Phone Away. 5 Min Start.",
                    "narration": "Put your phone in another room, take real screen-free breaks, and start with just five tiny minutes.",
                    "visual_prompt": "Vertical clean 3-step habit graphic",
                },
                {
                    "scene_no": 4,
                    "badge": "04 • TRY IT",
                    "visual_headline": "Test This Today",
                    "narration": f"Try this one tiny shift today and feel the difference right away. {cta_soc}",
                    "visual_prompt": "Vertical calm summary CTA graphic",
                },
            ],
            "pov_3d_episode": build_topic_matched_pov_3d_episode(
                topic=topic,
                angle=idea.angle,
                hook=idea.hook,
                scenes_meta=None,
                config=config,
                pillar=getattr(idea, "pillar", ""),
            ),
        },
        "carousel_social": {
            "title": short_title,
            "slides": [
                {
                    "slide_no": 1,
                    "badge": "SLIDE 1/5 • COVER",
                    "headline": short_title,
                    "body": "Stop fighting your brain with brute willpower. Use science-backed rhythms to unlock deeper clarity.",
                    "highlight": "Swipe for the 3-step neuroscience protocol ->",
                    "visual_prompt": "Editorial dark teal neuroscience cover",
                },
                {
                    "slide_no": 2,
                    "badge": "SLIDE 2/5 • MECHANISM",
                    "headline": "Your Brain Runs in Cycles",
                    "body": "Peak cognitive performance rises and dips in measurable biological waves rather than flat linear hours.",
                    "highlight": "Aligning with biology beats forcing longer hours",
                    "visual_prompt": "Minimalist neural cycle card",
                },
                {
                    "slide_no": 3,
                    "badge": "SLIDE 3/5 • THE TRAP",
                    "headline": "Fake Breaks Drain Recovery",
                    "body": "Switching from work straight to rapid feeds keeps working memory overloaded instead of restoring attention.",
                    "highlight": "Low-stimulation pauses actually reset focus",
                    "visual_prompt": "Contrast recovery infographic card",
                },
                {
                    "slide_no": 4,
                    "badge": "SLIDE 4/5 • PROTOCOL",
                    "headline": "The 3-Step Focus Reset",
                    "body": "1) Guard one morning deep block. 2) Take 10-15 min screen-free recovery. 3) Keep your phone out of sight.",
                    "highlight": "Environment beats willpower every time",
                    "visual_prompt": "Clean 3-step teal protocol visual",
                },
                {
                    "slide_no": 5,
                    "badge": "SLIDE 5/5 • ACTION",
                    "headline": "Run the 7-Day Lab Test",
                    "body": "Track one protected deep-work session each morning for seven days and measure how fast mental friction fades.",
                    "highlight": cta_soc,
                    "visual_prompt": "Calm 7-day CTA summary slide",
                },
            ],
            "caption_instagram": f"Working longer hours rarely produces better thinking.\n\nSwipe through this 5-slide neuroscience breakdown of {topic} and the 3-step protocol you can test this week.\n\n{cta_soc}\n\n{' '.join(hashtags_list)}",
            "caption_linkedin": f"Most high performers don't need more hours—they need better biological alignment.\n\nHere is a 3-step framework from {topic}:\n• Protect one uninterrupted morning deep-work block\n• Replace scroll breaks with genuine low-stimulation recovery\n• Remove phone friction triggers before starting complex work\n\nWhich shift makes the biggest difference in your workday?\n\n{' '.join(hashtags_list)}",
            "thread_x": [
                f"1/5 Most people approach {topic} backward—and burn out before noon.\n\nHere is the neuroscience breakdown + 3-step protocol 🧵",
                "2/5 Your prefrontal cortex operates in measurable biological cycles, not flat 8-hour blocks.",
                "3/5 Scrolling during breaks feels relaxing, yet floods working memory with attention residue instead of letting focus recover.",
                "4/5 The 3-Step Reset:\n• One protected morning deep block\n• Screen-free recovery intervals\n• Phone in another room",
                f"5/5 Test this for 7 days and track your clarity by Day 4. Follow {channel.get('handle', '@habitsciencelab')} for weekly science-backed protocols.",
            ],
            "post_threads": f"Science-backed reminder on {topic}: you don't need harsher discipline—you need protected deep blocks paired with genuine screen-free recovery.",
            "post_facebook": f"Ever feel exhausted after working all day yet struggle to finish your most important task?\n\nExplore our science-backed breakdown of {topic} and test the 3-step HabitScience protocol over the next 7 days.\n\n{cta_soc}\n{' '.join(hashtags_list)}",
            "hashtags": hashtags_list,
        },
    }


def _build_structured_fallback(idea: TopicIdea, config: dict[str, Any]) -> dict[str, Any]:
    if config.get("channel", {}).get("language", "en") == "en":
        return _build_english_fallback(idea, config)
    channel = config.get("channel", {})
    topic = idea.topic
    cta_yt = channel.get("cta_youtube", "Subscribe untuk strategi automasi konten lainnya!")
    cta_soc = channel.get("cta_social", "Simpan postingan ini dan bagikan ke tim kreator kamu.")
    niche = channel.get("niche", "AI & Produktivitas")
    short_title = _clean_complete_title(topic, 58)
    short_sub = _clean_complete_title(topic, 48)
    keywords = idea.keywords or ["automasi", "ai", "konten", "youtube", "sosmed"]
    hashtags_list = [f"#{slugify(k, 22).replace('-', '')}" for k in keywords[:5] if slugify(k, 22)]
    if "#YouTube" not in hashtags_list:
        hashtags_list.append("#YouTube")
    if "#ContentAutomation" not in hashtags_list:
        hashtags_list.append("#ContentAutomation")

    return {
        "youtube_long": {
            "title": f"{short_title} (Panduan Lengkap)",
            "alt_titles": [
                f"Blueprint Lengkap: {short_title}",
                f"{short_title} — 1 Ide Jadi Semua Format Konten!",
                f"Workflow {short_sub} yang Hemat 10 Jam/Minggu",
            ],
            "description": (
                f"{idea.hook}\n\n"
                f"Di video ini kita membedah tuntas tentang {topic} dengan pendekatan {idea.angle}. "
                f"Cocok untuk {channel.get('target_audience', 'kreator konten')}.\n\n"
                "Yang akan kamu pelajari:\n"
                "00:00 Hook & Kenapa Ini Penting Sekarang\n"
                "00:12 Masalah Utama Produksi Konten Manual\n"
                "00:25 Sistem 4 Tahap Dari Ide Sampai Publish\n"
                "00:40 Cara Repurpose 1 Ide ke YouTube, Shorts, Reels & Carousel\n"
                "00:55 Checklist Eksekusi & Langkah Berikutnya\n\n"
                f"{cta_yt}\n\n"
                + " ".join(hashtags_list)
            ),
            "tags": list(dict.fromkeys(keywords + ["automasi konten", "youtube automation", "repurpose konten", "ai kreator"])),
            "thumbnail": {
                "badge": "BLUEPRINT 2026",
                "headline": "1 IDE JADI SEMUA KONTEN",
                "subheadline": short_sub,
                "visual_prompt": f"High-contrast YouTube studio thumbnail about {topic}, glowing workflow nodes, bold futuristic typography, dark navy and indigo palette with amber accent",
            },
            "scenes": [
                {
                    "scene_no": 1,
                    "section": "HOOK",
                    "visual_headline": "1 Ide -> Semua Platform Otomatis",
                    "bullet_points": [
                        "Riset tren harian otomatis",
                        "Video panjang + Shorts + Carousel",
                        "Auto-draft lengkap dengan laporan",
                    ],
                    "on_screen_callout": "Hemat 80% waktu produksi konten mingguan",
                    "narration": (
                        f"{idea.hook} Bayangkan cukup memasukkan satu topik tentang {topic}, "
                        "lalu sistem langsung menyiapkan naskah, voiceover, video panjang, video pendek, dan carousel siap publish."
                    ),
                    "visual_prompt": f"Dynamic studio intro graphic highlighting {topic}",
                },
                {
                    "scene_no": 2,
                    "section": "MASALAH UTAMA",
                    "visual_headline": "Kenapa Kreator Cepat Burnout?",
                    "bullet_points": [
                        "Riset ide memakan waktu berjam-jam",
                        "Nulis ulang caption untuk tiap platform",
                        "Editing berulang tanpa standar template",
                    ],
                    "on_screen_callout": "Fokus strategi, biarkan sistem mengerjakan repetisi",
                    "narration": (
                        "Tantangan terbesar kreator saat ini bukan kekurangan ide, melainkan proses eksekusi yang berulang. "
                        "Mulai dari riset tren, menulis script, mengisi suara, sampai menyesuaikan ukuran video untuk YouTube, TikTok, dan Instagram."
                    ),
                    "visual_prompt": "Clean dark infographic comparing manual workflow vs automated content studio",
                },
                {
                    "scene_no": 3,
                    "section": "ARSITEKTUR PIPELINE",
                    "visual_headline": "4 Tahap Sistem Otomasi Konten",
                    "bullet_points": [
                        "1. Riset Tren & Anti-Duplikat Topik",
                        "2. Master Script + Repurpose Multi-Format",
                        "3. Render Visual, Voiceover & Subtitle",
                        "4. Auto-Draft & Laporan Publikasi",
                    ],
                    "on_screen_callout": "Modular, konsisten, dan bisa jalan terjadwal",
                    "narration": (
                        f"Dengan sistem modular untuk niche {niche}, setiap produksi dimulai dari riset tren otomatis. "
                        "Setelah itu AI merangkai master script, mengubahnya menjadi format vertikal dan carousel, lalu merender audio dan video secara otomatis."
                    ),
                    "visual_prompt": "4-step glowing pipeline architecture diagram in indigo and cyan",
                },
                {
                    "scene_no": 4,
                    "section": "REPURPOSE CERDAS",
                    "visual_headline": "Satu Riset, Enam Kanal Aktif",
                    "bullet_points": [
                        "YouTube 16:9 + Thumbnail CTR tinggi",
                        "Shorts, Reels, TikTok 9:16 + Subtitle",
                        "Carousel IG, LinkedIn & Thread X",
                    ],
                    "on_screen_callout": "Distribusi maksimal tanpa kerja dua kali",
                    "narration": (
                        "Kunci pertumbuhan channel modern adalah distribusi konsisten. "
                        "Satu riset mendalam langsung dipecah menjadi video YouTube 16 banding 9, klip vertikal 9 banding 16 dengan subtitle sinkron, serta carousel 5 slide beserta caption khusus tiap platform."
                    ),
                    "visual_prompt": "Multi-platform distribution hub graphic showing YouTube, Shorts, Reels, TikTok, Instagram, LinkedIn",
                },
                {
                    "scene_no": 5,
                    "section": "AUTO-DRAFT & CTA",
                    "visual_headline": "Aman dengan Auto-Draft & Laporan",
                    "bullet_points": [
                        "Upload otomatis sebagai Draft / Private",
                        "Review cepat lewat laporan detail",
                        "Publish 1 klik atau jadwalkan otomatis",
                    ],
                    "on_screen_callout": "Kontrol penuh kualitas tetap di tangan kamu",
                    "narration": (
                        "Supaya tetap aman dan berkualitas tinggi, pipeline mengirim konten sebagai auto-draft lengkap dengan laporan detail file, durasi, dan status tiap platform. "
                        f"{cta_yt}"
                    ),
                    "visual_prompt": "Clean dashboard summary screen with green verification badges and publish CTA",
                },
            ],
        },
        "shorts_reels_tiktok": {
            "title": _truncate_words(f"Blueprint: {topic}", 54),
            "hook_text": "1 IDE = 6 KONTEN OTOMATIS!",
            "caption_yt_shorts": f"{idea.hook}\nTonton video lengkapnya di channel kami! {' '.join(hashtags_list[:4])} #Shorts",
            "caption_tiktok": f"Masih bikin konten satu per satu? Coba sistem {topic} ini! Tulis 'AUTOMASI' di komentar kalau mau workflow-nya. {' '.join(hashtags_list[:5])} #TikTokEdukasi",
            "caption_ig_reels": f"Save Reels ini dulu! Begini cara ubah 1 ide soal {topic} jadi video panjang, Reels, dan Carousel sekaligus. {cta_soc} {' '.join(hashtags_list[:5])}",
            "hashtags": hashtags_list,
            "scenes": [
                {
                    "scene_no": 1,
                    "badge": "01 • HOOK",
                    "visual_headline": "1 Ide Jadi 6 Konten Otomatis!",
                    "narration": f"Stop bikin konten sosmed satu per satu! Begini cara kerja sistem {topic} dari ide sampai siap publish.",
                    "visual_prompt": "Bold vertical 9:16 hook card with electric indigo glow",
                },
                {
                    "scene_no": 2,
                    "badge": "02 • RISET & SCRIPT",
                    "visual_headline": "AI Riset Tren & Tulis Script",
                    "narration": "Pertama, sistem mencari tren terbaru, membuat naskah video panjang, lalu otomatis memecahnya jadi script Shorts, Reels, TikTok, dan Carousel.",
                    "visual_prompt": "Vertical dark graphic showing AI script and repurpose engine",
                },
                {
                    "scene_no": 3,
                    "badge": "03 • RENDER OTOMATIS",
                    "visual_headline": "Voiceover, Subtitle & Video Jadi",
                    "narration": "Kedua, voiceover natural, subtitle sinkron, thumbnail, dan video vertikal langsung dirender rapi tanpa edit manual dari nol.",
                    "visual_prompt": "Vertical video rendering progress visual with waveform and captions",
                },
                {
                    "scene_no": 4,
                    "badge": "04 • AUTO-DRAFT",
                    "visual_headline": "Masuk Draft + Laporan Lengkap",
                    "narration": f"Terakhir, semua aset masuk auto-draft lengkap dengan laporan status tiap platform. {cta_soc}",
                    "visual_prompt": "Vertical summary screen with publish checkmarks and CTA",
                },
            ],
        },
        "carousel_social": {
            "title": f"Blueprint: {short_title}",
            "slides": [
                {
                    "slide_no": 1,
                    "badge": "SLIDE 1/5 • COVER",
                    "headline": short_title,
                    "body": "Ubah 1 ide menjadi YouTube Long, Shorts, Reels, TikTok, dan Carousel secara otomatis.",
                    "highlight": "Geser untuk lihat alur lengkapnya ->",
                    "visual_prompt": "Modern bold editorial cover slide dark theme",
                },
                {
                    "slide_no": 2,
                    "badge": "SLIDE 2/5 • RISET IDE",
                    "headline": "Mulai dari Tren yang Tervalidasi",
                    "body": "Ambil topik harian dari RSS & tren niche, lalu saring otomatis memakai riwayat konten agar tidak pernah mengulang topik.",
                    "highlight": "Zero blank-page syndrome setiap minggu",
                    "visual_prompt": "Minimalist card showing trend radar and topic filter",
                },
                {
                    "slide_no": 3,
                    "badge": "SLIDE 3/5 • REPURPOSE",
                    "headline": "1 Master Blueprint, Multi-Platform",
                    "body": "Dari satu naskah utama, pecah otomatis jadi struktur YouTube 16:9, klip vertikal 9:16, 5 slide carousel, thread X, dan post LinkedIn.",
                    "highlight": "Konsisten di semua kanal tanpa burnout",
                    "visual_prompt": "Content repurpose matrix graphic",
                },
                {
                    "slide_no": 4,
                    "badge": "SLIDE 4/5 • PRODUKSI",
                    "headline": "Render Media Lokal & Hemat Biaya",
                    "body": "Gabungkan neural TTS, subtitle sinkron otomatis, template visual brand, dan FFmpeg untuk hasil video tajam siap upload.",
                    "highlight": "Cepat, terukur, dan mudah dikustomisasi",
                    "visual_prompt": "Media production stack diagram",
                },
                {
                    "slide_no": 5,
                    "badge": "SLIDE 5/5 • PUBLISH",
                    "headline": "Auto-Draft + Laporan Detail",
                    "body": "Kirim otomatis sebagai draft ke YouTube & sosmed, lalu terima laporan lengkap berisi checklist QA, link draft, dan ringkasan aset.",
                    "highlight": cta_soc,
                    "visual_prompt": "Clean summary checklist CTA slide",
                },
            ],
            "caption_instagram": (
                f"Capek produksi konten berulang untuk tiap platform? 🚀\n\n"
                f"Geser carousel ini untuk melihat sistem lengkap {topic} — mulai dari riset ide, penulisan script, render video 16:9 & 9:16, sampai auto-draft dengan laporan detail.\n\n"
                f"💡 Poin kunci:\n"
                f"1. Riset tren otomatis & anti-duplikat\n"
                f"2. 1 topik direpurpose ke 6+ format\n"
                f"3. Auto-draft dulu supaya kualitas tetap terjaga\n\n"
                f"{cta_soc}\n\n"
                + " ".join(hashtags_list)
            ),
            "caption_linkedin": (
                f"Banyak tim konten gagal konsisten bukan karena kurang ide, tapi karena bottleneck di proses produksi & distribusi.\n\n"
                f"Hari ini saya merangkum arsitektur untuk {topic}:\n"
                f"• Stage 1: Trend discovery berbasis niche & history deduplication\n"
                f"• Stage 2: Master scriptwriting + automatic multi-format repurposing\n"
                f"• Stage 3: Automated voiceover, synced subtitles, thumbnail, carousel, dan render 16:9 + 9:16\n"
                f"• Stage 4: Safe auto-draft publishing + executive publish report\n\n"
                f"Hasilnya: 1 ide tervalidasi langsung menjadi aset siap tayang di YouTube, Shorts, Reels, TikTok, Instagram, LinkedIn, dan X.\n\n"
                f"Bagian mana dari workflow konten Anda yang saat ini paling menyita waktu? Diskusi di komentar 👇\n\n"
                + " ".join(hashtags_list)
            ),
            "thread_x": [
                f"1/5 Masih bikin konten YouTube, TikTok, Reels & IG secara terpisah? Ini blueprint {topic} yang mengubah 1 ide jadi semua format otomatis 🧵👇",
                "2/5 Mulai dari riset tren otomatis sesuai niche + cek history.json supaya topik selalu segar dan tidak pernah dobel.",
                "3/5 Buat 1 Master Blueprint JSON: langsung menghasilkan script YouTube 16:9, klip pendek 9:16, 5 slide carousel, plus caption beda-beda tiap platform.",
                "4/5 Produksi aset otomatis: neural voiceover + subtitle .SRT sinkron + thumbnail & carousel branded + render FFmpeg 16:9 & 9:16.",
                f"5/5 Terakhir, upload otomatis ke mode Draft (YouTube Private + Social Webhook) dan terima PUBLISH_REPORT.md lengkap. {cta_soc}",
            ],
            "post_threads": (
                f"Baru saja menerapkan sistem {topic}: cukup 1 ide, langsung keluar video YouTube 16:9, Shorts/Reels/TikTok 9:16, 5 slide carousel, caption semua platform, plus auto-draft & laporan detail. "
                "Menurut kalian tahap mana yang paling wajib diotomatisasi duluan?"
            ),
            "post_facebook": (
                f"Ingin jadwal upload YouTube dan media sosial tetap konsisten tanpa kehabisan waktu?\n\n"
                f"Di paket konten kali ini kita bahas {topic} — alur kerja lengkap dari riset ide, naskah, voiceover, render video, hingga auto-draft dan laporan publikasi.\n\n"
                f"{cta_soc}\n" + " ".join(hashtags_list)
            ),
            "hashtags": hashtags_list,
        },
    }


def generate_content_blueprint(
    idea: TopicIdea,
    config: dict[str, Any],
    brief_override_path: Path | None = None,
    include_long: bool = True,
) -> dict[str, Any]:
    now_iso = datetime.now(timezone.utc).isoformat()
    if brief_override_path and brief_override_path.exists():
        loaded = json.loads(brief_override_path.read_text(encoding="utf-8"))
        loaded.setdefault("meta", {})
        loaded["meta"].setdefault("topic", idea.topic)
        loaded["meta"].setdefault("slug", slugify(loaded["meta"]["topic"]))
        loaded["meta"].setdefault("generated_at", now_iso)
        loaded["meta"]["generator_mode"] = "external_brief_json"
        if config.get("channel", {}).get("language", "en") == "en" and isinstance(loaded.get("shorts_reels_tiktok"), dict):
            shorts_block = loaded["shorts_reels_tiktok"]
            shorts_block["pov_3d_episode"] = normalize_pov_3d_episode(
                shorts_block.get("pov_3d_episode"),
                topic=str(loaded["meta"].get("topic") or idea.topic),
                angle=str(loaded["meta"].get("angle") or idea.angle),
                hook=str(loaded["meta"].get("hook") or idea.hook),
                scenes_meta=shorts_block.get("scenes"),
                config=config,
                pillar=str(loaded["meta"].get("pillar") or getattr(idea, "pillar", "")),
            )
        return loaded

    gemini_result, used_model = _generate_with_gemini(idea, config, include_long=include_long)
    fallback_bp = _build_structured_fallback(idea, config)
    if isinstance(gemini_result, dict):
        blueprint = gemini_result
        mode = f"gemini_api:{used_model}"
        # Guard against malformed Gemini sections (e.g., carousel_social returned as a list of slides!)
        for sec_key in ("youtube_long", "shorts_reels_tiktok", "carousel_social"):
            sec_val = blueprint.get(sec_key)
            fb_sec = fallback_bp.get(sec_key, {})
            if isinstance(sec_val, list):
                merged = dict(fb_sec)
                if sec_key == "carousel_social" and sec_val and isinstance(sec_val[0], dict):
                    merged["slides"] = sec_val[:5]
                elif sec_key in ("youtube_long", "shorts_reels_tiktok") and sec_val and isinstance(sec_val[0], dict):
                    merged["scenes"] = sec_val
                blueprint[sec_key] = merged
            elif not isinstance(sec_val, dict):
                blueprint[sec_key] = dict(fb_sec)
            else:
                for req_k, req_v in fb_sec.items():
                    if not sec_val.get(req_k):
                        sec_val[req_k] = req_v
    else:
        blueprint = fallback_bp
        mode = "structured_local_template"

    active_pillar = getattr(idea, "pillar", "")
    if (
        config.get("channel", {}).get("language", "en") == "en"
        and active_pillar in _ISLAMIC_PILLARS_ALL
        and isinstance(blueprint.get("shorts_reels_tiktok"), dict)
    ):
        from src.islamic_story_acts import resolve_ab_reflection_choice, resolve_story_acts

        shorts_blk = blueprint["shorts_reels_tiktok"]
        dalil_d = dict(idea.dalil) if isinstance(getattr(idea, "dalil", None), dict) else None
        ab_resolved = resolve_ab_reflection_choice(
            {
                "topic": idea.topic,
                "angle": idea.angle,
                "pillar": active_pillar,
                "dalil": dalil_d,
                "story_acts": blueprint.get("story_acts"),
            },
            shorts_blk.get("scenes"),
        )
        acts_resolved = resolve_story_acts(
            {
                "topic": idea.topic,
                "angle": idea.angle,
                "pillar": active_pillar,
                "dalil": dalil_d,
                "story_acts": blueprint.get("story_acts"),
            },
            shorts_blk.get("scenes") or [],
        )
        shorts_blk["scenes"] = _tighten_shorts_narration(
            shorts_blk.get("scenes") or [],
            ab_resolved,
            dalil=dalil_d,
            pillar_id=active_pillar,
            story_acts=acts_resolved,
        )
        blueprint.setdefault("story_acts", {})
        if isinstance(blueprint["story_acts"], dict):
            blueprint["story_acts"]["hook_kicker"] = acts_resolved["hook_kicker"]
            blueprint["story_acts"]["frame0_headline"] = acts_resolved["frame0_headline"]
            blueprint["story_acts"]["scene2_story"] = acts_resolved["scene2_story"]
            blueprint["story_acts"]["scene3_action"] = acts_resolved["scene3_action"]
        sc_list = shorts_blk.get("scenes") or []
        if sc_list and isinstance(sc_list[0], dict):
            vh0 = str(sc_list[0].get("visual_headline") or "").strip()
            if not vh0 or "..." in vh0 or vh0.upper() == acts_resolved["hook_kicker"].upper() or len(vh0) < 10:
                sc_list[0]["visual_headline"] = acts_resolved["frame0_headline"]

    if (
        config.get("channel", {}).get("language", "en") == "en"
        and active_pillar not in ISLAMIC_FORMAT_PROFILES
        and isinstance(blueprint.get("shorts_reels_tiktok"), dict)
    ):
        shorts_block = blueprint["shorts_reels_tiktok"]
        shorts_block["pov_3d_episode"] = normalize_pov_3d_episode(
            shorts_block.get("pov_3d_episode"),
            topic=idea.topic,
            angle=idea.angle,
            hook=idea.hook,
            scenes_meta=shorts_block.get("scenes"),
            config=config,
            pillar=active_pillar,
        )

    if isinstance(blueprint.get("youtube_long"), dict):
        yt_l = blueprint["youtube_long"]
        yt_l["title"] = _clean_complete_title(str(yt_l.get("title") or idea.topic), 85)
        if isinstance(yt_l.get("alt_titles"), list):
            yt_l["alt_titles"] = [_clean_complete_title(str(t), 85) for t in yt_l["alt_titles"] if str(t).strip()]
    if isinstance(blueprint.get("shorts_reels_tiktok"), dict):
        sh_b = blueprint["shorts_reels_tiktok"]
        sh_b["title"] = (
            _build_viral_sniper_short_title(
                str(sh_b.get("title") or idea.topic),
                dalil=getattr(idea, "dalil", None) if isinstance(getattr(idea, "dalil", None), dict) else None,
                story_acts=blueprint.get("story_acts") if isinstance(blueprint.get("story_acts"), dict) else None,
            )
            if active_pillar in _ISLAMIC_PILLARS_ALL
            else _clean_complete_title(str(sh_b.get("title") or idea.topic), 74)
        )

    blueprint["meta"] = {
        "topic": idea.topic,
        "pillar": getattr(idea, "pillar", "prophetic_habits"),
        "pillar_label": getattr(idea, "pillar_label", "Prophetic Habits & Daily Sunnah"),
        "dalil": dict(idea.dalil) if isinstance(getattr(idea, "dalil", None), dict) else None,
        "story_acts": dict(blueprint.get("story_acts")) if isinstance(blueprint.get("story_acts"), dict) else None,
        "angle": idea.angle,
        "hook": idea.hook,
        "source": idea.source,
        "source_url": idea.source_url,
        "keywords": idea.keywords or [],
        "slug": slugify(idea.topic),
        "channel_name": config.get("channel", {}).get("name", "Creator Studio"),
        "channel_handle": config.get("channel", {}).get("handle", "@creator"),
        "language": config.get("channel", {}).get("language", "id"),
        "generated_at": now_iso,
        "generator_mode": mode,
    }
    return blueprint
