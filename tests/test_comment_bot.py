"""Unit tests for the multi-platform human-style Comment Auto-Reply Bot."""

from __future__ import annotations

import os
import unittest
from pathlib import Path
import json
import tempfile
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from src.comment_bot import (
    _reply_matches_language,
    _sanitize_human_reply,
    detect_ab_vote,
    detect_comment_language,
    generate_human_reply,
    is_spam_comment,
    process_pending_shorts_long_bridges,
)


class CommentBotTest(unittest.TestCase):
    def test_spam_detection(self) -> None:
        self.assertTrue(is_spam_comment("Check out https://scam.link for free crypto"))
        self.assertTrue(is_spam_comment("slot gacor hari ini bro"))
        self.assertTrue(is_spam_comment("   "))
        self.assertFalse(is_spam_comment("gw pilih B sih wkwk"))
        self.assertFalse(is_spam_comment("bro definitely A fr"))

    def test_ab_vote_detection(self) -> None:
        self.assertEqual(detect_ab_vote("A"), "A")
        self.assertEqual(detect_ab_vote("[B]!!"), "B")
        self.assertEqual(detect_ab_vote("gw pilih B sih bang wkwk"), "B")
        self.assertEqual(detect_ab_vote("definitely A all day"), "A")
        self.assertIsNone(detect_ab_vote("both A and B are hard"))
        self.assertIsNone(detect_ab_vote("keren banget animasinya!"))

    def test_sanitize_strips_ai_cliches_and_hashtags(self) -> None:
        raw = '"Great question! That is awesome — keep going #HabitSains #Focus"'
        clean = _sanitize_human_reply(raw)
        self.assertFalse(clean.lower().startswith("great question"))
        self.assertNotIn("#", clean)
        self.assertNotIn("—", clean)

    def test_mirror_vibe_fallbacks(self) -> None:
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=False):
            r_slang = generate_human_reply("gw pilih B sih bang wkwk", "The 7 AM Trap", "Instagram", {}, vote="B")
            self.assertTrue(any(w in r_slang.lower() for w in ("bang", "wkwk", "part 2", "sih")))

            r_formal = generate_human_reply("Terima kasih infonya kak, sangat bermanfaat", "Focus Science", "YouTube", {}, vote=None)
            self.assertIn("kak", r_formal.lower())

            r_en = generate_human_reply("bro definitely A fr", "The 7 AM Trap", "YouTube", {}, vote="A")
            self.assertEqual(detect_comment_language("bro definitely A fr"), ("en", "English"))
            self.assertEqual(detect_comment_language("haha this is so relatable!"), ("en", "English"))
            self.assertTrue(_reply_matches_language(r_en, "en"))
            self.assertTrue(any(k in r_en.lower() for k in ("part 2", "what happens next")))
            self.assertNotIn("wkwk", r_en.lower())
            self.assertNotIn("bang", r_en.lower())
            self.assertNotIn("great question", r_en.lower())

    def test_multilingual_exact_language_matching_and_guard(self) -> None:
        cases = [
            ("Love this calm habit reminder, haha so relatable!", "en"),
            ("Assalamualaikum brother, JazakAllah khair for this!", "en"),
            ("wkwk gw paling sering kebangun subuh kesiangan nih bang", "id"),
            ("Terima kasih perkongsian yang sangat membantu awak", "ms"),
            ("جزاك الله خيرا، مقطع يريح القلب والله", "ar"),
            ("¡Muchas gracias! Qué excelente consejo para la mente", "es"),
            ("Merci beaucoup pour ce rappel plein de paix !", "fr"),
            ("Çok güzel video, teşekkür ederim kardeşim", "tr"),
            ("Danke schön, sehr hilfreich und beruhigend!", "de"),
            ("Muito obrigado por este vídeo incrível!", "pt"),
            ("Bohat zabardast video hai bhai, shukriya!", "ur"),
            ("بہت خوب بھائی، اللہ آپ کو خوش رکھے", "ur"),
        ]
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}, clear=False):
            for text, expected_code in cases:
                code, _ = detect_comment_language(text)
                self.assertEqual(code, expected_code, f"Wrong language for '{text}': got {code}")
                reply = generate_human_reply(text, "Prophetic Calm", "YouTube", {}, vote=None)
                self.assertTrue(_reply_matches_language(reply, expected_code), f"Reply failed guard for {expected_code}: {reply}")

        # Verify wrong-language Gemini hallucination is rejected cleanly and replaced with exact language fallback
        self.assertFalse(_reply_matches_language("wkwk mantap banget bang!", "en"))
        self.assertFalse(_reply_matches_language("Thank you my friend!", "ar"))
        self.assertTrue(_reply_matches_language("smart call fr, see you in part 2!", "en"))

    def test_pending_shorts_long_bridge_posts_only_after_publish_at(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "output").mkdir(parents=True, exist_ok=True)
            bridge_file = root / "output" / "shorts_long_bridge.json"
            bridge_file.write_text(
                json.dumps([
                    {
                        "short_video_id": "sh_ready",
                        "long_video_id": "lg_1",
                        "long_title": "Deep Dive",
                        "publish_at": "2026-12-07T12:00:00Z",
                        "comment_text": "Watch full 8-min video -> https://youtu.be/lg_1",
                        "posted": False,
                    },
                    {
                        "short_video_id": "sh_future",
                        "long_video_id": "lg_1",
                        "long_title": "Deep Dive",
                        "publish_at": "2026-12-08T12:00:00Z",
                        "comment_text": "Watch full 8-min video -> https://youtu.be/lg_1",
                        "posted": False,
                    },
                ]),
                encoding="utf-8",
            )
            mock_svc = MagicMock()
            mock_svc.commentThreads.return_value.insert.return_value.execute.return_value = {"id": "cmt_bridge_1"}
            now = datetime(2026, 12, 7, 13, 0, 0, tzinfo=timezone.utc)

            posted = process_pending_shorts_long_bridges(root, youtube_service=mock_svc, now_utc=now)
            self.assertEqual(len(posted), 1)
            self.assertEqual(posted[0]["short_video_id"], "sh_ready")
            self.assertEqual(mock_svc.commentThreads.return_value.insert.call_count, 1)

            saved = json.loads(bridge_file.read_text(encoding="utf-8"))
            self.assertTrue(saved[0]["posted"])
            self.assertFalse(saved[1]["posted"])


if __name__ == "__main__":
    unittest.main()
