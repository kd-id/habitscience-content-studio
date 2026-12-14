"""Unit tests for Studio v10 Islamic Luminous Visuals, Verified Dalil Bank & Instrument-Free Audio."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.arabic_audio import parse_quran_citation, resolve_dalil_arabic_audio
from src.config_loader import load_config
from src.ideation import PILLAR_TOPIC_BANKS, select_topic
from src.islamic_story_acts import resolve_story_acts
from src.islamic_visual_engine import (
    ISLAMIC_VISUAL_MODES,
    _load_amiri_font_css,
    _resolve_dalil_payload,
    build_islamic_visual_html,
)
from src.scriptwriter import ISLAMIC_FORMAT_PROFILES, _build_gemini_prompt, generate_content_blueprint
from src.sfx_engine import _nature_bed_spec


class TestIslamicVisualsV10(unittest.TestCase):
    def test_all_30_topics_have_verified_arabic_translit_translation_citation(self) -> None:
        self.assertEqual(
            set(PILLAR_TOPIC_BANKS.keys()),
            {
                "minute_wisdom_dua",
                "prophetic_habits",
                "sunnah_paper_story",
                "quran_mental_peace",
                "sunnah_particle_map",
                "hadith_cinematic_story",
                "islamic_science_qa_pov",
            },
        )
        total = 0
        seen_citations: set[str] = set()
        for pillar_id, bank in PILLAR_TOPIC_BANKS.items():
            self.assertGreaterEqual(len(bank), 5, f"Pillar {pillar_id} should have >= 5 curated verified topics")
            for item in bank:
                total += 1
                dalil = item.get("dalil")
                self.assertIsInstance(dalil, dict, f"Missing dalil dict in {item['topic']}")
                assert isinstance(dalil, dict)
                arabic = dalil.get("arabic", "")
                self.assertTrue(any("\u0600" <= ch <= "\u06FF" for ch in arabic), f"Expected Arabic script in {item['topic']}")
                self.assertTrue(len(dalil.get("transliteration", "")) >= 10)
                self.assertTrue(len(dalil.get("translation", "")) >= 15)
                cit = dalil.get("citation", "")
                self.assertTrue(len(cit) >= 8, f"Expected verified citation in {item['topic']}")
                seen_citations.add(cit)
        self.assertGreaterEqual(total, 53)
        self.assertGreaterEqual(len(seen_citations), 46)

    def test_amiri_calligraphy_fonts_bundled_and_embeddable(self) -> None:
        css = _load_amiri_font_css()
        self.assertIn("AmiriCalligraphy", css)
        self.assertIn("data:font/ttf;base64,", css)
        self.assertIn("font-weight: 400", css)
        self.assertIn("font-weight: 700", css)

    def test_all_three_v10_modes_build_valid_html_for_9x16_and_16x9(self) -> None:
        sample = PILLAR_TOPIC_BANKS["quran_mental_peace"][0]
        dalil_payload = _resolve_dalil_payload(
            topic_meta={
                "topic": sample["topic"],
                "pillar_label": "Qur'an Wisdom & Mental Peace",
                "channel_handle": "@HabitSains",
                "dalil": sample["dalil"],
            },
            scenes_meta=[],
        )
        payload = {
            "fps": 24,
            "total_dur": 20.0,
            "dalil": dalil_payload,
            "scenes": [{"idx": 0, "start": 0.0, "end": 20.0, "badge": "01 • REFLECT", "headline": "Inner Peace"}],
            "captions": [{"start": 0.2, "end": 3.0, "words": [{"w": "Hearts", "s": 0.2, "e": 0.8}, {"w": "find", "s": 0.8, "e": 1.4}, {"w": "rest.", "s": 1.4, "e": 2.2}]}],
            "rms": [0.4] * 48,
        }
        for mode in ISLAMIC_VISUAL_MODES:
            for w, h in ((720, 1280), (1280, 720)):
                html_doc = build_islamic_visual_html(mode, payload, w, h)
                self.assertIn("window.renderAt", html_doc)
                self.assertIn("AmiriCalligraphy", html_doc)
                self.assertIn("QUR'AN 13:28", html_doc)
                self.assertIn("أَلَا بِذِكْرِ اللَّهِ", html_doc)

    def test_nature_soundscape_contains_zero_musical_oscillators(self) -> None:
        for preset in ("dawn_breeze", "gentle_rain", "calm_water"):
            inp, flt = _nature_bed_spec(preset, duration_sec=30.0, vol_db=-27.0)
            joined = " ".join(inp) + " " + flt
            self.assertIn("anoisesrc=", joined)
            self.assertNotIn("aevalsrc", joined)
            self.assertNotIn("sin(", joined)

    def test_config_routes_six_distinct_v10_modes_and_nature_only_audio(self) -> None:
        cfg = load_config()
        self.assertEqual(cfg["video"].get("ambient_bgm_mode"), "nature_only")
        self.assertTrue(cfg["video"].get("use_hyperframes", False))
        rot = cfg["content_pillars"]["rotation"]
        self.assertEqual(
            [p["id"] for p in rot],
            [
                "minute_wisdom_dua",
                "prophetic_habits",
                "quran_mental_peace",
                "sunnah_particle_map",
                "hadith_cinematic_story",
                "islamic_science_qa_pov",
            ],
        )
        expected_short = [
            "islamic_nature_transform",
            "islamic_luminous_sky",
            "islamic_gold_visualizer",
            "islamic_particle_map",
            "islamic_cinematic_metaphor",
            "islamic_science_qa_3d",
        ]
        self.assertEqual([p["visual_style_short"] for p in rot], expected_short)
        self.assertEqual(rot[-1]["visual_style_short"], "islamic_science_qa_3d")

    def test_select_topic_and_fallback_blueprint_preserve_verified_dalil(self) -> None:
        cfg = load_config()
        with tempfile.TemporaryDirectory() as tmp:
            hist = Path(tmp) / "history.json"
            hist.write_text("[]", encoding="utf-8")
            idea = select_topic(config=cfg, history_file=hist)
            self.assertIsInstance(idea.dalil, dict)
            assert isinstance(idea.dalil, dict)
            with patch("src.scriptwriter._generate_with_gemini", return_value=(None, "")):
                bp = generate_content_blueprint(idea, cfg)
            self.assertEqual(bp["meta"]["dalil"]["citation"], idea.dalil["citation"])
            self.assertIn(idea.dalil["citation"], bp["youtube_long"]["description"])
            self.assertEqual(len(bp["carousel_social"]["slides"]), 5)

    def test_anti_rancu_isolated_format_prompts_never_mix_styles_or_legacy_pov(self) -> None:
        from src.ideation import TopicIdea

        cfg = load_config()
        self.assertEqual(
            set(ISLAMIC_FORMAT_PROFILES.keys()),
            {
                "minute_wisdom_dua",
                "prophetic_habits",
                "sunnah_paper_story",
                "quran_mental_peace",
                "sunnah_particle_map",
                "hadith_cinematic_story",
            },
        )
        for pillar_id, prof in ISLAMIC_FORMAT_PROFILES.items():
            sample = PILLAR_TOPIC_BANKS[pillar_id][0]
            idea = TopicIdea(
                topic=sample["topic"],
                angle=sample["angle"],
                hook=sample["hook"],
                source="test",
                pillar=pillar_id,
                pillar_label=prof["format_name"],
                dalil=sample["dalil"],
            )
            prompt = _build_gemini_prompt(idea, cfg)
            self.assertIn(prof["visual_style"], prompt)
            self.assertIn(prof["nature_audio"], prompt)
            self.assertIn(sample["dalil"]["citation"], prompt)
            # Strictly isolated: zero legacy POV clutter AND zero competing format visual modes!
            self.assertNotIn("pov_3d_episode", prompt)
            for other_id, other_prof in ISLAMIC_FORMAT_PROFILES.items():
                if other_id != pillar_id:
                    self.assertNotIn(other_prof["visual_style"], prompt)

    def test_quran_citation_parser_and_uncut_qari_adab_routing(self) -> None:
        self.assertEqual(parse_quran_citation("QUR'AN 13:28"), (13, 28, 28))
        self.assertEqual(parse_quran_citation("QUR'AN 94:5-6"), (94, 5, 6))
        self.assertEqual(parse_quran_citation("QUR'AN 78:9-10"), (78, 9, 10))
        self.assertIsNone(parse_quran_citation("SAHIH AL-BUKHARI 6464"))
        self.assertIsNone(parse_quran_citation("SUNAN ABI DAWUD 2606"))

        cfg = load_config()
        with tempfile.TemporaryDirectory() as tmp:
            wdir = Path(tmp)
            fake_qari = wdir / "q.wav"
            fake_qari.write_bytes(b"RIFF" + b"\x00" * 64)
            fake_tts = wdir / "t.wav"
            fake_tts.write_bytes(b"RIFF" + b"\x00" * 64)

            # 1) Studio v26: Short complete Qur'an Ayah (<=9.5s) uses uncut Mishary Alafasy Qari + word timings;
            # longer complete ayahs (>9.5s, e.g., 15.5s) route to compact ar-SA-HamedNeural on Shorts while keeping uncut Qari on Long!
            fake_segs = [{"i": 0, "s": 0.1, "e": 0.9}, {"i": 1, "s": 0.9, "e": 1.8}]
            with patch("src.arabic_audio.fetch_everyayah_quran_wav", return_value=(fake_qari, 7.8)), \
                 patch("src.arabic_audio.fetch_quran_word_timings", return_value=fake_segs):
                res = resolve_dalil_arabic_audio(
                    PILLAR_TOPIC_BANKS["quran_mental_peace"][2]["dalil"], wdir, cfg, is_short=True
                )
                assert res is not None
                self.assertTrue(res.is_real_qari)
                self.assertIn("everyayah:", res.source)
                self.assertEqual(len(res.word_timings), 2)

            with patch("src.arabic_audio.fetch_everyayah_quran_wav", return_value=(fake_qari, 15.5)), \
                 patch("src.arabic_audio.synthesize_arabic_tts_wav", return_value=(fake_tts, 6.5)):
                res_s = resolve_dalil_arabic_audio(
                    PILLAR_TOPIC_BANKS["quran_mental_peace"][2]["dalil"], wdir, cfg, is_short=True
                )
                assert res_s is not None
                self.assertFalse(res_s.is_real_qari)
                self.assertIn("ar-SA-HamedNeural", res_s.source)
                res_l = resolve_dalil_arabic_audio(
                    PILLAR_TOPIC_BANKS["quran_mental_peace"][2]["dalil"], wdir, cfg, is_short=False
                )
                assert res_l is not None
                self.assertTrue(res_l.is_real_qari)

            # 2) Curated Qur'an excerpt (is_excerpt=True, e.g., 2:286) routes straight to ar-SA-HamedNeural so displayed words match spoken audio 100%!
            with patch("src.arabic_audio.fetch_everyayah_quran_wav") as mock_everyayah, \
                 patch("src.arabic_audio.synthesize_arabic_tts_wav", return_value=(fake_tts, 4.2)):
                res = resolve_dalil_arabic_audio(
                    PILLAR_TOPIC_BANKS["hadith_cinematic_story"][3]["dalil"], wdir, cfg, is_short=True
                )
                assert res is not None
                self.assertFalse(res.is_real_qari)
                self.assertIn("ar-SA-HamedNeural", res.source)
                mock_everyayah.assert_not_called()

            # 3) Hadith / Prophetic Dua routes cleanly to Saudi Arabic TTS (ar-SA-HamedNeural)
            with patch("src.arabic_audio.synthesize_arabic_tts_wav", return_value=(fake_tts, 3.8)):
                res = resolve_dalil_arabic_audio(
                    PILLAR_TOPIC_BANKS["prophetic_habits"][1]["dalil"], wdir, cfg, is_short=True
                )
                assert res is not None
                self.assertFalse(res.is_real_qari)
                self.assertIn("ar-SA-HamedNeural", res.source)

    def test_v12_complete_verses_papercraft_kit_and_exact_word_sync(self) -> None:
        # 1) Verify all 11 studio-lit 2.5D Paper-Cutout transparent PNG sprites exist in assets/papercraft_kit/
        kit_dir = Path(__file__).resolve().parent.parent / "assets" / "papercraft_kit"
        expected_sprites = {
            "presenter_point.png", "presenter_scroll.png", "presenter_dua.png",
            "sunburst_3d.png", "calendar_3d.png", "plaque_islamic.png",
            "open_book_3d.png", "cloud_3d.png", "dome_medallion_3d.png",
            "garden_arch_fg.png", "sunrise_hills_fg.png",
        }
        present = {p.name for p in kit_dir.glob("*.png")}
        self.assertTrue(expected_sprites.issubset(present), f"Missing sprites: {expected_sprites - present}")

        # 2) Complete Qur'an verses (13:28, 14:7, 2:153, 25:63) have full Ayah Arabic matching EveryAyah 1:1
        by_cit = {
            item["dalil"]["citation"]: item["dalil"]
            for bank in PILLAR_TOPIC_BANKS.values()
            for item in bank
        }
        self.assertIn("الَّذِينَ آمَنُوا", by_cit["QUR'AN 13:28"]["arabic"])
        self.assertIn("أَلَا بِذِكْرِ اللَّهِ", by_cit["QUR'AN 13:28"]["arabic"])
        self.assertIn("وَإِذْ تَأَذَّنَ", by_cit["QUR'AN 14:7"]["arabic"])
        self.assertIn("يَـٰٓأَيُّهَا", by_cit["QUR'AN 2:153"]["arabic"])
        self.assertIn("قَالُوا سَلَامًا", by_cit["QUR'AN 25:63"]["arabic"])
        for ex_cit in ("QUR'AN 13:11", "QUR'AN 65:3", "QUR'AN 3:173", "QUR'AN 2:286"):
            self.assertTrue(by_cit[ex_cit].get("is_excerpt"), f"Expected is_excerpt=True on {ex_cit}")

        # 3) All 6 modes wire exact millisecond Arabic word karaoke (`buildArabicKaraokeHTML` + `updateArabicKaraokeAt`)
        sample = PILLAR_TOPIC_BANKS["quran_mental_peace"][0]
        dalil_payload = _resolve_dalil_payload(
            topic_meta={"topic": sample["topic"], "pillar_label": "Qur'an Peace", "channel_handle": "@HabitSains", "dalil": sample["dalil"]},
            scenes_meta=[],
        )
        payload = {
            "fps": 24,
            "total_dur": 30.0,
            "dalil": dalil_payload,
            "scenes": [{"idx": 0, "start": 0.0, "end": 30.0, "badge": "01 • HOOK", "headline": "Quiet Mind"}],
            "captions": [],
            "rms": [0.3] * 24,
        }
        for mode in ISLAMIC_VISUAL_MODES:
            for w, h in ((720, 1280), (1280, 720)):
                html = build_islamic_visual_html(mode, payload, w, h)
                self.assertIn("buildArabicKaraokeHTML", html, f"{mode} missing buildArabicKaraokeHTML")
                self.assertIn("updateArabicKaraokeAt", html, f"{mode} missing updateArabicKaraokeAt")
                self.assertIn("springOut", html, f"{mode} missing springOut true-motion curve")
                if mode == "islamic_paper_craft":
                    self.assertIn("sunburst_3d", html)
                    self.assertIn("window._assetsReady", html)

    def test_v125_six_pillar_human_editorial_carousels_and_amiri_rtl(self) -> None:
        from src.islamic_carousel_engine import CAROUSEL_THEMES, build_islamic_carousel_html

        cfg = load_config()
        seen_themes: set[str] = set()
        for pillar_id, bank in PILLAR_TOPIC_BANKS.items():
            sample = bank[0]
            bp = {
                "meta": {
                    "topic": sample["topic"],
                    "angle": sample["angle"],
                    "hook": sample["hook"],
                    "pillar": pillar_id,
                    "channel_handle": "@HabitSains",
                    "dalil": sample["dalil"],
                },
                "carousel_social": {
                    "slides": [
                        {"slide_no": 1, "badge": "COVER", "headline": sample["topic"], "body": sample["hook"], "highlight": ""},
                        {"slide_no": 2, "badge": "SOURCE", "headline": "Verified Wisdom", "body": "Reflect slowly on these words.", "highlight": sample["dalil"]["citation"]},
                        {"slide_no": 3, "badge": "SCIENCE", "headline": "How It Calms Your Brain", "body": "Quiet Prophetic rhythm lowers mental noise.", "highlight": ""},
                        {"slide_no": 4, "badge": "PRACTICE", "headline": "Try This Today", "body": "1) Pause for one breath. 2) Whisper Dhikr. 3) Keep it daily.", "highlight": "Consistency beats intensity."},
                        {"slide_no": 5, "badge": "KEEPSAKE", "headline": "Hold On To Peace", "body": "Save this reminder for a busy day.", "highlight": "Save & share"},
                    ]
                },
            }
            html_doc, theme_id = build_islamic_carousel_html(bp, cfg)
            seen_themes.add(theme_id)
            self.assertIn("AmiriCalligraphy", html_doc)
            self.assertIn("direction: rtl", html_doc)
            self.assertIn(sample["dalil"]["arabic"], html_doc)
            self.assertIn(sample["dalil"]["citation"], html_doc)
            for s_idx in range(1, 6):
                self.assertIn(f'id="slide_0{s_idx}"', html_doc)
            if pillar_id == "sunnah_paper_story":
                self.assertIn("data:image/png;base64,", html_doc)
        self.assertEqual(len(seen_themes), 7)
        self.assertEqual(set(CAROUSEL_THEMES.keys()), set(PILLAR_TOPIC_BANKS.keys()))

    def test_v13_high_ctr_thumbnails_and_zero_internal_act_hook_debug_labels(self) -> None:
        from src.islamic_thumbnail_engine import build_high_ctr_thumbnail_html

        cfg = load_config()
        # 1) All 6 video engines must NEVER leak internal 'ACT 1', '1. HOOK', '1. THE HOOK', or 'ACT ${act.num}' onto screen
        sample = PILLAR_TOPIC_BANKS["quran_mental_peace"][0]
        dalil_p = _resolve_dalil_payload(
            topic_meta={"topic": sample["topic"], "pillar_label": "Qur'an Peace", "channel_handle": "@HabitSains", "dalil": sample["dalil"]},
            scenes_meta=[],
        )
        payload = {
            "fps": 24, "total_dur": 30.0, "dalil": dalil_p,
            "scenes": [{"idx": 0, "start": 0.0, "end": 30.0, "badge": "REFLECT", "headline": "Quiet Mind"}],
            "captions": [], "rms": [0.3] * 24,
        }
        forbidden_ui = ("ACT 1 •", "ACT 2 •", "ACT 3 •", "ACT 4 •", "1. HOOK", "1. THE HOOK", "2. VERIFIED DALIL", "ACT ${act.num}")
        for mode in ISLAMIC_VISUAL_MODES:
            html_doc = build_islamic_visual_html(mode, payload, 720, 1280)
            for bad in forbidden_ui:
                self.assertNotIn(bad, html_doc, f"Internal script label '{bad}' leaked into {mode}")

        # 2) High-CTR Thumbnail engine covers all 6 Islamic pillars + secular fallback
        seen_t: set[str] = set()
        for pid, bank in PILLAR_TOPIC_BANKS.items():
            item = bank[0]
            bp = {"meta": {"topic": item["topic"], "pillar": pid, "dalil": item["dalil"]}, "youtube_long": {"thumbnail": {}}}
            t_html, t_theme = build_high_ctr_thumbnail_html(bp, cfg)
            seen_t.add(t_theme)
            self.assertIn("1280px", t_html)
            self.assertIn("AmiriCalligraphy", t_html)
        self.assertEqual(len(seen_t), 7)

    def test_v135_topic_specific_carousel_assets_vary_across_titles_and_pillars(self) -> None:
        from src.islamic_carousel_engine import build_islamic_carousel_html, resolve_carousel_asset_kit

        # 1) All 11 new topic-specific 3D paper-cutout sprites exist in assets/papercraft_kit/
        kit_dir = Path(__file__).resolve().parent.parent / "assets" / "papercraft_kit"
        new_sprites = {
            "ocean_needle_3d.png", "lantern_heart_3d.png", "storm_to_bloom_3d.png",
            "compass_arch_3d.png", "fajr_mosque_3d.png", "crescent_window_3d.png",
            "water_pitcher_3d.png", "balance_scale_3d.png", "hourglass_focus_3d.png",
            "growing_sapling_3d.png", "brain_bloom_3d.png",
        }
        present = {p.name for p in kit_dir.glob("*.png")}
        self.assertTrue(new_sprites.issubset(present), f"Missing v13.5 sprites: {new_sprites - present}")

        # 2) Across the 6 flagship pillar posts (bank[0]), ALL 6 Slide 1 hero props MUST be 100% distinct!
        cfg = load_config()
        flagship_s1_props: set[str] = set()
        seen_s2_frames: set[str] = set()
        seen_s4_fgs: set[str] = set()
        for pillar_id, bank in PILLAR_TOPIC_BANKS.items():
            # Also verify titles WITHIN the same pillar get multiple distinct Slide 1 assets!
            pillar_s1_props: set[str] = set()
            for idx, item in enumerate(bank):
                bp = {
                    "meta": {"topic": item["topic"], "angle": item["angle"], "hook": item["hook"], "pillar": pillar_id, "keywords": item["keywords"], "dalil": item["dalil"]},
                    "carousel_social": {"slides": [{"slide_no": i, "headline": item["topic"], "body": item["hook"]} for i in range(1, 6)]},
                }
                acts = resolve_story_acts(bp["meta"], scenes_meta=[])
                plan = resolve_carousel_asset_kit(bp, pillar_id, item["dalil"], acts)
                pillar_s1_props.add(plan["slide1_prop"])
                # Never duplicate Slide 1 prop onto Slide 3 or Slide 5 inside the same carousel!
                self.assertNotEqual(plan["slide1_prop"], plan["slide3_prop"], f"Duplicate S1/S3 prop on {item['topic']}")
                self.assertNotEqual(plan["slide1_prop"], plan["slide5_prop"], f"Duplicate S1/S5 prop on {item['topic']}")
                if idx == 0:
                    flagship_s1_props.add(plan["slide1_prop"])
                    seen_s2_frames.add(plan["slide2_frame"])
                    seen_s4_fgs.add(plan["slide4_fg"])
                    html_doc, _ = build_islamic_carousel_html(bp, cfg)
                    self.assertIn(f'data-prop="{plan["slide1_prop"]}"', html_doc)
                    self.assertIn(f'data-frame="{plan["slide2_frame"]}"', html_doc)
                    self.assertIn(f'data-fg="{plan["slide4_fg"]}"', html_doc)
            self.assertGreaterEqual(len(pillar_s1_props), 4, f"Pillar {pillar_id} reused too many Slide 1 assets: {pillar_s1_props}")

        self.assertEqual(len(flagship_s1_props), 7, f"Expected 7 distinct flagship Slide 1 props, got {flagship_s1_props}")
        self.assertEqual(len(seen_s2_frames), 3, f"Expected all 3 Arabic calligraphy frames used, got {seen_s2_frames}")
        self.assertGreaterEqual(len(seen_s4_fgs), 3, f"Expected >=3 distinct Slide 4 foregrounds, got {seen_s4_fgs}")

    def test_v14_edge_tts_word_boundary_sync_and_pillar7_3d_pov_schedule(self) -> None:
        import inspect
        from src import voiceover

        src_edge = inspect.getsource(voiceover._synthesize_single_scene_edge)
        self.assertIn('boundary="WordBoundary"', src_edge)

        # Verify Pillar #7 3D POV Q&A script builds & normalizes cleanly for ALL 5 Islamic Science topics!
        from src.scriptwriter import build_topic_matched_pov_3d_episode, normalize_pov_3d_episode
        for item in PILLAR_TOPIC_BANKS["islamic_science_qa_pov"]:
            raw_ep = build_topic_matched_pov_3d_episode(topic=item["topic"], pillar="islamic_science_qa_pov")
            ep = normalize_pov_3d_episode(raw_ep, topic=item["topic"], pillar="islamic_science_qa_pov")
            self.assertEqual(len(ep["dialogue"]), 8)
            self.assertEqual(ep["dialogue"][0]["beat"], "intro")
            self.assertIn("scan_title", ep["props"])
            self.assertIn("option_a", ep["props"])
            self.assertIn("scene_env", ep["props"])
            self.assertIn("ISLAMIC SCIENCE", ep["props"]["series_eyebrow"])

        # Verify malformed Gemini carousel_social (list instead of dict) never crashes generate_content_blueprint
        from src.ideation import TopicIdea
        cfg = load_config()
        idea = TopicIdea(
            topic="Why Does Waking Up for Fajr Make Your Brain Sharper Than Sleeping In?",
            angle="Circadian clarity", hook="Wake up sharp", source="test",
            pillar="islamic_science_qa_pov", pillar_label="Islamic Science Q&A (3D POV)",
            dalil=PILLAR_TOPIC_BANKS["islamic_science_qa_pov"][0]["dalil"],
        )
        malformed_gem = {
            "youtube_long": {"title": "Fajr Brain", "scenes": [{"scene_no": 1, "narration": "Test"}]},
            "shorts_reels_tiktok": {"title": "Fajr Short", "scenes": [{"scene_no": 1, "narration": "Test"}]},
            "carousel_social": [{"slide_no": 1, "headline": "Fajr", "body": "Body"}],  # list instead of dict!
        }
        with patch("src.scriptwriter._generate_with_gemini", return_value=(malformed_gem, "gemini-3.6-flash")):
            bp = generate_content_blueprint(idea, cfg)
            self.assertIsInstance(bp["carousel_social"], dict)
            self.assertTrue(bp["carousel_social"].get("caption_instagram"))
            self.assertTrue(bp["carousel_social"].get("slides"))

    def test_v15_all_video_engines_embed_distinct_topic_matched_3d_assets(self) -> None:
        from src.islamic_story_acts import load_episode_prop_data_uris

        seen_act1: set[str] = set()
        for pid, bank in PILLAR_TOPIC_BANKS.items():
            item = bank[0]
            acts = resolve_story_acts(
                {"topic": item["topic"], "angle": item["angle"], "keywords": item["keywords"], "dalil": item["dalil"]},
                [],
                history_file=Path("output/_nonexistent_test_hist.json"),
            )
            self.assertNotEqual(acts["act1_prop"], acts["act3_prop"])
            self.assertNotEqual(acts["act1_prop"], acts["act4_prop"])
            seen_act1.add(acts["act1_prop"])
            uris = load_episode_prop_data_uris(acts)
            self.assertIn(acts["act1_prop"], uris)
            self.assertIn(acts["act3_prop"], uris)
        self.assertEqual(len(seen_act1), 7, f"Expected 7 distinct flagship video Act 1 3D props, got {seen_act1}")

        # Verify all 6 Islamic video modes embed `prop_kit` and `draw3DTopicProp`
        sample = PILLAR_TOPIC_BANKS["quran_mental_peace"][0]
        acts = resolve_story_acts({"topic": sample["topic"], "angle": sample["angle"], "dalil": sample["dalil"]}, [])
        dalil_p = _resolve_dalil_payload(topic_meta={"topic": sample["topic"], "dalil": sample["dalil"]}, scenes_meta=[])
        payload = {
            "fps": 24, "total_dur": 30.0, "dalil": dalil_p, "story_acts": acts,
            "scenes": [{"idx": 0, "start": 0.0, "end": 30.0, "badge": "REFLECT", "headline": "Quiet Mind"}],
            "captions": [], "rms": [0.3] * 24,
        }
        for mode in ISLAMIC_VISUAL_MODES:
            html_doc = build_islamic_visual_html(mode, payload, 720, 1280)
            self.assertIn("data:image/png;base64,", html_doc, f"{mode} missing embedded 3D prop sprite")
            self.assertIn("draw3DTopicProp", html_doc, f"{mode} missing draw3DTopicProp renderer")

    def test_four_act_storytelling_staging_across_all_30_topics_and_6_modes(self) -> None:
        # Every single curated topic must resolve a valid 4-Act visual plan
        valid_hooks = {"phone_chaos", "anger_heat", "heavy_wall", "rushing_calendar", "comparison_scroll", "needle_ocean", "racing_mind"}
        valid_explainers = {"brain_wave_calm", "focus_battery_charge", "one_third_pie", "posture_cool_down", "four_pillar_map", "before_after_cards"}
        for pillar_id, bank in PILLAR_TOPIC_BANKS.items():
            for item in bank:
                acts = resolve_story_acts(
                    {"topic": item["topic"], "angle": item["angle"], "dalil": item["dalil"]},
                    scenes_meta=[],
                )
                self.assertIn(acts["hook_visual"], valid_hooks, f"Bad hook_visual for {item['topic']}")
                self.assertIn(acts["explainer_visual"], valid_explainers, f"Bad explainer_visual for {item['topic']}")
                self.assertTrue(len(acts["core_lesson"]) >= 16, f"Core lesson too short for {item['topic']}")
                self.assertTrue(len(acts["stat_badge"]) >= 8)

        # Every one of the 6 visual templates must wire the 4-Act visual engine & stage toggles
        sample = PILLAR_TOPIC_BANKS["quran_mental_peace"][0]
        dalil_payload = _resolve_dalil_payload(
            topic_meta={"topic": sample["topic"], "pillar_label": "Qur'an Peace", "channel_handle": "@HabitSains", "dalil": sample["dalil"]},
            scenes_meta=[],
        )
        payload = {
            "fps": 24,
            "total_dur": 30.0,
            "dalil": dalil_payload,
            "scenes": [{"idx": 0, "start": 0.0, "end": 30.0, "badge": "01 • HOOK", "headline": "Quiet Mind"}],
            "captions": [],
            "rms": [0.3] * 24,
        }
        for mode in ISLAMIC_VISUAL_MODES:
            html = build_islamic_visual_html(mode, payload, 720, 1280)
            self.assertIn("computeFourActTiming", html, f"{mode} missing computeFourActTiming")
            self.assertIn("getCurrentAct", html, f"{mode} missing getCurrentAct")
            self.assertIn("drawAct1HookVisual", html, f"{mode} missing drawAct1HookVisual")
            self.assertIn("drawAct3ExplainerVisual", html, f"{mode} missing drawAct3ExplainerVisual")
            self.assertIn("THE LESSON", html.upper(), f"{mode} missing Act 4 Core Lesson card")

    def test_v16_fresh_flux_art_and_strict_antirepeat_history(self) -> None:
        import json
        import tempfile
        from PIL import Image
        from src.islamic_story_acts import (
            get_recently_used_props,
            load_episode_prop_data_uris,
            resolve_video_topic_props,
        )

        # 1) Anti-repeat history: props used in recent published episodes are skipped on fallback
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            hist_file = td_path / "history.json"
            hist_file.write_text(
                json.dumps([
                    {"topic": "Old Ep 1", "used_props": ["ocean_needle_3d", "compass_arch_3d", "growing_sapling_3d"]},
                    {"topic": "Old Ep 2", "used_props": ["lantern_heart_3d", "brain_bloom_3d", "fajr_mosque_3d"]},
                ]),
                encoding="utf-8",
            )
            recent = get_recently_used_props(history_file=hist_file, lookback=5)
            self.assertIn("ocean_needle_3d", recent)
            self.assertIn("lantern_heart_3d", recent)

            picked = resolve_video_topic_props(
                {"topic": "Never Make Small Dua (Needle Over Ocean)", "dalil": {"citation": "SAHIH MUSLIM 2577"}},
                recently_used_props=recent,
            )
            self.assertNotIn(picked["act1_prop"], recent)
            self.assertNotIn(picked["act3_prop"], recent)
            self.assertNotIn(picked["act4_prop"], recent)
            self.assertEqual(len({picked["act1_prop"], picked["act3_prop"], picked["act4_prop"]}), 3)

            # 2) Fresh FLUX art pack overrides static sprites with fresh_act1/act3/act4 data URIs
            fresh_paths: dict[str, Path] = {}
            for slot, color in (("act1", (30, 90, 70)), ("act3", (22, 40, 88)), ("act4", (180, 120, 40))):
                p = td_path / f"flux_{slot}.jpg"
                im = Image.new("RGB", (512, 512), color)
                # Ensure file size > 4000 bytes with non-uniform noise pattern
                px = im.load()
                for y in range(0, 512, 2):
                    for x in range(0, 512, 2):
                        px[x, y] = ((color[0] + x) % 256, (color[1] + y) % 256, (color[2] + x + y) % 256)
                im.save(p, format="JPEG", quality=90)
                fresh_paths[slot] = p

            acts = {"act1_prop": "calendar_3d", "act3_prop": "open_book_3d", "act4_prop": "dome_medallion_3d"}
            uris = load_episode_prop_data_uris(acts, fresh_art_paths=fresh_paths)
            self.assertEqual(acts["fresh_art_source"], "cloudflare_flux")
            self.assertEqual(acts["act1_prop"], "fresh_act1")
            self.assertEqual(acts["act3_prop"], "fresh_act3")
            self.assertEqual(acts["act4_prop"], "fresh_act4")
            self.assertTrue(uris["fresh_act1"].startswith("data:image/jpeg;base64,"))
            self.assertTrue(uris["fresh_act3"].startswith("data:image/jpeg;base64,"))
            self.assertTrue(uris["fresh_act4"].startswith("data:image/jpeg;base64,"))

            # 3) All 6 video modes wire _propRoundRect + isFreshFlux card renderer cleanly
            sample = PILLAR_TOPIC_BANKS["minute_wisdom_dua"][1]
            dalil_p = _resolve_dalil_payload(topic_meta={"topic": sample["topic"], "dalil": sample["dalil"]}, scenes_meta=[])
            payload = {
                "fps": 24, "total_dur": 30.0, "dalil": dalil_p, "story_acts": acts, "prop_kit": uris,
                "scenes": [{"idx": 0, "start": 0.0, "end": 30.0, "badge": "WISDOM", "headline": sample["topic"]}],
                "captions": [], "rms": [0.3] * 24,
            }
            for mode in ISLAMIC_VISUAL_MODES:
                html_doc = build_islamic_visual_html(mode, payload, 720, 1280)
                self.assertIn("_propRoundRect", html_doc, f"{mode} missing _propRoundRect")
                self.assertIn("fresh_act1", html_doc, f"{mode} missing fresh_act1")

    def test_v16_four_layer_image_fallback_chain_l1_to_l2_to_l3(self) -> None:
        import base64
        import os
        import tempfile
        from io import BytesIO
        from unittest.mock import MagicMock, patch
        from PIL import Image
        from src.media_assets import _try_cloudflare_flux_image

        buf = BytesIO()
        im = Image.new("RGB", (256, 256), (40, 110, 90))
        px = im.load()
        for y in range(0, 256, 2):
            for x in range(0, 256, 2):
                px[x, y] = ((40 + x) % 256, (110 + y) % 256, (90 + x + y) % 256)
        im.save(buf, format="JPEG", quality=92)
        valid_jpg = buf.getvalue()
        valid_b64 = base64.b64encode(valid_jpg).decode("ascii")

        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            cfg = {"ai": {"use_cloudflare_flux": True, "use_pollinations_fallback": True}, "visual": {}}

            # Case A: L1 (FLUX) returns 429 rate-limit -> auto-falls back to L2 (Leonardo Lucid-Origin)
            r_429 = MagicMock(status_code=429, text="rate limit", headers={"Content-Type": "application/json"})
            r_l2_ok = MagicMock(status_code=200, headers={"Content-Type": "application/json"})
            r_l2_ok.json.return_value = {"result": {"image": valid_b64}}
            with patch.dict(os.environ, {"CLOUDFLARE_ACCOUNT_ID": "acct", "CLOUDFLARE_API_TOKEN": "tok"}):
                with patch("src.media_assets.requests.post", side_effect=[r_429, r_l2_ok]) as m_post:
                    out_l2 = _try_cloudflare_flux_image("calm courtyard", "1:1", cfg, td_path / "l2.jpg")
                    self.assertIsNotNone(out_l2)
                    self.assertTrue(out_l2.exists())
                    self.assertEqual(m_post.call_count, 2)
                    self.assertIn("lucid-origin", m_post.call_args_list[1].args[0])

            # Case B: Both L1 & L2 fail (503) -> auto-falls back to L3 (Pollinations zero-key)
            r_503 = MagicMock(status_code=503, text="down", headers={"Content-Type": "application/json"})
            r_l3_ok = MagicMock(status_code=200, headers={"Content-Type": "image/jpeg"}, content=valid_jpg)
            with patch.dict(os.environ, {"CLOUDFLARE_ACCOUNT_ID": "acct", "CLOUDFLARE_API_TOKEN": "tok"}):
                with patch("src.media_assets.requests.post", side_effect=[r_503, r_503]):
                    with patch("src.media_assets.requests.get", return_value=r_l3_ok) as m_get:
                        out_l3 = _try_cloudflare_flux_image("calm courtyard", "1:1", cfg, td_path / "l3.jpg")
                        self.assertIsNotNone(out_l3)
                        self.assertTrue(out_l3.exists())
                        self.assertEqual(m_get.call_count, 1)
                        self.assertIn("pollinations.ai", m_get.call_args.args[0])

    def test_v171_carousel_and_thumbnail_embed_fresh_flux_art(self) -> None:
        import tempfile
        from PIL import Image
        from src.islamic_carousel_engine import build_islamic_carousel_html
        from src.islamic_thumbnail_engine import build_high_ctr_thumbnail_html

        cfg = load_config()
        sample = PILLAR_TOPIC_BANKS["minute_wisdom_dua"][1]
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            f1 = td_path / "flux_act1.jpg"
            f3 = td_path / "flux_act3.jpg"
            for p, col in ((f1, (30, 80, 60)), (f3, (60, 40, 90))):
                im = Image.new("RGB", (320, 320), col)
                px = im.load()
                for y in range(0, 320, 2):
                    for x in range(0, 320, 2):
                        px[x, y] = ((col[0] + x) % 256, (col[1] + y) % 256, (col[2] + x + y) % 256)
                im.save(p, format="JPEG", quality=90)

            bp = {
                "meta": {
                    "topic": sample["topic"],
                    "angle": sample["angle"],
                    "hook": sample["hook"],
                    "pillar": "minute_wisdom_dua",
                    "channel_handle": "@HabitSains",
                    "dalil": sample["dalil"],
                    "fresh_art_paths": {"act1": str(f1), "act3": str(f3)},
                },
                "youtube_long": {"title": sample["topic"], "scenes": []},
                "carousel_social": {
                    "slides": [
                        {"slide_no": 1, "badge": "COVER", "headline": sample["topic"], "body": sample["hook"], "highlight": ""},
                        {"slide_no": 2, "badge": "SOURCE", "headline": "Verified Wisdom", "body": "Reflect slowly.", "highlight": sample["dalil"]["citation"]},
                        {"slide_no": 3, "badge": "SCIENCE", "headline": "Brain Science", "body": "Calms the nervous system.", "highlight": ""},
                        {"slide_no": 4, "badge": "PRACTICE", "headline": "Try Today", "body": "1) Sit down. 2) Breathe. 3) Pause.", "highlight": ""},
                        {"slide_no": 5, "badge": "KEEPSAKE", "headline": "Hold Peace", "body": "Save & share.", "highlight": ""},
                    ]
                },
            }
            c_html, _ = build_islamic_carousel_html(bp, cfg)
            self.assertIn('alt="fresh_act1"', c_html)
            self.assertIn('alt="fresh_act3"', c_html)
            self.assertIn("data:image/jpeg;base64,", c_html)

            t_html, _ = build_high_ctr_thumbnail_html(bp, cfg)
            self.assertIn('alt="fresh_flux_thumb"', t_html)
            self.assertIn("data:image/jpeg;base64,", t_html)

    def test_v18_priority0_nano_banana_episode_art_resolves_without_network(self) -> None:
        from src.islamic_story_acts import load_episode_prop_data_uris
        from src.media_assets import generate_episode_flux_art_pack, resolve_pregenerated_episode_art

        # Tonight's upcoming unpublished episode MUST resolve directly from assets/episode_art/
        meta = {"topic": "Why the Prophet Told Angry People to Sit Down Right Away (Body-Brain Reset)", "pillar": "minute_wisdom_dua"}
        pre = resolve_pregenerated_episode_art(meta)
        self.assertIn("act1", pre)
        self.assertTrue(pre["act1"].exists())

        # generate_episode_flux_art_pack returns Priority-0 Nano Banana pack even with use_cloudflare_flux=False!
        pack = generate_episode_flux_art_pack(meta, [], Path("output/_unused_tmp"), {"ai": {"use_cloudflare_flux": False}})
        self.assertEqual(pack.get("act1"), pre["act1"])

        acts = {"act1_prop": "calendar_3d", "act3_prop": "open_book_3d", "act4_prop": "dome_medallion_3d"}
        uris = load_episode_prop_data_uris(acts, fresh_art_paths=pack)
        self.assertEqual(acts["fresh_art_source"], "nano_banana_pregenerated")
        self.assertEqual(acts["act1_prop"], "fresh_act1")
        self.assertTrue(uris["fresh_act1"].startswith("data:image/jpeg;base64,"))

    def test_v19_hyperframes_all_5_pillars_build_valid_contract(self) -> None:
        from src.hyperframes_engine import HYPERFRAMES_SUPPORTED_MODES, build_hyperframes_project

        sample = PILLAR_TOPIC_BANKS["minute_wisdom_dua"][2]
        meta = {"topic": sample["topic"], "angle": sample["angle"], "dalil": sample["dalil"]}
        scenes = [
            {"idx": 0, "start": 0.0, "end": 5.0, "headline": sample["topic"]},
            {"idx": 1, "start": 5.0, "end": 12.0, "headline": sample["angle"]},
            {"idx": 2, "start": 12.0, "end": 16.0, "headline": "Calm Daily Rhythm"},
        ]
        acts = resolve_story_acts(meta, scenes)
        dalil_p = _resolve_dalil_payload(meta, scenes)
        with tempfile.TemporaryDirectory() as td:
            for mode in HYPERFRAMES_SUPPORTED_MODES:
                for w, h in ((1080, 1920), (1920, 1080)):
                    pdir = Path(td) / f"{mode}_{w}x{h}"
                    idx_html = build_hyperframes_project(
                        project_dir=pdir, mode=mode, width=w, height=h, total_dur=16.0,
                        dalil=dalil_p, story_acts=acts, arabic_window={"start": 4.8, "end": 8.2},
                        scenes=scenes, captions=[{"start": 0.4, "end": 3.5, "words": [{"w": "Calm"}, {"w": "mind"}]}],
                    )
                    html_txt = idx_html.read_text(encoding="utf-8")
                    self.assertIn('data-composition-id="main"', html_txt)
                    self.assertIn('window.__timelines["main"] = tl', html_txt)
                    self.assertIn("AmiriCalligraphy", html_txt)
                    self.assertNotIn("'Amiri'", html_txt)
                    self.assertTrue((pdir / "assets" / "gsap.min.js").exists())
                    self.assertTrue((pdir / "assets" / "fonts" / "Amiri-Bold.ttf").exists())

    def test_v21_shorts_viral_dna_word_box_and_gamified_ab_cta_all_6_pillars(self) -> None:
        from src.hyperframes_engine import HYPERFRAMES_SUPPORTED_MODES, build_hyperframes_project, run_hyperframes_check

        sample = PILLAR_TOPIC_BANKS["minute_wisdom_dua"][2]
        meta = {"topic": sample["topic"], "angle": sample["angle"], "pillar": "minute_wisdom_dua", "dalil": sample["dalil"]}
        scenes = [
            {"idx": 0, "start": 0.0, "end": 4.0, "headline": "STILL OVERTHINKING?"},
            {"idx": 1, "start": 4.0, "end": 8.0, "headline": sample["dalil"]["citation"]},
            {"idx": 2, "start": 8.0, "end": 16.0, "headline": "WHY YOUR BRAIN CALMS"},
            {"idx": 3, "start": 16.0, "end": 19.5, "headline": "DON'T RUSH..."},
            {"idx": 4, "start": 19.5, "end": 26.0, "headline": "PICK A OR B"},
        ]
        acts = resolve_story_acts(meta, scenes)
        self.assertIn("ab_choice", acts)
        dalil_p = _resolve_dalil_payload(meta, scenes)
        caps = [
            {"start": 0.3, "end": 3.5, "words": [{"w": "Mind", "s": 0.3, "e": 1.2}, {"w": "racing?", "s": 1.2, "e": 2.8}]},
            {"start": 16.2, "end": 19.2, "words": [{"w": "Pick", "s": 16.2, "e": 17.5}, {"w": "now.", "s": 17.5, "e": 19.0}]},
        ]
        with tempfile.TemporaryDirectory() as td:
            for mode in HYPERFRAMES_SUPPORTED_MODES:
                pdir = Path(td) / f"v21_{mode}"
                idx_html = build_hyperframes_project(
                    project_dir=pdir, mode=mode, width=1080, height=1920, total_dur=22.0,
                    dalil=dalil_p, story_acts=acts, arabic_window={"start": 4.0, "end": 8.0},
                    scenes=scenes[:4], captions=caps,
                )
                txt = idx_html.read_text(encoding="utf-8")
                self.assertIn('class="cap-w"', txt)
                self.assertIn('id="v26LoopStage"', txt)
                self.assertIn('id="v26LoopPill"', txt)
                self.assertIn('id="firstCommentClip"', txt)
                self.assertIn("Full Arabic + Prayer in First Comment", txt)
                self.assertIn(acts["ab_choice"]["option_a"][:36], txt)
                self.assertNotIn('id="dnaCtaStage"', txt)
                self.assertNotIn('id="hostStage"', txt)
                self.assertIn("AmiriCalligraphy", txt)
            pdir_host = Path(td) / "v21_host_opt"
            idx_host = build_hyperframes_project(
                project_dir=pdir_host, mode="islamic_nature_transform", width=1080, height=1920, total_dur=22.0,
                dalil=dalil_p, story_acts=acts, arabic_window={"start": 4.0, "end": 8.0},
                scenes=scenes[:4], captions=caps, enable_2d_host=True,
            )
            host_txt = idx_host.read_text(encoding="utf-8")
            self.assertIn('id="hostStage"', host_txt)
            self.assertIn('id="hostVoiceRig"', host_txt)
            for p_name in ("pose_hook", "pose_countdown", "pose_like_a", "pose_choose_ab"):
                self.assertTrue((pdir_host / "assets" / "host" / f"{p_name}.png").exists())
            qa = run_hyperframes_check(Path(td) / "v21_islamic_nature_transform", timeout_sec=120)
            self.assertTrue(qa.get("ok"), f"HyperFrames QA failed: {qa}")
            self.assertEqual(qa.get("error_count"), 0)

    def test_v215_host_animator_vo_intonation_curve_and_pose_timeline(self) -> None:
        import math
        import struct
        import wave
        from src.host_animator import extract_vo_intonation_curve, resolve_host_pose_timeline

        with tempfile.TemporaryDirectory() as td:
            wav_p = Path(td) / "test_vo.wav"
            sr = 16000
            dur_s = 8.0
            nframes = int(sr * dur_s)
            samples: list[int] = []
            for i in range(nframes):
                t = i / sr
                if t < 1.5 or t >= 5.5:
                    # Active speech burst (modulated multi-tone)
                    val = int(18000 * math.sin(2 * math.pi * 240 * t) * (0.6 + 0.4 * math.sin(2 * math.pi * 6 * t)))
                elif 2.5 <= t <= 5.5:
                    # Arabic recitation window (must be calmly damped to 0 in host bounce curve)
                    val = int(16000 * math.sin(2 * math.pi * 210 * t))
                else:
                    val = 0
                samples.append(max(-32767, min(32767, val)))
            with wave.open(str(wav_p), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))

            arabic_win = {"start": 2.5, "end": 5.5}
            curve = extract_vo_intonation_curve(wav_p, total_dur=dur_s, arabic_window=arabic_win, sample_hz=12)
            self.assertEqual(len(curve), 96)
            speech_e = [curve[i][0] for i in range(3, 15)]
            silence_e = [curve[i][0] for i in range(19, 28)]
            arabic_e = [curve[i][0] for i in range(32, 62)]
            tail_e = [curve[i][0] for i in range(69, 90)]
            self.assertTrue(max(speech_e) >= 40)
            self.assertEqual(max(silence_e), 0)
            self.assertEqual(max(arabic_e), 0)
            self.assertTrue(max(tail_e) >= 40)

        bounds = {
            "act1_start": 0.0,
            "act2_start": 4.2,
            "act3_start": 8.4,
            "act4_start": 16.0,
            "cta_split": 19.6,
            "total": 26.0,
        }
        scenes = [
            {"start": 0.0, "headline": "STOP QUITTING ON DAY TWO"},
            {"start": 4.2, "headline": "SAHIH AL-BUKHARI 69"},
            {"start": 8.4, "headline": "WHY YOUR BRAIN SHUTS DOWN"},
            {"start": 16.0, "headline": "DON'T RUSH..."},
            {"start": 19.6, "headline": "PICK A OR B"},
        ]
        captions = [
            {"start": 0.2, "end": 1.8, "words": [{"w": "Ever"}, {"w": "quit"}, {"w": "early?"}]},
            {"start": 2.1, "end": 3.8, "words": [{"w": "Why"}, {"w": "does"}, {"w": "shame"}, {"w": "stop?"}]},
            {"start": 8.6, "end": 10.6, "words": [{"w": "Science"}, {"w": "shows"}, {"w": "stress."}]},
            {"start": 11.4, "end": 14.5, "words": [{"w": "Tiny"}, {"w": "steps"}, {"w": "bring"}, {"w": "calm"}, {"w": "focus."}]},
        ]
        cues = resolve_host_pose_timeline(scenes, captions, {}, bounds, arabic_window={"start": 4.2, "end": 8.4}, is_short=True)
        poses_seq = [c["pose"] for c in cues]
        for expected in (
            "pose_hook",
            "pose_explain",
            "pose_reflect",
            "pose_aha",
            "pose_countdown",
            "pose_like_a",
            "pose_subscribe_b",
            "pose_choose_ab",
        ):
            self.assertIn(expected, poses_seq, f"Missing pose {expected} in {cues}")

    def test_v216_calm_vo_config_sanitizer_and_tight_shorts_script(self) -> None:
        import inspect
        from types import SimpleNamespace
        from src import voiceover
        from src.ideation import TopicIdea
        from src.scriptwriter import _build_english_fallback, _tighten_shorts_narration

        cfg = load_config()
        vo_cfg = cfg["voiceover"]
        self.assertEqual(vo_cfg["provider"], "edge_tts")
        self.assertEqual(vo_cfg["rate_shorts"], "-6%")
        self.assertLessEqual(int(str(vo_cfg["rate_long"]).rstrip("%")), -6)
        shorts_cfg = cfg["video"]["shorts"]
        self.assertEqual(int(shorts_cfg["max_duration_sec"]), 28)
        self.assertLessEqual(float(shorts_cfg["padding_after_audio_sec"]), 0.30)

        # Gemini TTS must NEVER prepend prose style_prompt into spoken `contents`
        src_gem = inspect.getsource(voiceover._synthesize_scene_gemini_tts)
        self.assertNotIn("f\"{style_prompt", src_gem)

        captured_contents: list[str] = []
        fake_wav = b"RIFF$\x00\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x80>\x00\x00\x00}\x00\x00\x02\x00\x10\x00data\x00\x00\x00\x00"

        class _FakeModels:
            def generate_content(self, model, contents, config):
                captured_contents.append(str(contents))
                part = SimpleNamespace(inline_data=SimpleNamespace(data=fake_wav, mime_type="audio/mp3"))
                return SimpleNamespace(candidates=[SimpleNamespace(content=SimpleNamespace(parts=[part]))])

        fake_client = SimpleNamespace(models=_FakeModels())
        with tempfile.TemporaryDirectory() as td:
            out_mp3 = Path(td) / "sc1.mp3"
            with patch("google.genai.Client", return_value=fake_client), \
                 patch("src.voiceover._write_audio_bytes_to_mp3", side_effect=lambda raw_bytes, mime_type, out_mp3: out_mp3.write_bytes(b"ID3" + b"\x00" * 1024)), \
                 patch("src.voiceover.probe_duration_sec", return_value=4.5):
                ok, _ = voiceover._synthesize_scene_gemini_tts(
                    text="Ever feel quiet peace?",
                    style_prompt="Speak warmly and calmly never rushed",
                    voice_name="Puck",
                    tts_models=["gemini-3.8-flash-tts"],
                    out_mp3=out_mp3,
                )
        self.assertTrue(ok)
        self.assertEqual(captured_contents[0], "Ever feel quiet peace?")

        # Verify all 6 active pillars produce crisp, complete 5-beat scripts (<=65 words, 0 '...')
        active_pillars = (
            "minute_wisdom_dua",
            "prophetic_habits",
            "quran_mental_peace",
            "sunnah_particle_map",
            "hadith_cinematic_story",
            "islamic_science_qa_pov",
        )
        for pid in active_pillars:
            for item in PILLAR_TOPIC_BANKS[pid]:
                idea = TopicIdea(
                    topic=item["topic"],
                    angle=item["angle"],
                    hook=item["hook"],
                    source="test",
                    pillar=pid,
                    pillar_label=pid,
                    keywords=item.get("keywords") or [],
                    dalil=item.get("dalil"),
                )
                bp = _build_english_fallback(idea, cfg)
                scenes = bp["shorts_reels_tiktok"]["scenes"]
                self.assertEqual(len(scenes), 4, f"Expected 4 scenes for {pid}")
                tot_words = sum(len(sc["narration"].split()) for sc in scenes)
                self.assertTrue(32 <= tot_words <= 54, f"{pid} '{item['topic']}' out of 32..54 words: {tot_words}")
                for sc in scenes:
                    self.assertNotIn("...", sc["narration"], f"Broken ellipsis in {pid}: {sc['narration']}")
                joined_sc = " ".join(sc["narration"].lower() for sc in scenes)
                self.assertNotIn("reminds us:", scenes[1]["narration"].lower())
                self.assertIn("first comment", scenes[2]["narration"].lower())
                self.assertNotIn("three, two, one", joined_sc)
                self.assertNotIn("pick a", joined_sc)

        # Verify _tighten_shorts_narration enforces Studio v26 4-scene Sniper cadence & strips quiz tails
        bloated = [
            {"scene_no": 1, "narration": "First sentence is here! Second extra filler sentence goes on."},
            {"scene_no": 2, "narration": "SAHIH AL-BUKHARI 6464 reminds us: Tiny steady deeds please Allah most."},
            {"scene_no": 3, "narration": "Calm consistent habits calm stress signals quickly."},
            {"scene_no": 4, "narration": "So think really carefully right now about three, two, one and pick a or b."},
        ]
        cleaned = _tighten_shorts_narration(
            bloated,
            {"question": "WHICH WINS?", "option_a": "TINY STEP", "option_b": "QUIET FOCUS"},
            pillar_id="prophetic_habits",
        )
        self.assertEqual(len(cleaned), 4)
        self.assertNotIn("reminds us:", cleaned[1]["narration"].lower())
        self.assertIn("first comment", cleaned[2]["narration"].lower())
        self.assertNotIn("pick a", cleaned[3]["narration"].lower())

    def test_v216_tempo_cap_subtitle_linger_and_word_synced_act4(self) -> None:
        import inspect
        from src import islamic_visual_engine as ive
        from src.host_animator import resolve_host_pose_timeline
        from src.hyperframes_engine import (
            _compute_four_act_bounds,
            build_hyperframes_project,
            run_hyperframes_check,
        )
        from src.islamic_story_acts import resolve_story_acts

        src_asm = inspect.getsource(ive._assemble_bilingual_voice_and_timeline)
        self.assertIn("1.06", src_asm)
        self.assertNotIn("1.32", src_asm)
        self.assertNotIn("1.28", src_asm)

        raw_caps = [
            {"start": 0.20, "end": 0.90, "words": [{"w": "Ever", "s": 0.20, "e": 0.45}, {"w": "quit?", "s": 0.48, "e": 0.90}]},
            {"start": 2.10, "end": 2.40, "words": [{"w": "Pause.", "s": 2.10, "e": 2.40}]},
            {"start": 8.60, "end": 9.40, "words": [{"w": "Calm", "s": 8.60, "e": 8.95}, {"w": "steps", "s": 8.98, "e": 9.40}]},
        ]
        ar_win = {"start": 3.00, "end": 8.20}
        lingered = ive._apply_caption_linger(raw_caps, total_dur=15.0, arabic_window=ar_win)
        self.assertAlmostEqual(lingered[0]["end"], 1.22, places=2)
        self.assertLess(lingered[0]["end"], lingered[1]["start"])
        self.assertGreaterEqual(lingered[1]["end"], 2.72)
        self.assertLess(lingered[1]["end"], ar_win["start"])

        scenes = [
            {"idx": 0, "start": 0.0, "end": 3.0, "headline": "STOP QUITTING"},
            {"idx": 1, "start": 3.0, "end": 8.2, "headline": "SAHIH AL-BUKHARI 69"},
            {"idx": 2, "start": 8.2, "end": 16.0, "headline": "GENTLE STEPS"},
            {"idx": 3, "start": 16.0, "end": 20.0, "headline": "DON'T RUSH..."},
            {"idx": 4, "start": 20.0, "end": 27.2, "headline": "PICK A OR B"},
        ]
        act4_caps = lingered + [
            {
                "start": 16.1,
                "end": 19.3,
                "words": [
                    {"w": "What", "s": 16.1, "e": 16.4},
                    {"w": "stops?", "s": 16.4, "e": 16.8},
                    {"w": "Don't", "s": 16.9, "e": 17.1},
                    {"w": "rush.", "s": 17.1, "e": 17.35},
                    {"w": "Three,", "s": 17.40, "e": 17.95},
                    {"w": "two,", "s": 18.10, "e": 18.65},
                    {"w": "one.", "s": 18.80, "e": 19.30},
                ],
            },
            {
                "start": 20.1,
                "end": 26.8,
                "words": [
                    {"w": "Pick", "s": 20.1, "e": 20.4},
                    {"w": "A,", "s": 20.4, "e": 20.7},
                    {"w": "strict", "s": 20.8, "e": 21.2},
                    {"w": "rules,", "s": 21.2, "e": 21.6},
                    {"w": "tap", "s": 21.7, "e": 22.0},
                    {"w": "Like.", "s": 22.0, "e": 22.5},
                    {"w": "Pick", "s": 22.90, "e": 23.2},
                    {"w": "B,", "s": 23.2, "e": 23.6},
                    {"w": "quit", "s": 23.6, "e": 23.9},
                    {"w": "early,", "s": 23.9, "e": 24.2},
                    {"w": "subscribe!", "s": 24.2, "e": 24.8},
                    {"w": "Comment", "s": 25.10, "e": 25.6},
                    {"w": "A", "s": 25.6, "e": 25.9},
                    {"w": "or", "s": 25.9, "e": 26.2},
                    {"w": "B!", "s": 26.2, "e": 26.8},
                ],
            },
        ]
        bounds = _compute_four_act_bounds(27.2, ar_win, scenes, is_short=True, captions=act4_caps)
        self.assertAlmostEqual(bounds["cnt3_t"], 17.40, places=2)
        self.assertAlmostEqual(bounds["cnt2_t"], 18.10, places=2)
        self.assertAlmostEqual(bounds["cnt1_t"], 18.80, places=2)
        self.assertAlmostEqual(bounds["cta_c_start"], 22.90, places=2)
        self.assertAlmostEqual(bounds["cta_d_start"], 25.10, places=2)

        cues = resolve_host_pose_timeline(scenes, act4_caps, {}, bounds, arabic_window=ar_win, is_short=True)
        cue_map = {c["pose"]: c["t"] for c in cues}
        self.assertAlmostEqual(cue_map["pose_subscribe_b"], 22.90, places=2)
        self.assertAlmostEqual(cue_map["pose_choose_ab"], 25.10, places=2)

        item = PILLAR_TOPIC_BANKS["minute_wisdom_dua"][0]
        meta = {"topic": item["topic"], "angle": item["angle"], "pillar": "minute_wisdom_dua", "dalil": item["dalil"]}
        acts = resolve_story_acts(meta, scenes)
        dalil_p = ive._resolve_dalil_payload(meta, scenes)
        with tempfile.TemporaryDirectory() as td:
            pdir = Path(td) / "hf_v216_qa"
            build_hyperframes_project(
                project_dir=pdir,
                mode="islamic_nature_transform",
                width=1080,
                height=1920,
                total_dur=27.2,
                dalil=dalil_p,
                story_acts=acts,
                arabic_window=ar_win,
                scenes=scenes,
                captions=act4_caps,
            )
            qa = run_hyperframes_check(pdir, timeout_sec=120)
            self.assertTrue(qa.get("ok"), f"HyperFrames QA failed: {qa}")
            self.assertEqual(qa.get("error_count"), 0)

    def test_v217_friendly_human_voice_eq_and_rajab_seasonal_topics(self) -> None:
        import inspect
        from datetime import datetime, timezone
        from src import islamic_visual_engine as ive
        from src import voiceover
        from src.ideation import TopicIdea, get_active_islamic_seasons, gregorian_to_hijri
        from src.islamic_story_acts import resolve_ab_reflection_choice
        from src.scriptwriter import _build_english_fallback, _tighten_shorts_narration

        cfg = load_config()
        vo_cfg = cfg["voiceover"]
        self.assertIn(vo_cfg["voice_shorts"], ("en-US-AndrewNeural", "en-US-BrianMultilingualNeural"))
        self.assertIn(vo_cfg["voice_long"], ("en-US-AndrewNeural", "en-US-BrianMultilingualNeural"))
        self.assertEqual(vo_cfg["pitch"], "-1Hz")
        self.assertTrue(vo_cfg.get("warm_eq"))

        src_concat = inspect.getsource(voiceover._concat_audio_with_pauses)
        src_asm = inspect.getsource(ive._assemble_bilingual_voice_and_timeline)
        self.assertIn("WARM_FRIENDLY_VOICE_EQ", src_concat)
        self.assertIn("WARM_FRIENDLY_VOICE_EQ", src_asm)

        # Verify civil Hijri calendar conversion & seasonal routing (Rajab 1448H starts ~Dec 10, 2026)
        self.assertEqual(gregorian_to_hijri(2026, 12, 8), (1448, 6, 29))
        self.assertIn("rajab", get_active_islamic_seasons(datetime(2026, 12, 8, tzinfo=timezone.utc)))
        self.assertIn("rajab", get_active_islamic_seasons(datetime(2026, 12, 15, tzinfo=timezone.utc)))
        self.assertIn("shaban", get_active_islamic_seasons(datetime(2027, 1, 15, tzinfo=timezone.utc)))
        self.assertIn("ramadan", get_active_islamic_seasons(datetime(2027, 2, 12, tzinfo=timezone.utc)))

        # Verify every active pillar selects its Rajab topic in early Dec 2026 when unused,
        # and does not select off-season Sha'ban before late Rajab!
        active_pillars = (
            "minute_wisdom_dua",
            "prophetic_habits",
            "quran_mental_peace",
            "sunnah_particle_map",
            "hadith_cinematic_story",
            "islamic_science_qa_pov",
        )
        with tempfile.TemporaryDirectory() as td:
            hist = Path(td) / "history.json"
            hist.write_text("[]", encoding="utf-8")
            dec8 = datetime(2026, 12, 8, tzinfo=timezone.utc)
            for pid in active_pillars:
                picked = select_topic(cfg, hist, preferred_pillar=pid, now_dt=dec8)
                self.assertIn("rajab", picked.topic.lower(), f"Expected Rajab seasonal topic for {pid}, got {picked.topic}")

            # Once all Rajab topics in prophetic_habits are used, Dec 8 must pick evergreen healthy topic (not off-season Sha'ban!)
            rajab_hist = [{"topic": it["topic"], "pillar": "prophetic_habits"} for it in PILLAR_TOPIC_BANKS["prophetic_habits"] if it.get("season") == "rajab"]
            hist.write_text(json.dumps(rajab_hist), encoding="utf-8")
            next_p2 = select_topic(cfg, hist, preferred_pillar="prophetic_habits", now_dt=dec8)
            self.assertNotIn("sha'ban", next_p2.topic.lower())

        # All 53 topics build cleanly (<=65 words, 0 '...') and have specific non-generic A/B CTA choices
        for pid in active_pillars:
            for item in PILLAR_TOPIC_BANKS[pid]:
                idea = TopicIdea(
                    topic=item["topic"], angle=item["angle"], hook=item["hook"],
                    source="test", pillar=pid, pillar_label=pid, dalil=item["dalil"],
                )
                bp = _build_english_fallback(idea, cfg)
                ab = resolve_ab_reflection_choice({"topic": item["topic"], "angle": item["angle"], "pillar": pid, "dalil": item["dalil"]})
                self.assertNotEqual(ab["option_a"], "CALM SUNNAH", f"Expected bespoke A/B CTA for {item['topic']}")
                sc = _tighten_shorts_narration(bp["shorts_reels_tiktok"]["scenes"], ab, dalil=item["dalil"], pillar_id=pid)
                self.assertLessEqual(sum(len(s["narration"].split()) for s in sc), 95, f"{item['topic']} > 95 words")
                for s in sc:
                    self.assertNotIn("...", s["narration"])

    def test_v218_clean_titles_fb_scheduler_ig_throttle_yt_lang_and_bot_timeout(self) -> None:
        from datetime import datetime, timedelta, timezone
        from unittest.mock import MagicMock, patch
        from src import comment_bot
        from src.publisher import _format_shorts_title, _upload_youtube_video
        from src.scheduler_state import (
            allocate_facebook_schedule_ts,
            load_schedule_state,
            save_schedule_state,
            should_publish_instagram_carousel,
        )
        from src.scriptwriter import _clean_complete_title

        # 1. Complete clean titles (zero '...' ellipses, clean clause cut & #Shorts word-safe framing)
        t1 = _clean_complete_title(
            "Why Does Waking Up for Fajr Make Your Brain Sharper Than Sleeping In? (Fajr Circadian Clock)",
            max_len=74,
        )
        self.assertEqual(t1, "Why Does Waking Up for Fajr Make Your Brain Sharper Than Sleeping In?")
        self.assertNotIn("...", t1)

        t2 = _clean_complete_title("Why Small Daily Habits Beat Big Bursts of Motivation in Life", max_len=42)
        self.assertNotIn("...", t2)
        self.assertFalse(t2.endswith((" of", " the", " and", " in")))

        sh_t = _format_shorts_title("Why Does Waking Up for Fajr Make Your Brain Sharper Than Sleeping In Really Early...")
        self.assertTrue(sh_t.endswith(" #Shorts"))
        self.assertLessEqual(len(sh_t), 100)
        self.assertNotIn("...", sh_t)

        # 2. Facebook Prime Time anti-collision scheduler advances slots cleanly
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            sf = Path(td) / "schedule_state.json"
            now = datetime(2026, 12, 8, 9, 0, 0, tzinfo=timezone.utc)
            ts1, st1 = allocate_facebook_schedule_ts(sf, config={"publishing": {"schedule": {"us_prime_hours_utc": [12, 16, 21]}}}, now_utc=now)
            save_schedule_state(sf, st1)
            ts2, st2 = allocate_facebook_schedule_ts(sf, config={"publishing": {"schedule": {"us_prime_hours_utc": [12, 16, 21]}}}, now_utc=now)
            self.assertNotEqual(ts1, ts2)
            self.assertEqual(ts1, int(datetime(2026, 12, 8, 12, 0, 0, tzinfo=timezone.utc).timestamp()))
            self.assertEqual(ts2, int(datetime(2026, 12, 8, 16, 0, 0, tzinfo=timezone.utc).timestamp()))

            # 3. Instagram Carousel 18h anti-spam throttle
            save_schedule_state(sf, {"last_ig_carousel_at": (now - timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M:%SZ")})
            ok_recent, reason_recent = should_publish_instagram_carousel(sf, config={"platforms": {"instagram_carousel": {"min_gap_hours": 18}}}, now_utc=now)
            self.assertFalse(ok_recent)
            self.assertIn("18", reason_recent)

            save_schedule_state(sf, {"last_ig_carousel_at": (now - timedelta(hours=20)).strftime("%Y-%m-%dT%H:%M:%SZ")})
            ok_ready, _ = should_publish_instagram_carousel(sf, config={"platforms": {"instagram_carousel": {"min_gap_hours": 18}}}, now_utc=now)
            self.assertTrue(ok_ready)

            # 3b. Integrated publish_all_platforms enforces SKIPPED_RHYTHM within 18h and persists FB slot
            from src.publisher import publish_all_platforms

            out_dir = Path(td) / "output"
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "schedule_state.json").write_text(
                json.dumps({"last_ig_carousel_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}),
                encoding="utf-8",
            )
            run_dir = Path(td) / "run_1"
            run_dir.mkdir(parents=True, exist_ok=True)
            short_mp4 = run_dir / "short.mp4"
            short_mp4.write_bytes(b"\x00" * 64)
            s1 = run_dir / "s1.png"
            s2 = run_dir / "s2.png"
            s1.write_bytes(b"PNG")
            s2.write_bytes(b"PNG")
            bp_stub = {
                "meta": {"topic": "Test Topic", "channel_name": "HabitSains", "pillar": "prophetic_habits"},
                "youtube_long": {"title": "Long Title", "description": "", "tags": []},
                "shorts_reels_tiktok": {"title": "Short Title", "caption_ig_reels": "Cap", "caption_tiktok": "Tik", "caption_yt_shorts": "YT", "hashtags": ["#Sunnah"]},
                "carousel_social": {"caption_instagram": "IG Cap", "caption_linkedin": "LI Cap", "thread_x": ["1/1"], "post_threads": "Th", "post_facebook": "FB Cap", "hashtags": ["#Sunnah"]},
            }
            assets_stub = {
                "youtube_long": {},
                "shorts_reels_tiktok": {"video_path": str(short_mp4)},
                "carousel_social": {"slide_paths": [str(s1), str(s2)]},
            }
            cfg_stub = {
                "channel": {"language": "en"},
                "platforms": {
                    "youtube_long": {"enabled": False},
                    "youtube_shorts": {"enabled": False},
                    "instagram_reels": {"enabled": False},
                    "tiktok": {"enabled": False},
                    "linkedin": {"enabled": False},
                    "x_threads": {"enabled": False},
                    "instagram_carousel": {"enabled": True, "min_gap_hours": 18, "adapter": "direct"},
                    "facebook": {"enabled": True, "adapter": "direct"},
                },
                "publishing": {"save_payload_snapshots": True, "auto_reupload_delays_sec": [], "schedule": {"us_prime_hours_utc": [12, 16, 21]}},
            }
            with patch(
                "src.publisher.publish_facebook_reel_direct",
                return_value={"handled": True, "status": "SCHEDULED", "external_id": "fb1", "url": "https://fb.com/reel/fb1", "notes": "ok"},
            ) as mock_fb:
                pub_sum = publish_all_platforms(bp_stub, assets_stub, run_dir, cfg_stub, Path(td), publish_mode="scheduled", include_long=False)
            by_plat = {r["platform"]: r for r in pub_sum["results"]}
            self.assertEqual(by_plat["Instagram Carousel"]["status"], "SKIPPED_RHYTHM")
            self.assertEqual(by_plat["Facebook Page Reels"]["status"], "SCHEDULED")
            self.assertTrue(mock_fb.call_args.kwargs.get("scheduled_publish_ts"))
            saved_st = load_schedule_state(out_dir / "schedule_state.json")
            self.assertTrue(saved_st.get("last_facebook_publish_at"))

            # 4. YouTube upload snippet enforces defaultLanguage + defaultAudioLanguage and zero '...'
            vid = Path(td) / "sample.mp4"
            vid.write_bytes(b"\x00" * 64)
            captured_bodies: list[dict] = []
            mock_req = MagicMock()
            mock_req.next_chunk.return_value = (None, {"id": "yt_test_123"})
            mock_yt = MagicMock()

            def _fake_insert(**kwargs):
                captured_bodies.append(kwargs["body"])
                mb = kwargs.get("media_body")
                if getattr(mb, "_fd", None):
                    mb._fd.close()
                return mock_req

            mock_yt.videos.return_value.insert.side_effect = _fake_insert
            _upload_youtube_video(
                service=mock_yt,
                video_path=vid,
                title="Calm Mind Title...",
                description="Line 1",
                tags=["sunnah", "habitsains"],
                category_id="27",
                privacy_status="private",
                made_for_kids=False,
                default_language="en",
            )
            self.assertEqual(len(captured_bodies), 1)
            sn = captured_bodies[0]["snippet"]
            self.assertEqual(sn["defaultLanguage"], "en")
            self.assertEqual(sn["defaultAudioLanguage"], "en")
            self.assertNotIn("...", sn["title"])

        # 5. Comment bot timeout-safe fallback returns fast natural reply on Gemini error
        cfg = load_config()
        with patch.dict("os.environ", {"GEMINI_API_KEY": "dummy_test_key"}), patch(
            "google.genai.Client", side_effect=TimeoutError("simulated 503 timeout")
        ):
            rep = comment_bot.generate_human_reply("I pick A bro!", "Fajr habit", "YouTube", cfg, vote="A")
            self.assertTrue(len(rep) >= 6)
            self.assertIn("a", rep.lower())

    def test_v219_gemini_fast_fallback_models_and_image_circuit_breaker(self) -> None:
        import inspect
        from unittest.mock import MagicMock, patch
        from src import media_assets, scriptwriter

        src_gen = inspect.getsource(scriptwriter._generate_with_gemini)
        self.assertIn("HttpOptions(timeout=30000)", src_gen)
        self.assertNotIn("gemini-3.0-flash", src_gen)
        self.assertNotIn("gemini-2.5-flash", src_gen)
        self.assertIn("gemini-3.5-flash-lite", src_gen)

        cfg = load_config()
        self.assertFalse(bool((cfg.get("ai") or {}).get("use_gemini_images")))

        mock_client = MagicMock()
        mock_client.models.generate_content.side_effect = RuntimeError("429 RESOURCE_EXHAUSTED quota")
        img_cfg = {"ai": {"use_cloudflare_flux": False, "use_gemini_images": True, "image_model": "gemini-3.1-flash-image"}}
        with tempfile.TemporaryDirectory() as td:
            out_img = Path(td) / "out.png"
            media_assets._GEMINI_IMAGE_QUOTA_EXHAUSTED = False
            try:
                with patch.dict("os.environ", {"GEMINI_API_KEY": "dummy_test_key"}), patch(
                    "google.genai.Client", return_value=mock_client
                ):
                    res1 = media_assets._try_gemini_image("calm twilight sky", "9:16", img_cfg, out_img)
                    self.assertIsNone(res1)
                    self.assertTrue(media_assets._GEMINI_IMAGE_QUOTA_EXHAUSTED)
                    first_calls = mock_client.models.generate_content.call_count
                    self.assertEqual(first_calls, 1)

                    res2 = media_assets._try_gemini_image("calm twilight sky", "9:16", img_cfg, out_img)
                    self.assertIsNone(res2)
                    self.assertEqual(mock_client.models.generate_content.call_count, 1)
            finally:
                media_assets._GEMINI_IMAGE_QUOTA_EXHAUSTED = False

    def test_v22_retention_shorts_mascot_thumbnails_and_high_search_longs(self) -> None:
        from datetime import datetime, timezone
        from src import islamic_visual_engine as ive
        from src.hyperframes_engine import build_hyperframes_project, run_hyperframes_check
        from src.ideation import HIGH_SEARCH_LONG_BLUEPRINTS, PILLAR_TOPIC_BANKS, TopicIdea, select_topic
        from src.islamic_story_acts import resolve_ab_reflection_choice, resolve_story_acts
        from src.islamic_thumbnail_engine import (
            _pick_thumbnail_host_pose,
            build_high_ctr_thumbnail_html,
            render_high_ctr_youtube_thumbnail,
        )
        from src.scriptwriter import _build_english_fallback, _tighten_shorts_narration

        cfg = load_config()
        active_pillars = (
            "minute_wisdom_dua",
            "prophetic_habits",
            "quran_mental_peace",
            "sunnah_particle_map",
            "hadith_cinematic_story",
            "islamic_science_qa_pov",
        )

        # 1. All 53+ pillar topics AND all 8 HIGH_SEARCH_LONG_BLUEPRINTS tighten to <= 52 words
        all_items = [
            (pid, item) for pid in active_pillars for item in PILLAR_TOPIC_BANKS[pid]
        ] + [(item["pillar"], item) for item in HIGH_SEARCH_LONG_BLUEPRINTS]

        for pid, item in all_items:
            idea = TopicIdea(
                topic=item["topic"],
                angle=item["angle"],
                hook=item["hook"],
                source="test_v22",
                pillar=pid,
                pillar_label=item.get("pillar_label") or pid,
                keywords=item.get("keywords") or [],
                dalil=item["dalil"],
                long_format=str(item.get("long_format") or ""),
                chapter_outline=list(item.get("chapter_outline") or []),
            )
            bp = _build_english_fallback(idea, cfg)
            acts = resolve_story_acts(
                {"topic": item["topic"], "angle": item["angle"], "pillar": pid, "dalil": item["dalil"], "story_acts": bp.get("story_acts")},
                bp["shorts_reels_tiktok"]["scenes"],
            )
            ab = acts["ab_choice"]
            self.assertNotEqual(ab["option_a"], "CALM SUNNAH", f"Missing bespoke A/B CTA for {item['topic']}")
            self.assertNotIn(acts["hook_kicker"], ("STOP & NOTICE THIS", "PROPHETIC BRAIN RESET"), f"Generic kicker for {item['topic']}")
            self.assertTrue(acts.get("frame0_headline") and "..." not in acts["frame0_headline"])
            self.assertNotEqual(acts["frame0_headline"].lower(), acts["hook_kicker"].lower(), f"Duplicate kicker/headline on {item['topic']}")

            self.assertTrue(len((acts.get("scene2_story") or "").split()) >= 10, f"Missing scene2_story on {item['topic']}")
            self.assertTrue(len((acts.get("scene3_action") or "").split()) >= 10, f"Missing scene3_action on {item['topic']}")

            sc = _tighten_shorts_narration(bp["shorts_reels_tiktok"]["scenes"], ab, dalil=item["dalil"], pillar_id=pid, story_acts=acts)
            self.assertEqual(len(sc), 4)
            tot_w = sum(len(s["narration"].split()) for s in sc)
            self.assertTrue(32 <= tot_w <= 54, f"{item['topic']} out of 32..54w range ({tot_w})")
            s1_low = sc[0]["narration"].lower()
            s1_words = len(sc[0]["narration"].split())
            self.assertTrue(5 <= s1_words <= 18, f"Weak/bloated S1 ({s1_words}w) for {item['topic']}: {sc[0]['narration']}")
            self.assertIn("first comment", sc[2]["narration"].lower(), f"Expected first comment trigger in S3 for {item['topic']}")
            for bad_end in (" until.", " every single.", " in surah.", " any.", " to start.", " in the.", " and.", " the."):
                self.assertFalse(s1_low.endswith(bad_end), f"Dangling S1 ending in {item['topic']}: {sc[0]['narration']}")
            cit = str(item["dalil"].get("citation") or "")
            if "4782" in cit:
                self.assertIn("sit down", sc[1]["narration"].lower())
            if "2380" in cit:
                self.assertIn("breath", sc[1]["narration"].lower())
            joined = " ".join(s["narration"].lower() for s in sc)
            self.assertNotIn("three, two, one", joined)
            self.assertNotIn("pick a", joined)
            self.assertNotIn("comment a or b", joined)
            for s in sc:
                self.assertNotIn("...", s["narration"])

        # 2. High-search Long guide routing selects seasonal Rajab guide first on Dec 8, 2026 & injects 12 chapters
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            td_path = Path(td)
            hist = td_path / "history.json"
            hist.write_text("[]", encoding="utf-8")
            dec8 = datetime(2026, 12, 8, tzinfo=timezone.utc)
            long_idea = select_topic(cfg, hist, now_dt=dec8, prefer_long_guide=True)
            self.assertTrue(long_idea.source.startswith("high_search_long:"))
            self.assertIn("rajab", long_idea.topic.lower())
            self.assertEqual(len(long_idea.chapter_outline or []), 12)
            long_bp = _build_english_fallback(long_idea, cfg)
            long_bp["meta"] = {
                "topic": long_idea.topic,
                "pillar": long_idea.pillar,
                "pillar_label": long_idea.pillar_label,
                "dalil": long_idea.dalil,
            }
            self.assertEqual(len(long_bp["youtube_long"]["scenes"]), 12)
            self.assertIn("Chapters:", long_bp["youtube_long"]["description"])

            # 3. HyperFrames Shorts composition keeps Frame-0 Hook & 2D Host visible at opacity: 1 and passes QA gate (0 errors)
            pdir = td_path / "hf_v22_short"
            meta = {"topic": all_items[0][1]["topic"], "angle": all_items[0][1]["angle"], "pillar": "minute_wisdom_dua", "dalil": all_items[0][1]["dalil"]}
            acts = resolve_story_acts(meta, [])
            dalil_p = ive._resolve_dalil_payload(meta, [])
            scenes = [
                {"idx": 0, "start": 0.0, "end": 2.8, "headline": "STOP ANGER FAST"},
                {"idx": 1, "start": 2.8, "end": 7.4, "headline": "SUNNAH WISDOM"},
                {"idx": 2, "start": 7.4, "end": 14.0, "headline": "POSTURE RESETS MIND"},
                {"idx": 3, "start": 14.0, "end": 16.2, "headline": "THREE, TWO, ONE"},
                {"idx": 4, "start": 16.2, "end": 21.8, "headline": "PICK A OR B"},
            ]
            caps = [
                {"start": 0.05, "end": 2.4, "words": [{"w": "Sit", "s": 0.05, "e": 0.6}, {"w": "down", "s": 0.65, "e": 1.2}]},
                {"start": 7.5, "end": 13.5, "words": [{"w": "Calms", "s": 7.5, "e": 8.3}, {"w": "fast.", "s": 8.4, "e": 9.2}]},
            ]
            idx_html = build_hyperframes_project(
                project_dir=pdir,
                mode="islamic_nature_transform",
                width=1080,
                height=1920,
                total_dur=22.0,
                dalil=dalil_p,
                story_acts=acts,
                arabic_window={"start": 2.8, "end": 7.4},
                scenes=scenes,
                captions=caps,
            )
            html_txt = idx_html.read_text(encoding="utf-8")
            self.assertIn('tl.fromTo("#act1 .act-inner", { opacity: 1', html_txt)
            self.assertIn('id="firstCommentClip"', html_txt)
            self.assertIn("Full Arabic + Prayer in First Comment", html_txt)
            self.assertIn('id="v26LoopStage"', html_txt)
            self.assertNotIn('id="subToastClip"', html_txt)
            qa = run_hyperframes_check(pdir, timeout_sec=120)
            self.assertTrue(qa.get("ok"), f"HyperFrames v22 QA failed: {qa}")
            self.assertEqual(qa.get("error_count"), 0)

            # 4. 2D Mascot Long Thumbnail embeds mascot across themes AND renders valid 1280x720 PNG
            self.assertEqual(_pick_thumbnail_host_pose("Why Wudu Resets Anger", "islamic_science_qa_pov", {"lines": ["ANGRY?"]}), "pose_hook")
            self.assertEqual(_pick_thumbnail_host_pose("7 Morning Habits Science", "islamic_science_qa_pov", {"lines": ["7 MORNING"]}), "pose_aha")
            thumb_html, thumb_theme = build_high_ctr_thumbnail_html(long_bp, cfg)
            self.assertEqual(thumb_theme, "prophetic_habits")
            self.assertIn('alt="host_2d_mascot"', thumb_html)
            self.assertIn("left-sub-chip", thumb_html)
            out_png = td_path / "v22_thumb.png"
            render_high_ctr_youtube_thumbnail(long_bp, cfg, out_png)
            self.assertTrue(out_png.exists() and out_png.stat().st_size > 20000)

    def test_v23_core_concept_motion_graphics_all_archetypes_and_zero_duplicate_act3_heading(self) -> None:
        import tempfile
        from src import islamic_visual_engine as ive
        from src.hyperframes_engine import (
            HYPERFRAMES_SUPPORTED_MODES,
            build_hyperframes_project,
            run_hyperframes_check,
        )
        from src.ideation import HIGH_SEARCH_LONG_BLUEPRINTS, PILLAR_TOPIC_BANKS
        from src.islamic_story_acts import resolve_story_acts
        from src.motion_graphics_svg import VALID_MOTION_GRAPHIC_KINDS, resolve_motion_graphic_kind

        all_items: list[tuple[str, dict]] = []
        for pid, items in PILLAR_TOPIC_BANKS.items():
            for it in items:
                all_items.append((pid, it))
        for bp in HIGH_SEARCH_LONG_BLUEPRINTS:
            all_items.append((str(bp.get("pillar") or "prophetic_habits"), bp))

        seen_kinds: set[str] = set()
        for pid, item in all_items:
            dalil_meta = dict(item["dalil"])
            dalil_meta["topic"] = item["topic"]
            acts = resolve_story_acts({"topic": item["topic"], "angle": item["angle"], "pillar": pid, "dalil": item["dalil"]}, [])
            kind = resolve_motion_graphic_kind(acts, dalil_meta)
            self.assertIn(kind, VALID_MOTION_GRAPHIC_KINDS, f"Invalid mg_kind for {item['topic']}: {kind}")
            seen_kinds.add(kind)

            low_t = item["topic"].lower()
            cit = str(item["dalil"].get("citation") or "")
            if "rajab" in low_t or "sha'ban" in low_t:
                self.assertEqual(kind, "rajab_seed_arc")
            elif "2577" in cit or "needle" in low_t:
                self.assertEqual(kind, "needle_ocean")
            elif "2380" in cit or "1/3" in low_t:
                self.assertEqual(kind, "one_third_pie")
            elif "4782" in cit or "sit down" in low_t:
                self.assertEqual(kind, "posture_cool_down")
            elif "al-kahf" in low_t:
                self.assertEqual(kind, "four_pillar_map")

        self.assertEqual(seen_kinds, set(VALID_MOTION_GRAPHIC_KINDS), f"Unreached archetypes: {set(VALID_MOTION_GRAPHIC_KINDS) - seen_kinds}")

        # Build HyperFrames projects across all 6 Shorts modes + 1 Long (1920x1080) & validate 0 QA errors + non-duplicate Act 3 heading
        sample_specs = [
            (HYPERFRAMES_SUPPORTED_MODES[0], PILLAR_TOPIC_BANKS["minute_wisdom_dua"][0], 1080, 1920),  # posture_cool_down / dua
            (HYPERFRAMES_SUPPORTED_MODES[1], HIGH_SEARCH_LONG_BLUEPRINTS[0], 1080, 1920),             # rajab_seed_arc
            (HYPERFRAMES_SUPPORTED_MODES[2], PILLAR_TOPIC_BANKS["quran_mental_peace"][0], 1080, 1920), # brain_wave_calm
            (HYPERFRAMES_SUPPORTED_MODES[3], PILLAR_TOPIC_BANKS["sunnah_particle_map"][0], 1080, 1920),# four_pillar_map / 1/3
            (HYPERFRAMES_SUPPORTED_MODES[4], PILLAR_TOPIC_BANKS["hadith_cinematic_story"][0], 1080, 1920), # needle_ocean
            (HYPERFRAMES_SUPPORTED_MODES[5], PILLAR_TOPIC_BANKS["islamic_science_qa_pov"][0], 1080, 1920), # qa_3d
            (HYPERFRAMES_SUPPORTED_MODES[1], HIGH_SEARCH_LONG_BLUEPRINTS[0], 1920, 1080),             # Long 16:9 check
        ]
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            for idx_s, (mode, item, w, h) in enumerate(sample_specs):
                pdir = Path(td) / f"v23_{idx_s}_{mode}_{w}x{h}"
                meta = {"topic": item["topic"], "angle": item["angle"], "pillar": item.get("pillar", "prophetic_habits"), "dalil": item["dalil"]}
                acts = resolve_story_acts(meta, [])
                dalil_p = ive._resolve_dalil_payload(meta, [])
                cit = str(dalil_p.get("citation") or "VERIFIED SUNNAH").strip()
                scenes = [
                    {"idx": 0, "start": 0.0, "end": 2.8, "headline": acts["frame0_headline"]},
                    {"idx": 1, "start": 2.8, "end": 7.4, "headline": cit},
                    {"idx": 2, "start": 7.4, "end": 14.0, "headline": "Why Your Mind Calms Fast"},
                    {"idx": 3, "start": 14.0, "end": 16.2, "headline": "THREE, TWO, ONE"},
                    {"idx": 4, "start": 16.2, "end": 22.0, "headline": "PICK A OR B"},
                ]
                caps = [
                    {"start": 0.05, "end": 2.4, "words": [{"w": "Pause", "s": 0.05, "e": 0.6}, {"w": "now.", "s": 0.65, "e": 1.2}]},
                    {"start": 7.5, "end": 13.5, "words": [{"w": "Calm", "s": 7.5, "e": 8.3}, {"w": "shift.", "s": 8.4, "e": 9.2}]},
                ]
                idx_html = build_hyperframes_project(
                    project_dir=pdir,
                    mode=mode,
                    width=w,
                    height=h,
                    total_dur=22.0,
                    dalil=dalil_p,
                    story_acts=acts,
                    arabic_window={"start": 2.8, "end": 7.4},
                    scenes=scenes,
                    captions=caps,
                )
                html_txt = idx_html.read_text(encoding="utf-8")
                self.assertIn('id="mgStage"', html_txt)
                self.assertIn('id="mgCard3d"', html_txt)
                self.assertIn('data-mg-kind="', html_txt)
                expected_h2 = str(acts["stat_badge"]).replace("->", "→")
                self.assertIn(f'<h2 class="act3-heading">{expected_h2}</h2>', html_txt)
                self.assertNotIn(f'<h2 class="act3-heading">{cit}</h2>', html_txt)
                qa = run_hyperframes_check(pdir, timeout_sec=120)
                self.assertTrue(qa.get("ok"), f"HyperFrames v23 QA failed for {mode} {w}x{h}: {qa}")
                self.assertEqual(qa.get("error_count"), 0)

    def test_v231_realtime_hijri_12month_seasons_offseason_shield_and_interleaving(self) -> None:
        import json
        import tempfile
        from datetime import datetime, timezone
        from src.config_loader import load_config
        from src.ideation import (
            PILLAR_TOPIC_BANKS,
            get_active_islamic_seasons,
            select_topic,
        )
        from src.islamic_story_acts import resolve_story_acts
        from src.motion_graphics_svg import resolve_motion_graphic_kind

        cfg = load_config()
        # 1. Multi-year real-time Hijri season mapping (2026, 2027, 2028)
        self.assertIn("rajab", get_active_islamic_seasons(datetime(2026, 12, 8, tzinfo=timezone.utc)))
        self.assertIn("shaban", get_active_islamic_seasons(datetime(2027, 1, 15, tzinfo=timezone.utc)))
        self.assertIn("ramadan", get_active_islamic_seasons(datetime(2027, 2, 12, tzinfo=timezone.utc)))
        self.assertIn("shawwal", get_active_islamic_seasons(datetime(2027, 3, 15, tzinfo=timezone.utc)))
        self.assertIn("dhul_hijjah", get_active_islamic_seasons(datetime(2027, 5, 10, tzinfo=timezone.utc)))
        self.assertIn("muharram", get_active_islamic_seasons(datetime(2027, 6, 10, tzinfo=timezone.utc)))
        self.assertEqual(get_active_islamic_seasons(datetime(2027, 7, 8, tzinfo=timezone.utc)), set())
        self.assertIn("ramadan", get_active_islamic_seasons(datetime(2028, 2, 1, tzinfo=timezone.utc)))
        self.assertIn("shawwal", get_active_islamic_seasons(datetime(2028, 3, 2, tzinfo=timezone.utc)))

        # Build set of all seasonal topic titles
        seasonal_titles = {
            it["topic"]: str(it.get("season"))
            for items in PILLAR_TOPIC_BANKS.values()
            for it in items
            if it.get("season")
        }
        self.assertGreaterEqual(len(seasonal_titles), 20)

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            hist = Path(td) / "history.json"

            # 2. Strict Off-Season Shield in Safar 1449H (2027-07-08): never pick seasonal topics even if bank exhausted
            safar_dt = datetime(2027, 7, 8, tzinfo=timezone.utc)
            hist.write_text("[]", encoding="utf-8")
            for pid in PILLAR_TOPIC_BANKS:
                if pid == "sunnah_paper_story":
                    continue
                picked = select_topic(cfg, hist, preferred_pillar=pid, now_dt=safar_dt)
                self.assertNotIn(picked.topic, seasonal_titles, f"Off-season leak in Safar for {pid}: {picked.topic}")

            # Exhaust all evergreen topics in prophetic_habits -> must still never pick Rajab/Shawwal/Dhul Hijjah
            evergreen_p2 = [{"topic": it["topic"], "pillar": "prophetic_habits"} for it in PILLAR_TOPIC_BANKS["prophetic_habits"] if not it.get("season")]
            hist.write_text(json.dumps(evergreen_p2), encoding="utf-8")
            wrapped_safar = select_topic(cfg, hist, preferred_pillar="prophetic_habits", now_dt=safar_dt)
            self.assertNotIn(wrapped_safar.topic, seasonal_titles, f"Wrap-around leaked seasonal topic in Safar: {wrapped_safar.topic}")

            # 3. Balanced Seasonal -> Evergreen -> Seasonal interleaving during Ramadan (2027-02-12)
            ramadan_dt = datetime(2027, 2, 12, tzinfo=timezone.utc)
            hist.write_text("[]", encoding="utf-8")
            p1 = select_topic(cfg, hist, preferred_pillar="minute_wisdom_dua", now_dt=ramadan_dt)
            self.assertEqual(seasonal_titles.get(p1.topic), "ramadan", f"Expected Ramadan topic #1, got {p1.topic}")

            hist.write_text(json.dumps([{"topic": p1.topic, "pillar": "minute_wisdom_dua"}]), encoding="utf-8")
            p2 = select_topic(cfg, hist, preferred_pillar="prophetic_habits", now_dt=ramadan_dt)
            self.assertNotIn(p2.topic, seasonal_titles, f"Expected evergreen interleave #2 after seasonal #1, got {p2.topic}")

            hist.write_text(
                json.dumps([
                    {"topic": p1.topic, "pillar": "minute_wisdom_dua"},
                    {"topic": p2.topic, "pillar": "prophetic_habits"},
                ]),
                encoding="utf-8",
            )
            p3 = select_topic(cfg, hist, preferred_pillar="quran_mental_peace", now_dt=ramadan_dt)
            self.assertEqual(seasonal_titles.get(p3.topic), "ramadan", f"Expected Ramadan alternate #3 after evergreen #2, got {p3.topic}")

        # 4. Ramadan, Shawwal, Dhul Hijjah, and Muharram topics never use rajab_seed_arc diagram
        for items in PILLAR_TOPIC_BANKS.values():
            for it in items:
                s = str(it.get("season") or "")
                if s in ("ramadan", "shawwal", "dhul_hijjah", "muharram"):
                    acts = resolve_story_acts({"topic": it["topic"], "angle": it["angle"], "dalil": it["dalil"]}, [])
                    dm = dict(it["dalil"])
                    dm["topic"] = it["topic"]
                    self.assertNotEqual(resolve_motion_graphic_kind(acts, dm), "rajab_seed_arc", f"Wrong rajab arc on {s}: {it['topic']}")

    def test_v24_reference_dna_cover_flash_arabic_karaoke_halal_sfx_and_stepper(self) -> None:
        import inspect
        import subprocess
        import tempfile
        from src import islamic_visual_engine as ive
        from src.config_loader import load_config
        from src.hyperframes_engine import build_hyperframes_project, run_hyperframes_check
        from src.ideation import HIGH_SEARCH_LONG_BLUEPRINTS
        from src.islamic_story_acts import resolve_story_acts
        from src.sfx_engine import (
            _generate_halal_flip_wav,
            _generate_halal_tap_wav,
            _generate_halal_whoosh_wav,
            mix_nature_voice_soundscape,
        )

        # 1. Verify halal tactile foley SFX contain ZERO musical oscillators (pure noise-only!)
        for fn in (_generate_halal_whoosh_wav, _generate_halal_flip_wav, _generate_halal_tap_wav):
            src_txt = inspect.getsource(fn)
            self.assertIn("anoisesrc=", src_txt)
            self.assertNotIn("aevalsrc", src_txt)
            self.assertNotIn("sin(", src_txt)

        cfg = load_config()
        self.assertTrue(cfg["video"].get("halal_tactile_sfx", False))

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            td_path = Path(td)
            w_wav = td_path / "w.wav"
            f_wav = td_path / "f.wav"
            t_wav = td_path / "t.wav"
            _generate_halal_whoosh_wav(w_wav)
            _generate_halal_flip_wav(f_wav)
            _generate_halal_tap_wav(t_wav)
            for p in (w_wav, f_wav, t_wav):
                self.assertTrue(p.exists() and p.stat().st_size > 2000)

            voice_wav = td_path / "voice.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "10.0", "-c:a", "pcm_s16le", str(voice_wav)],
                capture_output=True, check=True,
            )
            mixed_m4a = td_path / "mixed.m4a"
            mix_nature_voice_soundscape(
                master_voice=voice_wav,
                duration_sec=10.0,
                out_audio=mixed_m4a,
                config=cfg,
                preset="dawn_breeze",
                sfx_cues=[(0.46, "flip"), (4.20, "whoosh"), (8.10, "tap")],
                arabic_window={"start": 3.0, "end": 7.5},
            )
            self.assertTrue(mixed_m4a.exists() and mixed_m4a.stat().st_size > 8000)

            # 2. Verify Shorts HTML DNA (#coverFlashClip, .v24-stepper, Arabic word karaoke .ar-w, progressive captions) + 0 QA errors
            item = HIGH_SEARCH_LONG_BLUEPRINTS[0]
            meta = {"topic": item["topic"], "angle": item["angle"], "pillar": "prophetic_habits", "dalil": item["dalil"]}
            acts = resolve_story_acts(meta, [])
            dalil_p = ive._resolve_dalil_payload(meta, [])
            ar_timings = [{"i": i, "s": round(i * 0.45, 3), "e": round((i + 1) * 0.45, 3)} for i, _ in enumerate(dalil_p["arabic"].split())]
            scenes = [
                {"idx": 0, "start": 0.0, "end": 2.8, "headline": acts["frame0_headline"]},
                {"idx": 1, "start": 2.8, "end": 7.4, "headline": dalil_p["citation"]},
                {"idx": 2, "start": 7.4, "end": 14.0, "headline": "Why Your Mind Calms Fast"},
                {"idx": 3, "start": 14.0, "end": 16.2, "headline": "THREE, TWO, ONE"},
                {"idx": 4, "start": 16.2, "end": 22.0, "headline": "PICK A OR B"},
            ]
            caps = [
                {"start": 0.65, "end": 2.4, "words": [{"w": "Plant", "s": 0.65, "e": 1.1}, {"w": "today.", "s": 1.15, "e": 1.8}]},
                {"start": 7.5, "end": 13.5, "words": [{"w": "Calm", "s": 7.5, "e": 8.3}, {"w": "habit.", "s": 8.4, "e": 9.2}]},
            ]
            pdir_s = td_path / "hf_v24_short"
            idx_short = build_hyperframes_project(
                project_dir=pdir_s,
                mode="islamic_luminous_sky",
                width=1080,
                height=1920,
                total_dur=22.0,
                dalil=dalil_p,
                story_acts=acts,
                arabic_window={"start": 2.8, "end": 7.4},
                scenes=scenes,
                captions=caps,
                arabic_word_timings=ar_timings,
            )
            html_s = idx_short.read_text(encoding="utf-8")
            self.assertNotIn('id="coverFlashClip"', html_s)
            self.assertNotIn('class="v24-stepper"', html_s)
            self.assertIn('id="firstCommentClip"', html_s)
            self.assertIn('id="v26LoopStage"', html_s)
            self.assertIn('id="arw_0" class="ar-w"', html_s)
            self.assertIn("AR_WORD_EVENTS", html_s)
            self.assertIn("rgba(255,255,255,0.68)", html_s)
            qa_s = run_hyperframes_check(pdir_s, timeout_sec=120)
            self.assertTrue(qa_s.get("ok"), f"HyperFrames v24 Shorts QA failed: {qa_s}")
            self.assertEqual(qa_s.get("error_count"), 0)

            # 3. Verify 16:9 Long omits Shorts flash cover & stepper and passes QA with 0 errors
            pdir_l = td_path / "hf_v24_long"
            idx_long = build_hyperframes_project(
                project_dir=pdir_l,
                mode="islamic_luminous_sky",
                width=1920,
                height=1080,
                total_dur=22.0,
                dalil=dalil_p,
                story_acts=acts,
                arabic_window={"start": 2.8, "end": 7.4},
                scenes=scenes,
                captions=caps,
            )
            html_l = idx_long.read_text(encoding="utf-8")
            self.assertNotIn('id="coverFlashClip"', html_l)
            self.assertNotIn('class="v24-stepper"', html_l)
            qa_l = run_hyperframes_check(pdir_l, timeout_sec=120)
            self.assertTrue(qa_l.get("ok"), f"HyperFrames v24 Long QA failed: {qa_l}")
            self.assertEqual(qa_l.get("error_count"), 0)

    def test_v25_save_first_vo_popup_motion_graphics_and_crisp_sfx(self) -> None:
        import inspect
        import subprocess
        import tempfile
        from src import islamic_visual_engine as ive
        from src.config_loader import load_config
        from src.hyperframes_engine import build_hyperframes_project, run_hyperframes_check
        from src.ideation import HIGH_SEARCH_LONG_BLUEPRINTS, PILLAR_TOPIC_BANKS, TopicIdea
        from src.islamic_story_acts import resolve_story_acts
        from src.scriptwriter import _build_english_fallback
        from src.sfx_engine import _generate_halal_pop_wav, mix_nature_voice_soundscape

        src_pop = inspect.getsource(_generate_halal_pop_wav)
        self.assertIn("anoisesrc=", src_pop)
        self.assertNotIn("aevalsrc", src_pop)
        self.assertNotIn("sin(", src_pop)

        cfg = load_config()
        self.assertEqual(int(cfg["video"]["shorts"]["max_duration_sec"]), 28)
        self.assertLessEqual(float(cfg["video"]["shorts_ambient_bgm_volume_db"]), -30.0)

        for pid in ("minute_wisdom_dua", "prophetic_habits", "quran_mental_peace", "sunnah_particle_map", "hadith_cinematic_story", "islamic_science_qa_pov"):
            it = PILLAR_TOPIC_BANKS[pid][0]
            idea = TopicIdea(topic=it["topic"], angle=it["angle"], hook=it["hook"], source="v26", pillar=pid, pillar_label=pid, dalil=it["dalil"])
            bp = _build_english_fallback(idea, cfg)
            sc = bp["shorts_reels_tiktok"]["scenes"]
            self.assertEqual(len(sc), 4)
            self.assertIn("first comment", sc[2]["narration"].lower())
            joined_v26 = " ".join(s["narration"].lower() for s in sc)
            self.assertNotIn("three, two, one", joined_v26)
            self.assertNotIn("comment a or b", joined_v26)

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            td_path = Path(td)
            pop_wav = td_path / "pop.wav"
            _generate_halal_pop_wav(pop_wav)
            self.assertTrue(pop_wav.exists() and pop_wav.stat().st_size > 2000)

            voice_wav = td_path / "voice.wav"
            subprocess.run(
                ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "12.0", "-c:a", "pcm_s16le", str(voice_wav)],
                capture_output=True, check=True,
            )
            mixed = td_path / "short_mix.m4a"
            mix_nature_voice_soundscape(
                master_voice=voice_wav,
                duration_sec=12.0,
                out_audio=mixed,
                config=cfg,
                preset="dawn_breeze",
                sfx_cues=[(0.82, "pop"), (2.1, "tap"), (4.5, "pop"), (10.1, "flip")],
                arabic_window={"start": 3.5, "end": 7.2},
                is_short=True,
            )
            self.assertTrue(mixed.exists() and mixed.stat().st_size > 8000)

            item = HIGH_SEARCH_LONG_BLUEPRINTS[0]
            meta = {"topic": item["topic"], "angle": item["angle"], "pillar": "minute_wisdom_dua", "dalil": item["dalil"]}
            acts = resolve_story_acts(meta, [])
            dalil_p = ive._resolve_dalil_payload(meta, [])
            scenes = [
                {"idx": 0, "start": 0.0, "end": 4.2, "headline": acts["frame0_headline"]},
                {"idx": 1, "start": 8.6, "end": 13.0, "headline": dalil_p["citation"]},
                {"idx": 2, "start": 13.0, "end": 18.2, "headline": "Full Arabic Prayer Below"},
                {"idx": 3, "start": 18.2, "end": 21.4, "headline": "Loop Bridge"},
            ]
            caps = [
                {"start": 0.25, "end": 3.8, "words": [{"w": "Chest", "s": 0.25, "e": 0.8}, {"w": "feels", "s": 0.85, "e": 1.4}, {"w": "tight?", "s": 1.45, "e": 2.2}]},
                {"start": 13.1, "end": 17.8, "words": [{"w": "Full", "s": 13.1, "e": 13.5}, {"w": "first", "s": 13.55, "e": 14.1}, {"w": "comment.", "s": 14.15, "e": 14.9}]},
            ]
            pdir = td_path / "hf_v26_loop_short"
            idx_p = build_hyperframes_project(
                project_dir=pdir,
                mode="islamic_nature_transform",
                width=1080,
                height=1920,
                total_dur=21.4,
                dalil=dalil_p,
                story_acts=acts,
                arabic_window={"start": 4.2, "end": 8.6},
                scenes=scenes,
                captions=caps,
            )
            h_txt = idx_p.read_text(encoding="utf-8")
            for marker in ('id="v26LoopStage"', 'id="v26LoopPill"', 'id="firstCommentClip"', 'cap-center', 'cap-lower', 'src="assets/act1.jpg"', 'scale: 1.24, x: -36, y: 18, rotation: -1.3'):
                self.assertIn(marker, h_txt)
            for old_clutter in ('id="v25BeatBar"', 'id="v25Act1PopupStage"', 'id="v25Phase3A"', 'id="dnaCtaStage"', 'id="coverFlashClip"'):
                self.assertNotIn(old_clutter, h_txt)

    def test_v26_viral_sniper_loop_cinema_clean_first_comment_and_1x_daily_recovery(self) -> None:
        import tempfile
        from src import islamic_visual_engine as ive
        from src.config_loader import load_config
        from src.hyperframes_engine import build_hyperframes_project, run_hyperframes_check
        from src.ideation import PILLAR_TOPIC_BANKS, _viral_painkiller_priority_score
        from src.islamic_story_acts import resolve_story_acts
        from src.publisher import _build_watchtime_first_comment
        from src.scriptwriter import _build_viral_sniper_short_title

        cfg = load_config()
        sched = cfg["publishing"]["schedule"]
        self.assertEqual(sched["youtube_shorts_prime_hours_utc"], [12])
        self.assertEqual(sched["us_prime_hours_utc"], [13])
        self.assertTrue(bool(sched["pause_youtube_long"]))

        pain_score = _viral_painkiller_priority_score({"topic": "Overthinking Anxiety at 2 AM Night Prayer", "angle": "Calm panic spirals fast"})
        gen_score = _viral_painkiller_priority_score({"topic": "Daily Sunnah Reminder on Kindness", "angle": "Gentle habit"})
        self.assertGreater(pain_score, gen_score)

        for pid, items in PILLAR_TOPIC_BANKS.items():
            for it in items:
                s_title = _build_viral_sniper_short_title(it["topic"], dalil=it["dalil"])
                self.assertLessEqual(len(s_title), 48, f"Title too long ({len(s_title)}): {s_title}")
                self.assertNotIn("...", s_title)

        words = [{"w": w, "s": i * 0.3, "e": (i + 1) * 0.3} for i, w in enumerate(["Your", "mind", "races", "every", "single", "night", "before", "sleep."])]
        short_caps = ive._group_timed_words_into_captions(words, is_short=True)
        for c in short_caps:
            ws = [w["w"] for w in c["words"]]
            self.assertLessEqual(len(ws), 3)
            self.assertLessEqual(len(" ".join(ws)), 20)

        sample_it = PILLAR_TOPIC_BANKS["hadith_cinematic_story"][0]
        fc_txt = _build_watchtime_first_comment({"meta": {"topic": sample_it["topic"], "pillar": "hadith_cinematic_story", "dalil": sample_it["dalil"], "story_acts": {"after_label": "Pause & Sit Down"}}})
        self.assertIn(sample_it["dalil"]["arabic"], fc_txt)
        self.assertIn("?", fc_txt)
        self.assertNotIn("gmLVyCTy9Uk", fc_txt)

        meta = {"topic": sample_it["topic"], "angle": sample_it["angle"], "pillar": "hadith_cinematic_story", "dalil": sample_it["dalil"]}
        acts = resolve_story_acts(meta, [])
        dalil_p = ive._resolve_dalil_payload(meta, [])
        scenes = [
            {"idx": 0, "start": 0.0, "end": 4.0, "headline": acts["frame0_headline"]},
            {"idx": 1, "start": 8.4, "end": 12.6, "headline": dalil_p["citation"]},
            {"idx": 2, "start": 12.6, "end": 17.5, "headline": "Full Prayer Below"},
            {"idx": 3, "start": 17.5, "end": 20.6, "headline": "Loop Bridge"},
        ]
        caps = [
            {"start": 0.2, "end": 2.4, "words": [{"w": "Pause", "s": 0.2, "e": 0.8}, {"w": "right", "s": 0.85, "e": 1.3}, {"w": "now.", "s": 1.35, "e": 2.2}]},
            {"start": 12.7, "end": 16.0, "words": [{"w": "First", "s": 12.7, "e": 13.4}, {"w": "comment.", "s": 13.45, "e": 14.5}]},
        ]
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            pdir = Path(td) / "v26_cinema_check"
            build_hyperframes_project(
                project_dir=pdir,
                mode="islamic_cinematic_metaphor",
                width=1080,
                height=1920,
                total_dur=20.6,
                dalil=dalil_p,
                story_acts=acts,
                arabic_window={"start": 4.0, "end": 8.4},
                scenes=scenes,
                captions=caps,
            )
            qa = run_hyperframes_check(pdir, timeout_sec=120)
            self.assertTrue(qa.get("ok"), f"Studio v26 QA failed: {qa}")
            self.assertEqual(qa.get("error_count"), 0)


if __name__ == "__main__":
    unittest.main()
