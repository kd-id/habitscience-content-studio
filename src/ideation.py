from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config_loader import slugify


DEFAULT_CONTENT_PILLARS: list[dict[str, str]] = [
    {
        "id": "minute_wisdom_dua",
        "label": "Minute Wisdom & Healing Duas",
        "description": "Symbolic nature-transformation stories (fire/stress to rain to blooming meadow) unpacking healing Prophetic Duas & calm emotional resets.",
    },
    {
        "id": "prophetic_habits",
        "label": "Prophetic Habits & Daily Sunnah",
        "description": "Daily Prophetic routines (Qailulah nap, Istiqamah, early sleep, morning Dua, Prophetic focus minimalism) over 5-prayer sky & mosque water reflections.",
    },
    {
        "id": "quran_mental_peace",
        "label": "Qur'an Wisdom & Mental Peace",
        "description": "Contemplative obsidian & 24k gold sunburst visualizer with uncut Syaikh Mishary Alafasy tilawah & word-by-word Arabic/English karaoke.",
    },
    {
        "id": "sunnah_particle_map",
        "label": "Sunnah & Brain Science Map",
        "description": "Cosmic morphing particle constellations unpacking structured Prophetic frameworks (Al-Kahfi 4 trials, 1/3 rule, guarding speech, inner change).",
    },
    {
        "id": "hadith_cinematic_story",
        "label": "Reflective Hadith & Qur'an Metaphors",
        "description": "Atmospheric scene-by-scene cinematic visual metaphors (needle in the ocean, twilight plains, warm sunset clouds) with crisp centered storytelling subtitles.",
    },
    {
        "id": "islamic_science_qa_pov",
        "label": "Islamic Science Q&A (3D POV)",
        "description": "Interactive 3D Cel-Shaded First-Person POV Q&A dialogue answering curious Islamic Science & Sunnah questions (Fajr circadian clock, 14h fasting brain renewal, Sujood stress reset, Dhikr calm, cool-water Wudu) with verified Qur'an/Hadith wisdom + everyday brain science.",
    },
]

# 30 human-verified authentic Qur'an & Sahih Hadith topics split cleanly across all 6 locked Format Packages (5 each).
# Every entry carries verified Arabic script with harakat, transliteration, accurate translation, and exact source citation.
PILLAR_TOPIC_BANKS: dict[str, list[dict[str, Any]]] = {
    "minute_wisdom_dua": [
        {
            "topic": "The Prophetic Dua Against Worry, Overthinking, and Feeling Stuck",
            "angle": "Why the Prophet paired worry and grief right beside helplessness and laziness—and how naming them frees your mind",
            "hook": "Ever feel too heavy to start even one simple task? The Prophet taught a short Dua that names the exact four mental weights.",
            "keywords": ["dua", "anxiety", "laziness", "overthinking", "prophetic wisdom"],
            "dalil": {
                "arabic": "اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنَ الْهَمِّ وَالْحَزَنِ وَالْعَجْزِ وَالْكَسَلِ",
                "transliteration": "Allahumma inni a'udhu bika minal-hammi wal-hazan, wal-'ajzi wal-kasal",
                "translation": "O Allah, I seek refuge in You from worry and grief, and from helplessness and laziness.",
                "citation": "SAHIH AL-BUKHARI 6369",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "6369",
                "visual_theme": "nature_transform",
            },
        },
        {
            "topic": "Why the Prophet Told Angry People to Sit Down Right Away (Body-Brain Reset)",
            "angle": "How shifting your physical posture instantly interrupts an anger surge before you say something you regret",
            "hook": "Next time anger spikes inside your chest, don't argue—just sit down. Here is why that Prophetic command cools your brain fast.",
            "keywords": ["anger control", "sunnah", "brain science", "calm", "hadith"],
            "dalil": {
                "arabic": "إِذَا غَضِبَ أَحَدُكُمْ وَهُوَ قَائِمٌ فَلْيَجْلِسْ",
                "transliteration": "Idha ghadiba ahadukum wa huwa qa'imun fal-yajlis",
                "translation": "When one of you becomes angry while standing, let him sit down.",
                "citation": "SUNAN ABI DAWUD 4782",
                "surah_or_book_ar": "سنن أبي داود",
                "badge_num": "4782",
                "visual_theme": "nature_transform",
            },
        },
        {
            "topic": "Why Perfectionism Kills Good Habits—and the Sunnah of Choosing Ease",
            "angle": "How lowering friction and welcoming gentle progress keeps your heart and mind steady for life",
            "hook": "Making your daily routine harsh and extreme isn't discipline—it is the fastest way to quit. Look at the Prophetic balance.",
            "keywords": ["ease", "perfectionism", "sunnah", "habits", "burnout"],
            "dalil": {
                "arabic": "يَسِّرُوا وَلَا تُعَسِّرُوا وَبَشِّرُوا وَلَا تُنَفِّرُوا",
                "transliteration": "Yassiru wa la tu'assiru, wa bashshiru wa la tunaffiru",
                "translation": "Make things easy and do not make them difficult; give glad tidings and do not drive people away.",
                "citation": "SAHIH AL-BUKHARI 69",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "69",
                "visual_theme": "nature_transform",
            },
        },
        {
            "topic": "Why the Prophet Drank Water in 3 Calm Sips (Mindful Hydration Science)",
            "angle": "How pausing to breathe three times while drinking calms your nervous system and resets rushing habits",
            "hook": "Even the way you drink a glass of water can train your mind to slow down—here is the quiet three-sip Sunnah.",
            "keywords": ["drinking water", "sunnah", "mindfulness", "calm", "daily habit"],
            "dalil": {
                "arabic": "كَانَ يَتَنَفَّسُ فِي الشَّرَابِ ثَلَاثًا وَيَقُولُ إِنَّهُ أَرْوَى وَأَبْرَأُ وَأَمْرَأُ",
                "transliteration": "Kana yatanaffasu fish-sharabi thalathan, wa yaqulu: innahu arwa wa abra'u wa amra'",
                "translation": "He would pause and breathe three times while drinking, saying it is more quenching, healthier, and more wholesome.",
                "citation": "SAHIH MUSLIM 2028",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "2028",
                "visual_theme": "nature_transform",
            },
        },
        {
            "topic": "Why One Genuine Smile Is Charity—and Calms Two Nervous Systems at Once",
            "angle": "The neuroscience of warm facial cues and why the Prophet elevated a simple smile to daily charity",
            "hook": "The easiest daily charity costs zero money, takes one second, and instantly lowers tension in both your brain and someone else's.",
            "keywords": ["smile", "charity", "sunnah", "kindness", "mental peace"],
            "dalil": {
                "arabic": "تَبَسُّمُكَ فِي وَجْهِ أَخِيكَ لَكَ صَدَقَةٌ",
                "transliteration": "Tabassumuka fi wajhi akhika laka sadaqah",
                "translation": "Your smiling in the face of your brother is charity for you.",
                "citation": "JAMI' AT-TIRMIDHI 1956",
                "surah_or_book_ar": "جامع الترمذي",
                "badge_num": "1956",
                "visual_theme": "nature_transform",
            },
        },
        {
            "topic": "Rajab Is Here: Why Allah Made 4 Sacred Months a Mental & Spiritual Pause",
            "season": "rajab",
            "angle": "How Allah marked four sacred months so busy hearts could slow down and heal",
            "hook": "Hey friend, Rajab is almost here—ready for Allah's built-in quiet pause?",
            "keywords": ["rajab", "sacred months", "quran 9:36", "spiritual reset", "calm"],
            "dalil": {
                "arabic": "مِنْهَا أَرْبَعَةٌ حُرُمٌ ۚ ذَٰلِكَ الدِّينُ الْقَيِّمُ ۚ فَلَا تَظْلِمُوا فِيهِنَّ أَنفُسَكُمْ",
                "transliteration": "Minha arba'atun hurum, dhalikad-dinul-qayyim, fala tazlimu fihinna anfusakum",
                "translation": "Four of them are sacred. That is the right religion, so do not wrong yourselves during them.",
                "citation": "QUR'AN 9:36",
                "surah_or_book_ar": "سورة التوبة",
                "badge_num": "9:36",
                "is_excerpt": True,
                "visual_theme": "nature_transform",
            },
        },
        {
            "topic": "The Dua Prophet Yunus Whispered in Total Darkness (Surah Al-Anbiya 21:87)",
            "angle": "How owning our mistakes before Allah turns deep helplessness into calm relief",
            "hook": "Feel trapped with nowhere to turn? Remember the short Dua from the dark sea.",
            "keywords": ["dua yunus", "la ilaha illa anta", "anxiety relief", "quran 21:87", "hope"],
            "dalil": {
                "arabic": "لَا إِلَٰهَ إِلَّا أَنتَ سُبْحَانَكَ إِنِّي كُنتُ مِنَ الظَّالِمِينَ",
                "transliteration": "La ilaha illa Anta subhanaka inni kuntu minaz-zalimin",
                "translation": "There is no deity except You; exalted are You. Indeed, I have been of the wrongdoers.",
                "citation": "QUR'AN 21:87",
                "surah_or_book_ar": "سورة الأنبياء",
                "badge_num": "21:87",
                "is_excerpt": True,
                "visual_theme": "nature_transform",
            },
        },
        {
            "topic": "Why Gentleness (Rifq) Heals Faster Than Harsh Self-Criticism (Sahih Muslim 2594)",
            "angle": "Why kindness toward yourself and others builds lasting change faster than shame",
            "hook": "Be honest—do you talk to yourself harsher than anyone else would?",
            "keywords": ["rifq", "gentleness", "self compassion", "sahih muslim", "peace"],
            "dalil": {
                "arabic": "إِنَّ الرِّفْقَ لَا يَكُونُ فِي شَيْءٍ إِلَّا زَانَهُ، وَلَا يُنْزَعُ مِنْ شَيْءٍ إِلَّا شَانَهُ",
                "transliteration": "Innar-rifqa la yakunu fi shay'in illa zanah, wa la yunza'u min shay'in illa shanah",
                "translation": "Gentleness is not placed in anything except that it adorns it, nor removed except that it flaws it.",
                "citation": "SAHIH MUSLIM 2594",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "2594",
                "visual_theme": "nature_transform",
            },
        },
    ],
    "prophetic_habits": [
        {
            "topic": "Why Small Daily Habits Beat Big Bursts of Motivation (Sunnah of Istiqamah)",
            "angle": "How the Prophetic rule of small steady deeds aligns with how your brain actually builds lasting habits",
            "hook": "Ever feel fired up on Monday—then completely burned out by Thursday? The Prophet taught a much wiser rhythm.",
            "keywords": ["sunnah", "istiqamah", "prophetic habits", "consistency", "brain science"],
            "dalil": {
                "arabic": "أَحَبُّ الْأَعْمَالِ إِلَى اللَّهِ أَدْوَمُهَا وَإِنْ قَلَّ",
                "transliteration": "Ahabbul a'mali ilallahi adwamuha wa in qall",
                "translation": "The most beloved deeds to Allah are the most consistent, even if they are small.",
                "citation": "SAHIH AL-BUKHARI 6464",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "6464",
                "visual_theme": "prayer_sky",
            },
        },
        {
            "topic": "Leaving What Doesn't Concern You: The Original Prophetic Focus Rule",
            "angle": "How protecting your attention from pointless drama and noise is a sign of mature faith and deep mental clarity",
            "hook": "Half of your daily exhaustion comes from carrying arguments and news that were never yours to hold.",
            "keywords": ["minimalism", "focus", "sunnah", "mental clarity", "peace"],
            "dalil": {
                "arabic": "مِنْ حُسْنِ إِسْلَامِ الْمَرْءِ تَرْكُهُ مَا لَا يَعْنِيهِ",
                "transliteration": "Min husni islamil-mar'i tarkuhu ma la ya'nih",
                "translation": "Part of the perfection of a person's Islam is leaving that which does not concern him.",
                "citation": "JAMI' AT-TIRMIDHI 2317",
                "surah_or_book_ar": "جامع الترمذي",
                "badge_num": "2317",
                "visual_theme": "prayer_sky",
            },
        },
        {
            "topic": "Qailulah: Why a 20-Minute Prophetic Midday Rest Recharges Your Brain",
            "angle": "The forgotten Sunnah of brief midday rest and why modern sleep science calls it the ultimate afternoon reset",
            "hook": "Hit a heavy wall every afternoon at 2 PM? Long before modern sleep labs, the Sunnah gave us the 20-minute Qailulah reset.",
            "keywords": ["qailulah", "power nap", "sunnah", "afternoon focus", "rest"],
            "dalil": {
                "arabic": "قِيلُوا فَإِنَّ الشَّيَاطِينَ لَا تَقِيلُ",
                "transliteration": "Qilu fa-innash-shayatina la taqil",
                "translation": "Take a brief midday rest, for the devils do not rest at midday.",
                "citation": "SAHIH AL-JAMI' 4431",
                "surah_or_book_ar": "صحيح الجامع",
                "badge_num": "4431",
                "visual_theme": "prayer_sky",
            },
        },
        {
            "topic": "Why Sleeping Early After Isha Heals Your Mind Deeper Than Late Nights",
            "angle": "How honoring night as a peaceful covering restores emotional calm and sharp morning energy",
            "hook": "Staying up scrolling after midnight feels like free time—until it quietly steals tomorrow's peace and clarity.",
            "keywords": ["sleep", "isha", "night routine", "quran", "recovery"],
            "dalil": {
                "arabic": "وَجَعَلْنَا نَوْمَكُمْ سُبَاتًا ۝ وَجَعَلْنَا اللَّيْلَ لِبَاسًا",
                "transliteration": "Wa ja'alna nawmakum subata, wa ja'alnal-layla libasa",
                "translation": "And We made your sleep a means for rest, and made the night a covering.",
                "citation": "QUR'AN 78:9-10",
                "surah_or_book_ar": "سورة النبأ",
                "badge_num": "78:9",
                "visual_theme": "prayer_sky",
            },
        },
        {
            "topic": "The 10-Second Morning Dua That Programs Your Brain for Meaningful Work",
            "angle": "How asking for beneficial knowledge, pure provision, and accepted deeds filters out daily noise",
            "hook": "Most people start the day checking someone else's chaos. Imagine starting with three quiet words that align your entire day.",
            "keywords": ["morning dua", "prophetic habit", "focus", "intention", "sunnah"],
            "dalil": {
                "arabic": "اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا وَرِزْقًا طَيِّبًا وَعَمَلًا مُتَقَبَّلًا",
                "transliteration": "Allahumma inni as'aluka 'ilman nafi'a, wa rizqan tayyiba, wa 'amalan mutaqabbala",
                "translation": "O Allah, I ask You for beneficial knowledge, pure provision, and accepted deeds.",
                "citation": "SUNAN IBN MAJAH 925",
                "surah_or_book_ar": "سنن ابن ماجه",
                "badge_num": "925",
                "visual_theme": "prayer_sky",
            },
        },
        {
            "topic": "Welcome Rajab: How to Plant Calm Habits 60 Days Before Ramadan",
            "season": "rajab",
            "angle": "Why starting gentle daily habits in Rajab prepares your mind naturally for Ramadan",
            "hook": "Want a calmer Ramadan? Start planting small peaceful habits right here in Rajab.",
            "keywords": ["rajab", "pre ramadan", "sahih bukhari 3197", "prophetic habits", "consistency"],
            "dalil": {
                "arabic": "السَّنَةُ اثْنَا عَشَرَ شَهْرًا، مِنْهَا أَرْبَعَةٌ حُرُمٌ، وَرَجَبُ مُضَرَ الَّذِي بَيْنَ جُمَادَى وَشَعْبَانَ",
                "transliteration": "As-sanatu ithna 'ashara shahra, minha arba'atun hurum, wa Rajabu Mudaralladhi bayna Jumada wa Sha'ban",
                "translation": "Twelve months form the year, four of them sacred, with Rajab standing between Jumada and Sha'ban.",
                "citation": "SAHIH AL-BUKHARI 3197",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "3197",
                "visual_theme": "prayer_sky",
            },
        },
        {
            "topic": "Why the Prophet Cherished Sha'ban Between Rajab and Ramadan (Nasa'i 2357)",
            "season": "shaban",
            "angle": "How quiet steady practice while everyone else forgets turns hidden days into peaceful strength",
            "hook": "Most people skip straight past Sha'ban—here's why the Prophet cherished it deeply.",
            "keywords": ["shaban", "rajab ramadan", "sunan nasai 2357", "fasting", "sunnah"],
            "dalil": {
                "arabic": "ذَٰلِكَ شَهْرٌ يَغْفُلُ النَّاسُ عَنْهُ بَيْنَ رَجَبٍ وَرَمَضَانَ",
                "transliteration": "Dhalika shahrun yaghfulun-nasu 'anhu bayna Rajaba wa Ramadan",
                "translation": "That is a month people overlook between Rajab and Ramadan, when deeds are raised to the Lord.",
                "citation": "SUNAN AN-NASA'I 2357",
                "surah_or_book_ar": "سنن النسائي",
                "badge_num": "2357",
                "visual_theme": "prayer_sky",
            },
        },
        {
            "topic": "Two Blessings Almost Everyone Wastes Without Noticing (Sahih Al-Bukhari 6412)",
            "angle": "Why health and spare quiet hours slip away until we guard them.",
            "hook": "We chase wealth nonstop, yet two priceless gifts slip quietly past us.",
            "keywords": ["health", "free time", "time management", "sahih bukhari 6412", "sunnah"],
            "dalil": {
                "arabic": "نِعْمَتَانِ مَغْبُونٌ فِيهِمَا كَثِيرٌ مِنَ النَّاسِ، الصِّحَّةُ وَالْفَرَاغُ",
                "transliteration": "Ni'matani maghbunun fihima kathirun minan-nas, as-sihhatu wal-faragh",
                "translation": "Two blessings often deceive people into losing out: good health and free time.",
                "citation": "SAHIH AL-BUKHARI 6412",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "6412",
                "visual_theme": "prayer_sky",
            },
        },
    ],
    "sunnah_paper_story": [
        {
            "topic": "Why Friday (Jumu'ah) Is Designed as Your Weekly Spiritual and Mental Reset",
            "angle": "How stepping away from the grind for reflection, Salawat, and community refreshes your heart and focus",
            "hook": "Every seven days, you are invited to pause the noise, wash away the week's heaviness, and renew your heart on the best day of the week.",
            "keywords": ["friday", "jumuah", "sunnah", "weekly reset", "peace"],
            "dalil": {
                "arabic": "خَيْرُ يَوْمٍ طَلَعَتْ عَلَيْهِ الشَّمْسُ يَوْمُ الْجُمُعَةِ",
                "transliteration": "Khayru yawmin tala'at 'alayhish-shamsu yawmul-Jumu'ah",
                "translation": "The best day on which the sun has risen is Friday.",
                "citation": "SAHIH MUSLIM 854",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "JUMU'AH",
            },
        },
        {
            "topic": "Niyyah: The 3-Second Prophetic Pause That Breaks Autopilot Living",
            "angle": "How setting a pure intention before you work turns ordinary effort into focused worship and deep purpose",
            "hook": "Do you ever finish a busy day and wonder where the hours went? A three-second pause called Niyyah changes everything.",
            "keywords": ["niyyah", "intention", "hadith", "focus", "purpose"],
            "dalil": {
                "arabic": "إِنَّمَا الْأَعْمَالُ بِالنِّيَّاتِ",
                "transliteration": "Innamal-a'malu bin-niyyat",
                "translation": "Actions are judged only by their intentions.",
                "citation": "SAHIH AL-BUKHARI 1",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "NIYYAH",
            },
        },
        {
            "topic": "Why One Genuine Smile Is Charity—and Calms Two Nervous Systems at Once",
            "angle": "How the Sunnah of warmth and smiling eases hidden tension and lifts both your mood and others'",
            "hook": "Charity doesn't always require money. A single sincere smile softens stress in your own brain and in the person across from you.",
            "keywords": ["smiling", "sunnah", "charity", "kindness", "brain science"],
            "dalil": {
                "arabic": "تَبَسُّمُكَ فِي وَجْهِ أَخِيكَ لَكَ صَدَقَةٌ",
                "transliteration": "Tabassumuka fi wajhi akhika laka sadaqah",
                "translation": "Your smile in the face of your brother is an act of charity.",
                "citation": "JAMI' AT-TIRMIDHI 1956",
                "surah_or_book_ar": "جامع الترمذي",
                "badge_num": "SADAQAH",
            },
        },
        {
            "topic": "Monday and Thursday Fasting: What Gentle Fasting Does to Your Mental Clarity",
            "angle": "How the Prophetic twice-weekly fasting rhythm steadies energy, trains self-control, and clears mental fog",
            "hook": "Why do so many people feel sharper and calmer on fasting days? Look at the centuries-old Monday and Thursday Sunnah.",
            "keywords": ["monday thursday fasting", "sunnah fasting", "mental clarity", "self control", "science"],
            "dalil": {
                "arabic": "تُعْرَضُ الْأَعْمَالُ يَوْمَ الِاثْنَيْنِ وَالْخَمِيسِ فَأُحِبُّ أَنْ يُعْرَضَ عَمَلِي وَأَنَا صَائِمٌ",
                "transliteration": "Tu'radul-a'malu yawmal-ithnayni wal-khamis, fa-uhibbu an yu'rada 'amali wa ana sa'im",
                "translation": "Deeds are presented on Mondays and Thursdays, and I love for my deeds to be presented while I am fasting.",
                "citation": "JAMI' AT-TIRMIDHI 747",
                "surah_or_book_ar": "جامع الترمذي",
                "badge_num": "MON & THU",
            },
        },
        {
            "topic": "Leaving What Doesn't Concern You: The Original Prophetic Focus Rule",
            "angle": "How dropping internet drama and pointless distractions frees up hours of peaceful clarity",
            "hook": "Most stress today comes from problems that don't even belong to your life. This short Hadith is the ultimate minimalist focus rule.",
            "keywords": ["minimalism", "focus", "distraction", "hadith", "peace of mind"],
            "dalil": {
                "arabic": "مِنْ حُسْنِ إِسْلَامِ الْمَرْءِ تَرْكُهُ مَا لَا يَعْنِيهِ",
                "transliteration": "Min husni islamil-mar'i tarkuhu ma la ya'nih",
                "translation": "Part of the perfection of a person's Islam is leaving alone that which does not concern him.",
                "citation": "JAMI' AT-TIRMIDHI 2317",
                "surah_or_book_ar": "جامع الترمذي",
                "badge_num": "FOCUS",
            },
        },
    ],
    "quran_mental_peace": [
        {
            "topic": "Why Your Mind Stays Restless Until It Remembers Allah (Surah Ar-Ra'd 13:28)",
            "angle": "How quiet rhythmic Dhikr settles racing thoughts and lowers your brain's nonstop stress loop",
            "hook": "You can turn off every notification and still feel loud inside. Surah Ar-Ra'd points directly to what actually quiets the heart.",
            "keywords": ["surah ar rad", "dhikr", "mental peace", "quran", "calm mind"],
            "dalil": {
                "arabic": "الَّذِينَ آمَنُوا وَتَطْمَئِنُّ قُلُوبُهُم بِذِكْرِ اللَّهِ ۗ أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ",
                "transliteration": "Alladhina amanu wa tatma'innu qulubuhum bi-dhikrillahi; ala bi-dhikrillahi tatma'innul-qulub",
                "translation": "Those who believe and whose hearts find rest in the remembrance of Allah — verily, in the remembrance of Allah do hearts find rest.",
                "citation": "QUR'AN 13:28",
                "surah_or_book_ar": "سورة الرعد",
                "badge_num": "28",
                "visual_theme": "gold_obsidian",
            },
        },
        {
            "topic": "Why the Qur'an Says Relief Comes WITH Hardship, Not Just After (94:5-6)",
            "angle": "A tiny word in Surah Ash-Sharh that shifts a panicked brain into calm, hopeful clarity",
            "hook": "Read Surah Ash-Sharh slowly: it does not say ease comes only after hardship—it says ease is already WITH hardship.",
            "keywords": ["surah ash sharh", "hardship", "ease", "hope", "quran peace"],
            "dalil": {
                "arabic": "فَإِنَّ مَعَ الْعُسْرِ يُسْرًا ۝ إِنَّ مَعَ الْعُسْرِ يُسْرًا",
                "transliteration": "Fa-inna ma'al-'usri yusra, inna ma'al-'usri yusra",
                "translation": "For indeed, with hardship comes ease. Indeed, with hardship comes ease.",
                "citation": "QUR'AN 94:5-6",
                "surah_or_book_ar": "سورة الشرح",
                "badge_num": "94:5",
                "visual_theme": "gold_obsidian",
            },
        },
        {
            "topic": "The Science of Shukr: How Gratitude Rewires a Stressed Brain (Surah Ibrahim 14:7)",
            "angle": "Why authentic gratitude interrupts worry loops and trains your attention to notice hidden blessings",
            "hook": "Your brain is wired to hunt for what is missing—until one daily habit from Surah Ibrahim flips the entire switch.",
            "keywords": ["shukr", "gratitude", "surah ibrahim", "brain science", "happiness"],
            "dalil": {
                "arabic": "وَإِذْ تَأَذَّنَ رَبُّكُمْ لَئِن شَكَرْتُمْ لَأَزِيدَنَّكُمْ ۖ وَلَئِن كَفَرْتُمْ إِنَّ عَذَابِي لَشَدِيدٌ",
                "transliteration": "Wa idh ta'adhdhana Rabbukum la'in shakartum la'azidannakum; wa la'in kafartum inna 'adhabi lashadid",
                "translation": "And when your Lord proclaimed: If you are grateful, I will surely increase you; and if you deny, indeed My punishment is severe.",
                "citation": "QUR'AN 14:7",
                "surah_or_book_ar": "سورة إبراهيم",
                "badge_num": "14:7",
                "visual_theme": "gold_obsidian",
            },
        },
        {
            "topic": "How Five Brief Prayer Pauses Reset Daily Stress Before Burnout Hits (2:153)",
            "angle": "Why stepping away five times a day for Sabr and Salah interrupts stress hormones naturally",
            "hook": "What if burnout happens because you never step off the treadmill all day? Look at the built-in rhythm of Salah and patience.",
            "keywords": ["sabr", "salah", "burnout", "stress reset", "quran"],
            "dalil": {
                "arabic": "يَـٰٓأَيُّهَا الَّذِينَ آمَنُوا اسْتَعِينُوا بِالصَّبْرِ وَالصَّلَاةِ ۚ إِنَّ اللَّهَ مَعَ الصَّابِرِينَ",
                "transliteration": "Ya ayyuhalladhina amanusta'inu bis-sabri was-salah; innallaha ma'as-sabirin",
                "translation": "O you who believe, seek help through patience and prayer. Indeed, Allah is with the patient.",
                "citation": "QUR'AN 2:153",
                "surah_or_book_ar": "سورة البقرة",
                "badge_num": "2:153",
                "visual_theme": "gold_obsidian",
            },
        },
        {
            "topic": "Why Not a Single Tiny Good Step Is Ever Wasted (Surah Az-Zalzalah 99:7)",
            "angle": "How honoring even an atom's weight of daily effort builds unstoppable quiet confidence",
            "hook": "Think one small good deed or five quiet minutes doesn't matter? The Qur'an promises not even an atom's weight is ever lost.",
            "keywords": ["small deeds", "consistency", "quran", "habit science", "hope"],
            "dalil": {
                "arabic": "فَمَن يَعْمَلْ مِثْقَالَ ذَرَّةٍ خَيْرًا يَرَهُ",
                "transliteration": "Fa-man ya'mal mithqala dharratin khayran yarah",
                "translation": "So whoever does an atom's weight of good will see it.",
                "citation": "QUR'AN 99:7",
                "surah_or_book_ar": "سورة الزلزلة",
                "badge_num": "99:7",
                "visual_theme": "gold_obsidian",
            },
        },
        {
            "topic": "The Night Journey in Rajab: How Surah Al-Isra 17:1 Comforts a Heavy Heart",
            "season": "rajab",
            "angle": "How Al-Isra comforted a grieving heart and brought the gift of five prayers",
            "hook": "Right after deepest grief, Allah lifted His Prophet—remember Al-Isra this Rajab.",
            "keywords": ["isra miraj", "rajab", "surah al isra", "hope", "salah"],
            "dalil": {
                "arabic": "سُبْحَانَ الَّذِي أَسْرَىٰ بِعَبْدِهِ لَيْلًا مِّنَ الْمَسْجِدِ الْحَرَامِ إِلَى الْمَسْجِدِ الْأَقْصَى",
                "transliteration": "Subhanalladhi asra bi-'abdihi laylan minal-Masjidil-Harami ilal-Masjidil-Aqsa",
                "translation": "Exalted is He who took His servant by night from Al-Masjid Al-Haram to Al-Masjid Al-Aqsa.",
                "citation": "QUR'AN 17:1",
                "surah_or_book_ar": "سورة الإسراء",
                "badge_num": "17:1",
                "is_excerpt": True,
                "visual_theme": "gold_obsidian",
            },
        },
        {
            "topic": "When You Feel Forgotten: The Gentle Comfort of Surah Ad-Duha 93:3",
            "angle": "How Surah Ad-Duha turns quiet loneliness into steady hope that relief is near",
            "hook": "Ever feel quietly forgotten when doors keep closing? Listen gently to Surah Ad-Duha.",
            "keywords": ["surah ad duha", "hope", "loneliness", "quran", "peace"],
            "dalil": {
                "arabic": "مَا وَدَّعَكَ رَبُّكَ وَمَا قَلَىٰ",
                "transliteration": "Ma wadda'aka Rabbuka wa ma qala",
                "translation": "Your Lord has not forsaken you, nor has He grown displeased.",
                "citation": "QUR'AN 93:3",
                "surah_or_book_ar": "سورة الضحى",
                "badge_num": "93:3",
                "visual_theme": "gold_obsidian",
            },
        },
        {
            "topic": "Why Late-Night Quiet (Tahajjud) Calms a Scattered Mind (Muzzammil 73:6)",
            "angle": "Rising calmly in night stillness anchors your scattered thoughts clearly",
            "hook": "Why do ten quiet night minutes settle what busy days can't fix?",
            "keywords": ["tahajjud", "night prayer", "surah muzzammil", "clarity", "quran"],
            "dalil": {
                "arabic": "إِنَّ نَاشِئَةَ اللَّيْلِ هِيَ أَشَدُّ وَطْئًا وَأَقْوَمُ قِيلًا",
                "transliteration": "Inna nashi'atal-layli hiya ashaddu wat'an wa aqwamu qila",
                "translation": "The hours of night touch the heart deeper and steady your words.",
                "citation": "QUR'AN 73:6",
                "surah_or_book_ar": "سورة المزمل",
                "badge_num": "73:6",
                "visual_theme": "gold_obsidian",
            },
        },
    ],
    "sunnah_particle_map": [
        {
            "topic": "Why Reading Surah Al-Kahf Every Friday Guards Your Mind From 4 Modern Traps",
            "angle": "A weekly mental compass against the 4 timeless trials of faith, wealth, pride in knowledge, and power",
            "hook": "Ever wonder why the Prophet encouraged Surah Al-Kahf every single Friday? Its four stories map the exact four traps of modern life.",
            "keywords": ["surah al kahf", "friday sunnah", "four trials", "wisdom", "mindset"],
            "dalil": {
                "arabic": "مَنْ قَرَأَ سُورَةَ الْكَهْفِ فِي يَوْمِ الْجُمُعَةِ أَضَاءَ لَهُ مِنَ النُّورِ مَا بَيْنَ الْجُمُعَتَيْنِ",
                "transliteration": "Man qara'a suratal-Kahfi fi yawmil-Jumu'ati ada'a lahu minan-nuri ma baynal-Jumu'atayn",
                "translation": "Whoever reads Surah Al-Kahf on Friday will have a light shining for him between the two Fridays.",
                "citation": "SAHIH AL-JAMI' 6470",
                "surah_or_book_ar": "صحيح الجامع",
                "badge_num": "6470",
                "particle_shapes": ["crescent_stars", "cave_arch", "balance_scale", "summary_constellation"],
            },
        },
        {
            "topic": "The Prophetic 1/3 Stomach Rule: Why Overeating Causes Instant Brain Fog",
            "angle": "How leaving one-third of your stomach for breath prevents post-lunch crashes and sharpens focus",
            "hook": "Ever feel completely foggy right after a heavy meal? Fourteen hundred years ago, the Prophet gave us the exact 1/3 balance rule.",
            "keywords": ["one third rule", "sunnah eating", "brain fog", "focus", "hadith"],
            "dalil": {
                "arabic": "ثُلُثٌ لِطَعَامِهِ وَثُلُثٌ لِشَرَابِهِ وَثُلُثٌ لِنَفَسِهِ",
                "transliteration": "Thuluthun li-ta'amihi, wa thuluthun li-sharabihi, wa thuluthun li-nafasih",
                "translation": "One third for food, one third for water, and one third for breath.",
                "citation": "JAMI' AT-TIRMIDHI 2380",
                "surah_or_book_ar": "جامع الترمذي",
                "badge_num": "2380",
                "particle_shapes": ["crescent_stars", "balance_scale", "brain_light", "summary_constellation"],
            },
        },
        {
            "topic": "Why Real Life Change Always Starts Inside Your Daily Habits (Ar-Ra'd 13:11)",
            "angle": "How the Qur'anic law of inner change matches modern habit psychology step for step",
            "hook": "Waiting for circumstances to change first keeps you stuck for years. Surah Ar-Ra'd reveals where every real shift starts.",
            "keywords": ["inner change", "habits", "self improvement", "quran", "mindset"],
            "dalil": {
                "arabic": "إِنَّ اللَّهَ لَا يُغَيِّرُ مَا بِقَوْمٍ حَتَّىٰ يُغَيِّرُوا مَا بِأَنفُسِهِمْ",
                "transliteration": "Innallaha la yughayyiru ma bi-qawmin hatta yughayyiru ma bi-anfusihim",
                "translation": "Indeed, Allah will not change the condition of a people until they change what is in themselves.",
                "citation": "QUR'AN 13:11",
                "surah_or_book_ar": "سورة الرعد",
                "badge_num": "13:11",
                "is_excerpt": True,
                "particle_shapes": ["crescent_stars", "brain_light", "sunrise_horizon", "summary_constellation"],
            },
        },
        {
            "topic": "Speak Good or Stay Quiet: Why Guarding Your Words Sharpens Your Mind",
            "angle": "How stepping back from reactive chatter and gossip preserves emotional calm and deep focus",
            "hook": "We talk and comment more than any generation in history—yet feel more drained than ever. Listen to this two-option Prophetic filter.",
            "keywords": ["silence", "speak good", "focus", "sahih bukhari", "mindfulness"],
            "dalil": {
                "arabic": "مَنْ كَانَ يُؤْمِنُ بِاللَّهِ وَالْيَوْمِ الْآخِرِ فَلْيَقُلْ خَيْرًا أَوْ لِيَصْمُتْ",
                "transliteration": "Man kana yu'minu billahi wal-yawmil-akhiri fal-yaqul khayran aw li-yasmut",
                "translation": "Whoever believes in Allah and the Last Day, let him speak good or remain silent.",
                "citation": "SAHIH AL-BUKHARI 6018",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "6018",
                "particle_shapes": ["crescent_stars", "ocean_drop", "brain_light", "summary_constellation"],
            },
        },
        {
            "topic": "The Prophetic Cure for Social Media Comparison Fatigue (Sahih Muslim 2963)",
            "angle": "Why looking at those who have less instead of scrolling highlight reels restores contentment fast",
            "hook": "Five minutes of scrolling someone else's highlight reel can make a good life feel small. The Prophet gave us the exact antidote.",
            "keywords": ["comparison", "contentment", "gratitude", "sahih muslim", "mental health"],
            "dalil": {
                "arabic": "انْظُرُوا إِلَى مَنْ أَسْفَلَ مِنْكُمْ وَلَا تَنْظُرُوا إِلَى مَنْ هُوَ فَوْقَكُمْ",
                "transliteration": "Unzuru ila man asfala minkum wa la tanzuru ila man huwa fawqakum",
                "translation": "Look at those who have less than you, and do not look at those who have more than you.",
                "citation": "SAHIH MUSLIM 2963",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "2963",
                "particle_shapes": ["crescent_stars", "balance_scale", "sunrise_horizon", "summary_constellation"],
            },
        },
        {
            "topic": "The 3-Month Sacred Blueprint: Rajab, Sha'ban, and Ramadan Habit Science",
            "season": "rajab",
            "angle": "Why gradual 90-day spiritual preparation beats last-minute Ramadan burnout every time",
            "hook": "Why wait until the first night of Ramadan to start building calm habits?",
            "keywords": ["rajab", "shaban", "ramadan prep", "taqwa", "habit blueprint"],
            "dalil": {
                "arabic": "وَتَزَوَّدُوا فَإِنَّ خَيْرَ الزَّادِ التَّقْوَىٰ",
                "transliteration": "Wa tazawwadu fa-inna khayraz-zadit-taqwa",
                "translation": "And take provisions for the journey, for indeed the best provision is mindful Taqwa.",
                "citation": "QUR'AN 2:197",
                "surah_or_book_ar": "سورة البقرة",
                "badge_num": "2:197",
                "is_excerpt": True,
                "particle_shapes": ["crescent_stars", "balance_scale", "sunrise_horizon", "summary_constellation"],
            },
        },
        {
            "topic": "Your Body Has a Right Over You: The Sunnah Cure for Burnout (Bukhari 1968)",
            "angle": "How honoring rest, family, and worship in balance cures chronic hustle guilt",
            "hook": "Think burning yourself out proves devotion? The Prophet lovingly corrected that exact mindset.",
            "keywords": ["burnout cure", "balance", "body rights", "sahih bukhari 1968", "sunnah"],
            "dalil": {
                "arabic": "إِنَّ لِرَبِّكَ عَلَيْكَ حَقًّا، وَلِنَفْسِكَ عَلَيْكَ حَقًّا، وَلِأَهْلِكَ عَلَيْكَ حَقًّا، فَأَعْطِ كُلَّ ذِي حَقٍّ حَقَّهُ",
                "transliteration": "Inna li-Rabbika 'alayka haqqa, wa li-nafsika 'alayka haqqa, wa li-ahlika 'alayka haqqa, fa-a'ti kulla dhi haqqin haqqah",
                "translation": "Surely your Lord has a right over you, your soul has a right, and your family has a right—give each its due.",
                "citation": "SAHIH AL-BUKHARI 1968",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "1968",
                "particle_shapes": ["crescent_stars", "balance_scale", "brain_light", "summary_constellation"],
            },
        },
        {
            "topic": "The Believer's Two-Way Mindset: Shukr and Sabr in Every Season (Muslim 2999)",
            "angle": "How pairing gratitude in ease with patience in trials keeps your mind balanced anywhere",
            "hook": "What if both good days and hard days could build your inner peace?",
            "keywords": ["shukr", "sabr", "believer mindset", "sahih muslim 2999", "resilience"],
            "dalil": {
                "arabic": "عَجَبًا لِأَمْرِ الْمُؤْمِنِ إِنَّ أَمْرَهُ كُلَّهُ خَيْرٌ، إِنْ أَصَابَتْهُ سَرَّاءُ شَكَرَ وَإِنْ أَصَابَتْهُ ضَرَّاءُ صَبَرَ",
                "transliteration": "Ajaban li-amril-mu'min, inna amrahu kullahu khayr; in asabathu sarra'u shakara wa in asabathu darra'u sabar",
                "translation": "Wondrous is the believer's affair: all of it is good, through gratitude in ease and patience in hardship.",
                "citation": "SAHIH MUSLIM 2999",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "2999",
                "particle_shapes": ["crescent_stars", "balance_scale", "sunrise_horizon", "summary_constellation"],
            },
        },
    ],
    "hadith_cinematic_story": [
        {
            "topic": "A Needle in the Ocean: Why We Should Never Make Small Duas (Hadith Qudsi)",
            "angle": "How the ocean metaphor in Sahih Muslim breaks scarcity thinking and expands hope and courage",
            "hook": "Picture dipping a single sewing needle into the entire ocean. That is the Hadith Qudsi that changes how you think about asking Allah.",
            "keywords": ["hadith qudsi", "big dua", "abundance", "sahih muslim", "mindset"],
            "dalil": {
                "arabic": "مَا نَقَصَ ذَلِكَ مِمَّا عِنْدِي إِلَّا كَمَا يَنْقُصُ الْمِخْيَطُ إِذَا أُدْخِلَ الْبَحْرَ",
                "transliteration": "Ma naqasa dhalika mimma 'indi illa kama yanqusul-mikhyatu idha udkhilal-bahr",
                "translation": "That would not decrease what I possess any more than a needle decreases the ocean when dipped into it.",
                "citation": "SAHIH MUSLIM 2577",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "2577",
            },
        },
        {
            "topic": "Tawakkul: Why Releasing Outcomes Frees Up Massive Mental Energy (65:3)",
            "angle": "How doing your honest best and trusting Allah with results stops overthinking dead in its tracks",
            "hook": "Half of your mental exhaustion doesn't come from hard work—it comes from trying to control outcomes you don't own.",
            "keywords": ["tawakkul", "trust in allah", "overthinking", "peace", "quran"],
            "dalil": {
                "arabic": "وَمَن يَتَوَكَّلْ عَلَى اللَّهِ فَهُوَ حَسْبُهُ",
                "transliteration": "Wa man yatawakkal 'alallahi fahuwa hasbuh",
                "translation": "And whoever relies upon Allah — then He is sufficient for him.",
                "citation": "QUR'AN 65:3",
                "surah_or_book_ar": "سورة الطلاق",
                "badge_num": "65:3",
                "is_excerpt": True,
            },
        },
        {
            "topic": "The 4-Word Qur'anic Anchor That Stops Spiraling Anxiety (Ali 'Imran 3:173)",
            "angle": "How repeating a grounded phrase of trust interrupts worst-case thoughts and steadies your breathing",
            "hook": "When fear spirals fast, your mind doesn't need ten long arguments—it needs one unshakable anchor from Surah Ali 'Imran.",
            "keywords": ["hasbunallah", "anxiety relief", "quran", "calm mind", "trust"],
            "dalil": {
                "arabic": "حَسْبُنَا اللَّهُ وَنِعْمَ الْوَكِيلُ",
                "transliteration": "Hasbunallahu wa ni'mal-wakil",
                "translation": "Sufficient for us is Allah, and He is the best Disposer of affairs.",
                "citation": "QUR'AN 3:173",
                "surah_or_book_ar": "سورة آل عمران",
                "badge_num": "3:173",
                "is_excerpt": True,
            },
        },
        {
            "topic": "When Life Feels Too Heavy: The Promise of Surah Al-Baqarah 2:286",
            "angle": "How remembering you already carry the strength for today restores steady problem-solving calm",
            "hook": "On the days you whisper 'I can't handle this anymore,' remember this exact reassurance from the closing of Surah Al-Baqarah.",
            "keywords": ["al baqarah 286", "resilience", "mental strength", "quran", "calm"],
            "dalil": {
                "arabic": "لَا يُكَلِّفُ اللَّهُ نَفْسًا إِلَّا وُسْعَهَا",
                "transliteration": "La yukallifullahu nafsan illa wus'aha",
                "translation": "Allah does not burden a soul beyond that it can bear.",
                "citation": "QUR'AN 2:286",
                "surah_or_book_ar": "سورة البقرة",
                "badge_num": "286",
                "is_excerpt": True,
            },
        },
        {
            "topic": "Why Walking Gently and Skipping Petty Arguments Protects Your Peace (25:63)",
            "angle": "How choosing calm dignity over online and daily outrage preserves massive mental energy",
            "hook": "Every petty argument you walk away from is energy you just saved for what truly matters. Surah Al-Furqan describes this poise.",
            "keywords": ["humility", "peace", "emotional control", "quran", "calm"],
            "dalil": {
                "arabic": "وَعِبَادُ الرَّحْمَٰنِ الَّذِينَ يَمْشُونَ عَلَى الْأَرْضِ هَوْنًا وَإِذَا خَاطَبَهُمُ الْجَاهِلُونَ قَالُوا سَلَامًا",
                "transliteration": "Wa 'ibadur-Rahmanilladhina yamshuna 'alal-ardi hawna wa idha khatabahumul-jahiluna qalu salama",
                "translation": "And the servants of the Most Merciful walk upon the earth humbly, and when the ignorant address them harshly, they say words of peace.",
                "citation": "QUR'AN 25:63",
                "surah_or_book_ar": "سورة الفرقان",
                "badge_num": "25:63",
            },
        },
        {
            "topic": "Rajab Reflection: Leaving Self-Harm Behind to Protect Your Heart (9:36)",
            "season": "rajab",
            "angle": "Why avoiding silent harm and harsh habits in Rajab guards clarity and mercy",
            "hook": "Friend, look closer at what Allah really meant in Surah At-Tawbah 9:36.",
            "keywords": ["rajab", "tawbah 9:36", "self protection", "mercy", "heart peace"],
            "dalil": {
                "arabic": "فَلَا تَظْلِمُوا فِيهِنَّ أَنفُسَكُمْ ۚ وَاعْلَمُوا أَنَّ اللَّهَ مَعَ الْمُتَّقِينَ",
                "transliteration": "Fala tazlimu fihinna anfusakum, wa'lamu annallaha ma'al-muttaqin",
                "translation": "So do not wrong yourselves within these sacred months, and know Allah stands with the mindful.",
                "citation": "QUR'AN 9:36",
                "surah_or_book_ar": "سورة التوبة",
                "badge_num": "9:36",
                "is_excerpt": True,
            },
        },
        {
            "topic": "Real Strength Isn't Loud: Self-Control When Anger Hits (Bukhari 6114)",
            "angle": "Why holding steady for five quiet seconds takes greater courage than reacting loudly",
            "hook": "Ever notice how reacting in anger only leaves regret? Real strength looks much quieter.",
            "keywords": ["anger", "self control", "strength", "sahih bukhari 6114", "calm"],
            "dalil": {
                "arabic": "لَيْسَ الشَّدِيدُ بِالصُّرَعَةِ، إِنَّمَا الشَّدِيدُ الَّذِي يَمْلِكُ نَفْسَهُ عِنْدَ الْغَضَبِ",
                "transliteration": "Laysash-shadidu bis-sura'ah, innamash-shadidulladhi yamliku nafsahu 'indal-ghadab",
                "translation": "True strength is not winning fights, but controlling yourself when anger hits.",
                "citation": "SAHIH AL-BUKHARI 6114",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "6114",
            },
        },
        {
            "topic": "Why Secret Charity Heals Your Heart Quieter Than Public Praise (2:271)",
            "angle": "How giving quietly when nobody watches frees your mind from chasing likes or applause",
            "hook": "Notice how tiring it feels chasing applause? One hidden kindness heals that fast.",
            "keywords": ["secret charity", "ikhlas", "sincerity", "quran 2:271", "peace"],
            "dalil": {
                "arabic": "وَإِن تُخْفُوهَا وَتُؤْتُوهَا الْفُقَرَاءَ فَهُوَ خَيْرٌ لَّكُمْ",
                "transliteration": "Wa in tukhfuha wa tu'tuhal-fuqara'a fahuwa khayrun lakum",
                "translation": "And if you conceal your charity and give it quietly to those in need, that is far better for you.",
                "citation": "QUR'AN 2:271",
                "surah_or_book_ar": "سورة البقرة",
                "badge_num": "2:271",
                "is_excerpt": True,
            },
        },
    ],
    "islamic_science_qa_pov": [
        {
            "topic": "Why Does Waking Up for Fajr Make Your Brain Sharper Than Sleeping In?",
            "angle": "How catching early dawn light and quiet prayer aligns your natural biological clock before daily noise floods your mind",
            "hook": "Wait—if you sleep longer, shouldn't you feel sharper? Here is why waking up early for Fajr actually upgrades your entire day's focus.",
            "keywords": ["fajr", "islamic science", "circadian rhythm", "brain focus", "sunnah"],
            "dalil": {
                "arabic": "اللَّهُمَّ بَارِكْ لِأُمَّتِي فِي بُكُورِهَا",
                "transliteration": "Allahumma barik li-ummati fi bukuriha",
                "translation": "O Allah, bless my nation in its early mornings.",
                "citation": "SUNAN ABI DAWUD 2606",
                "surah_or_book_ar": "سنن أبي داود",
                "badge_num": "2606",
            },
        },
        {
            "topic": "What Actually Happens to Your Brain During 14 Hours of Sunnah Fasting?",
            "angle": "Why fasting clears midday mental fog, boosts brain repair signals, and strengthens calm self-control",
            "hook": "Think skipping breakfast makes your brain slow? Look at what science says happens inside your mind during a Sunnah fast.",
            "keywords": ["sunnah fasting", "islamic science", "brain clarity", "self control", "hadith"],
            "dalil": {
                "arabic": "الصِّيَامُ جُنَّةٌ",
                "transliteration": "As-siyamu junnah",
                "translation": "Fasting is a shield.",
                "citation": "SAHIH AL-BUKHARI 1894",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "1894",
            },
        },
        {
            "topic": "Why Does Prostration (Sujood) Instantly Lower Mental Stress?",
            "angle": "How placing your forehead gently on the ground calms your nervous system, slows your breath, and settles racing worry",
            "hook": "Why does a single quiet Sujood lift a weight off your chest faster than an hour of scrolling? Let's look at the body-brain science.",
            "keywords": ["sujood", "prostration", "stress relief", "islamic science", "salah"],
            "dalil": {
                "arabic": "أَقْرَبُ مَا يَكُونُ الْعَبْدُ مِنْ رَبِّهِ وَهُوَ سَاجِدٌ فَأَكْثِرُوا الدُّعَاءَ",
                "transliteration": "Aqrabu ma yakunul-'abdu min Rabbihi wa huwa sajid, fa-akthirud-du'a",
                "translation": "The closest a servant is to his Lord is while in prostration, so increase your supplication.",
                "citation": "SAHIH MUSLIM 482",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "482",
            },
        },
        {
            "topic": "Why Does Washing With Cool Water (Wudu) Reset Anger and Brain Fog?",
            "angle": "How cool water on your face, wrists, and neck triggers your body's natural calm reflex in under 30 seconds",
            "hook": "Ever notice how your whole head feels clearer right after Wudu? There is a built-in nervous-system switch behind that Sunnah.",
            "keywords": ["wudu", "islamic science", "calm reflex", "anger reset", "sunnah"],
            "dalil": {
                "arabic": "الطُّهُورُ شَطْرُ الْإِيمَانِ",
                "transliteration": "At-tuhuru shatrul-iman",
                "translation": "Purity is half of faith.",
                "citation": "SAHIH MUSLIM 223",
                "surah_or_book_ar": "صحيح مسلم",
                "badge_num": "223",
            },
        },
        {
            "topic": "How Does Rhythmic Dhikr Quiet an Overactive Anxious Brain?",
            "angle": "Why slow repeated remembrance slows breathing, interrupts worry spirals, and keeps the heart alive and steady",
            "hook": "Can repeating a few quiet words of Dhikr actually calm a panicked brain? Here is what happens inside your mind in 60 seconds.",
            "keywords": ["dhikr", "islamic science", "anxiety calm", "sahih bukhari", "brain science"],
            "dalil": {
                "arabic": "مَثَلُ الَّذِي يَذْكُرُ رَبَّهُ وَالَّذِي لَا يَذْكُرُ رَبَّهُ مَثَلُ الْحَيِّ وَالْمَيِّتِ",
                "transliteration": "Mathalulladhi yadhkur Rabbahu walladhi la yadhkur Rabbahu mathalul-hayyi wal-mayyit",
                "translation": "The example of the one who remembers his Lord and the one who does not is like the living and the dead.",
                "citation": "SAHIH AL-BUKHARI 6407",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "6407",
            },
        },
        {
            "topic": "Why Starting a 60-Day Habit Reset in Rajab Beats Last-Minute Willpower",
            "season": "rajab",
            "angle": "Why gradual 60-day practice from Rajab wires calm habits before Ramadan even begins",
            "hook": "Ever wonder why last-minute Ramadan willpower crashes? Here is why starting in Rajab works.",
            "keywords": ["rajab", "60 day habit", "ramadan prep", "islamic science", "bukhari 6464"],
            "dalil": {
                "arabic": "أَحَبُّ الْأَعْمَالِ إِلَى اللَّهِ أَدْوَمُهَا وَإِنْ قَلَّ",
                "transliteration": "Ahabbul a'mali ilallahi adwamuha wa in qall",
                "translation": "The most beloved deeds to Allah are the most consistent, even if they are small.",
                "citation": "SAHIH AL-BUKHARI 6464",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "6464",
            },
        },
        {
            "topic": "Why Did the Prophet Say One Organ Decides the Health of Your Whole Body? (Bukhari 52)",
            "angle": "How calming your heart settles your stress chemistry, breathing rhythm, and daily focus",
            "hook": "Wait—one small organ inside your chest shapes your whole day? Listen closely.",
            "keywords": ["heart health", "mudghah", "islamic science", "sahih bukhari 52", "calm"],
            "dalil": {
                "arabic": "أَلَا وَإِنَّ فِي الْجَسَدِ مُضْغَةً إِذَا صَلَحَتْ صَلَحَ الْجَسَدُ كُلُّهُ، أَلَا وَهِيَ الْقَلْبُ",
                "transliteration": "Ala wa inna fil-jasadi mudghatan idha salahat salahal-jasadu kulluh, ala wa hiyal-qalb",
                "translation": "Inside the body is a piece of flesh—when it heals, your whole body heals: it's the heart.",
                "citation": "SAHIH AL-BUKHARI 52",
                "surah_or_book_ar": "صحيح البخاري",
                "badge_num": "52",
            },
        },
        {
            "topic": "Why Does the Qur'an Call Pure Honey a Healing for Humanity? (Surah An-Nahl 16:69)",
            "angle": "How raw honey gently supports gut balance, smooth calm energy, and restorative sleep",
            "hook": "Why did the Qur'an highlight a spoon of honey fourteen centuries ago?",
            "keywords": ["honey healing", "sunnah nutrition", "islamic science", "quran 16:69", "health"],
            "dalil": {
                "arabic": "يَخْرُجُ مِن بُطُونِهَا شَرَابٌ مُّخْتَلِفٌ أَلْوَانُهُ فِيهِ شِفَاءٌ لِّلنَّاسِ",
                "transliteration": "Yakhruju min butuniha sharabun mukhtalifun alwanuhu fihi shifa'un lin-nas",
                "translation": "From their bellies emerges a drink of varying colors in which there is genuine healing for people.",
                "citation": "QUR'AN 16:69",
                "surah_or_book_ar": "سورة النحل",
                "badge_num": "16:69",
                "is_excerpt": True,
            },
        },
    ],
}

# Studio v22 — High-Search 8-12m YouTube Long Deep-Dive & Listicle Blueprints
# Every entry carries verified Arabic text (full harakat), exact authentic citation, and 12 tailored chapters.
HIGH_SEARCH_LONG_BLUEPRINTS: list[dict[str, Any]] = [
    {
        "topic": "Rajab to Ramadan: The 60-Day Prophetic Habit Reset",
        "season": "rajab",
        "pillar": "prophetic_habits",
        "pillar_label": "Prophetic Habits & Daily Sunnah",
        "long_format": "60_day_reset_guide",
        "angle": "Why gradual 60-day Sunnah habits begun in Rajab rewire calm focus long before Ramadan begins",
        "hook": "Why wait until Ramadan arrives to protect your calm focus?",
        "keywords": ["rajab to ramadan", "60 day reset", "prophetic habits", "ramadan prep", "sunnah routine"],
        "dalil": PILLAR_TOPIC_BANKS["prophetic_habits"][5]["dalil"],
        "chapter_outline": [
            "00:00 Why Ramadan Burnout Starts in Rajab",
            "00:50 The 60-Day Illusion of Overnight Change",
            "01:40 Authentic Rajab Wisdom (Bukhari 3197)",
            "02:35 How Sacred Months Slow a Rushing Mind",
            "03:25 Habit #1: Protecting the First Hour After Fajr",
            "04:20 Habit #2: Cutting Late-Night Screen Leaks",
            "05:15 Habit #3: Linking Small Dhikr to Daily Transitions",
            "06:10 Common Mistake: Setting Extreme Goals on Day 1",
            "07:05 Weeks 1-4 Blueprint (Rajab Foundation)",
            "08:00 Weeks 5-8 Blueprint (Sha'ban Momentum)",
            "08:55 60-Second Calm Niyyah Pause Together",
            "09:50 Your Day-1 Action Plan Before Sleep",
        ],
    },
    {
        "topic": "Rajab Spiritual Reset: 4 Sacred Months and 3 Healing Duas",
        "season": "rajab",
        "pillar": "minute_wisdom_dua",
        "pillar_label": "Minute Wisdom & Healing Duas",
        "long_format": "3_part_dua_deep_dive",
        "angle": "How honoring the sacred months and practicing authentic Prophetic Duas quiets a heavy chest",
        "hook": "Friend, Allah built four quiet seasons into the year so overwhelmed hearts can finally exhale.",
        "keywords": ["rajab duas", "sacred months", "quran 9:36", "healing duas", "anxiety relief"],
        "dalil": PILLAR_TOPIC_BANKS["minute_wisdom_dua"][5]["dalil"],
        "chapter_outline": [
            "00:00 Why Your Heart Craves a Quiet Season",
            "00:50 Nonstop Noise vs. Sacred Stillness",
            "01:40 Qur'an 9:36 — Do Not Wrong Yourselves",
            "02:35 Subtle Meaning of the Four Sacred Months",
            "03:25 Healing Dua #1: Refuge From Worry & Laziness",
            "04:20 Healing Dua #2: Yunus's Whisper in Darkness",
            "05:15 Healing Dua #3: Beneficial Knowledge Every Morning",
            "06:10 Why Weak Viral Posts Distract From Real Peace",
            "07:05 Turning Phone-Check Triggers Into Dua Triggers",
            "08:00 Building a Gentle 5-Minute Evening Wind-Down",
            "08:55 60-Second Guided Breath & Reflection",
            "09:45 Closing Blessing for Your Rajab Month",
        ],
    },
    {
        "topic": "Fix Your Routine, Fix Your Life: Prophetic Sleep and Fajr Reset",
        "pillar": "prophetic_habits",
        "pillar_label": "Prophetic Habits & Daily Sunnah",
        "long_format": "routine_blueprint_guide",
        "angle": "How sleeping earlier after Isha and waking up calm for Fajr repairs mood, clarity, and daily Barakah",
        "hook": "Want to know why your entire day feels rushed before 9 AM? Your morning actually broke at midnight.",
        "keywords": ["fix your routine", "sleep after isha", "wake up for fajr", "sunnah sleep", "barakah"],
        "dalil": PILLAR_TOPIC_BANKS["prophetic_habits"][3]["dalil"],
        "chapter_outline": [
            "00:00 Your Morning Broke Last Night at Midnight",
            "00:50 The Fake Free-Time Trap After Isha",
            "01:40 Qur'an 78:9-10 — Night as a Restful Covering",
            "02:35 Why Fighting Your Body Clock Drains Calm",
            "03:25 Step 1: The 30-Minute Isha Wind-Down Rule",
            "04:20 Step 2: Charging Your Phone Across the Room",
            "05:15 Step 3: Sunlight & Calm Water Right at Fajr",
            "06:10 How Qailulah Saves Your Afternoon Energy",
            "07:05 Common Mistake: Catching Up Only on Weekends",
            "08:00 7-Day Sleep Shift Schedule (20 Min Earlier)",
            "08:55 60-Second Evening Detachment Breathing",
            "09:45 Start Tonight With One Simple Boundary",
        ],
    },
    {
        "topic": "Stop Overthinking at Night: 3 Verified Duas That Quiet Anxiety",
        "pillar": "minute_wisdom_dua",
        "pillar_label": "Minute Wisdom & Healing Duas",
        "long_format": "3_duas_guide",
        "angle": "Why naming worry, releasing outcomes, and reciting verified Prophetic Duas calms late-night racing thoughts",
        "hook": "It's 1 AM, the room is silent, yet your mind keeps replaying tomorrow—let's quiet that loop calmly.",
        "keywords": ["stop overthinking", "3 verified duas", "bukhari 6369", "night anxiety", "prophetic dua"],
        "dalil": PILLAR_TOPIC_BANKS["minute_wisdom_dua"][0]["dalil"],
        "chapter_outline": [
            "00:00 Why Nighttime Makes Every Problem Feel Huge",
            "00:50 Tired Brains Replay What They Can't Solve at 1 AM",
            "01:40 Sahih al-Bukhari 6369 — Naming the 4 Mental Weights",
            "02:35 Why Naming Worry Calms Stress Alarms",
            "03:25 Dua #1: Letting Go of Worry & Grief Calmly",
            "04:20 Dua #2: Hasbunallah — Surrendering Heavy Control",
            "05:15 Dua #3: Seeking Peace Inside Remembrance (13:28)",
            "06:10 Common Mistake: Arguing With Anxious Thoughts",
            "07:05 The Bedside Paper Rule for Racing Minds",
            "08:00 Slowing Your Exhale While Whispering Dua",
            "08:55 60-Second Guided Calm Reset Together",
            "09:45 Sleep Peaceful Knowing Allah Holds Tomorrow",
        ],
    },
    {
        "topic": "7 Sunnah Morning Habits That Rewire Anxiety and Brain Fog",
        "pillar": "islamic_science_qa_pov",
        "pillar_label": "Islamic Science Q&A (3D)",
        "long_format": "7_habits_listicle",
        "angle": "How seven gentle Prophetic morning habits protect calm attention before notifications hijack your brain",
        "hook": "Most mornings hijack your peace in three seconds—here are seven quiet Sunnah habits that protect your mind.",
        "keywords": ["7 sunnah morning habits", "morning sunnah", "brain fog", "anxiety reset", "fajr habits"],
        "dalil": PILLAR_TOPIC_BANKS["islamic_science_qa_pov"][0]["dalil"],
        "chapter_outline": [
            "00:00 How the First 10 Minutes Decide Your Whole Mood",
            "00:50 Why Checking Alerts Wakes Stress Before You Move",
            "01:40 Sunan Abi Dawud 2606 — Barakah in Early Mornings",
            "02:35 Habits 1 & 2: Gratitude Waking & Cool Wudu Reset",
            "03:25 Habits 3 & 4: Dawn Stillness & Three-Word Morning Dua",
            "04:20 Habit 5: Three Calm Sips of Water Before Coffee",
            "05:15 Habits 6 & 7: Screen-Free Fajr & 1/3 Light Breakfast",
            "06:10 Why Everyday Brain Science Loves This Order",
            "07:05 Common Mistake: Trying All Seven Perfectly Day 1",
            "08:00 Pick Just Two Habits for Your First 7 Days",
            "08:55 60-Second Guided Morning Intention Pause",
            "09:45 Share Your Morning Pick in the Comments",
        ],
    },
    {
        "topic": "How Letting Go Stops Overthinking: Deep Prophetic Tawakkul Guide",
        "pillar": "hadith_cinematic_story",
        "pillar_label": "Reflective Hadith & Qur'an Metaphors",
        "long_format": "sequel_tawakkul_guide",
        "angle": "Doing your sincere best while entrusting unseen outcomes to Allah melts chronic perfectionism and exhaustion",
        "hook": "Letting go isn't giving up—it is handing the outcomes you never controlled back to the One Who owns them.",
        "keywords": ["letting go", "tawakkul", "stop overthinking", "quran 65:3", "prophetic peace"],
        "dalil": PILLAR_TOPIC_BANKS["hadith_cinematic_story"][1]["dalil"],
        "chapter_outline": [
            "00:00 Why Controlling Everything Exhausts the Soul",
            "00:50 Effort vs. Outcome: Where Stress Really Hides",
            "01:40 Qur'an 65:3 — Whoever Relies on Allah, He Suffices",
            "02:35 Subtle Contrast: Passive Wish vs. Prophetic Tawakkul",
            "03:25 Why Uncertain Futures Drain Today's Clarity",
            "04:20 Breaking the Catastrophizing Loop Gently",
            "05:15 Practice #1: Drawing Your Two-Column Control Circle",
            "06:10 Practice #2: Anchoring Big Steps With Sincere Niyyah",
            "07:05 Common Mistake: Calling Worry 'Preparation'",
            "08:00 Practicing Quiet Trust During Hard Weeks",
            "08:55 60-Second Surrender & Slow Breath Pause",
            "09:45 Walk Light Into Tomorrow With Tawakkul",
        ],
    },
    {
        "topic": "5 Prophetic Habits That Cure Burnout and Restore Deep Focus",
        "pillar": "sunnah_particle_map",
        "pillar_label": "Sunnah & Brain Science Map",
        "long_format": "5_habits_burnout_guide",
        "angle": "Giving your body, soul, and family balanced rights restores joy and ends chronic hustle guilt",
        "hook": "Being busy all day yet feeling empty inside isn't dedication—it is a warning sign the Sunnah already solved.",
        "keywords": ["5 prophetic habits", "cure burnout", "bukhari 1968", "deep focus", "work life balance"],
        "dalil": PILLAR_TOPIC_BANKS["sunnah_particle_map"][6]["dalil"],
        "chapter_outline": [
            "00:00 Why Busyness Feels Heavy Even When You Achieve Lots",
            "00:50 The Lie of Nonstop Hustle Culture",
            "01:40 Sahih al-Bukhari 1968 — Every Right Has Its Turn",
            "02:35 Habit #1: Five Built-In Daily Prayer Interrupts",
            "03:25 Habit #2: Dropping Drama That Doesn't Concern You",
            "04:20 Habit #3: Taking a 20-Minute Qailulah Midday Rest",
            "05:15 Habits #4 & #5: Weekly Jumu'ah Unplug & Steady Small Steps",
            "06:10 How Balanced Rhythms Heal Exhausted Focus",
            "07:05 Common Mistake: Ignoring Tired Signals Until Breakdown",
            "08:00 Rebuilding a Calm Weekly Rhythm in 7 Days",
            "08:55 60-Second Shoulder-Drop Rest Reset",
            "09:45 Protect What Matters Most This Week",
        ],
    },
    {
        "topic": "The Neuroscience of Dhikr: Why Remembering Allah Calms a Racing Mind",
        "pillar": "quran_mental_peace",
        "pillar_label": "Qur'an Wisdom & Mental Peace",
        "long_format": "neuroscience_dhikr_deep_dive",
        "angle": "How slow heartfelt Dhikr lengthens exhales, settles racing alarms, and anchors inner stillness",
        "hook": "You can turn off every notification and still feel loud inside—let's explore what Dhikr actually changes.",
        "keywords": ["neuroscience of dhikr", "quran 13:28", "racing mind", "mental peace", "calm heart"],
        "dalil": PILLAR_TOPIC_BANKS["quran_mental_peace"][0]["dalil"],
        "chapter_outline": [
            "00:00 Why Silence Outside Still Feels Loud Inside",
            "00:50 When Distraction Only Masks the Noise",
            "01:40 Surah Ar-Ra'd 13:28 — In Remembrance Hearts Rest",
            "02:35 Two Levels of Tatma'innu (Deep Rest vs. Surface Distraction)",
            "03:25 How Slow Spoken Remembrance Lengthens Your Breath",
            "04:20 Why Rhythmic Praise Quiets Worried Mental Loops",
            "05:15 Turning Waiting Lines & Commutes Into Dhikr Windows",
            "06:10 Common Mistake: Rushing Words Without Presence",
            "07:05 Step 1: Pairing SubhanAllah With Slower Exhales",
            "08:00 Step 2: Five Quiet Minutes Before Opening Your Feed",
            "08:55 60-Second Guided Dhikr Stillness Practice",
            "09:45 Carry Peaceful Remembrance Into Today",
        ],
    },
]

_ACADEMIC_JARGON_MARKERS: tuple[str, ...] = (
    "coupling",
    "correlates",
    "modulates",
    "modulation",
    "striatal",
    "cortical",
    "prefrontal",
    "dopaminergic",
    "fmri",
    "eeg",
    "meta-analysis",
    "longitudinal",
    "randomized",
    "cohort",
    "pathophysiology",
    "neurogenesis",
    "synaptic",
    "hippocampal",
    "adolescents",
    "children and teens",
    "attention-related networks",
    "executive function",
    "cognitive load",
    "et al",
    "study finds",
    "researchers find",
    "journal of",
)


def _core_topic_tokens(title: str) -> set[str]:
    stop = {
        "why", "how", "the", "your", "you", "what", "does", "do", "is", "are", "of", "to", "in",
        "for", "and", "a", "an", "on", "with", "that", "this", "from", "all", "day", "still",
        "just", "even", "after", "when", "makes", "make", "really", "actually", "brain", "focus",
    }
    return {w for w in slugify(title or "", max_length=120).split("-") if len(w) >= 3 and w not in stop}


def _is_near_duplicate_topic(candidate: str, used_topics: list[str], used_slugs: set[str]) -> bool:
    """Block both exact slug matches AND paraphrased near-duplicates of already-produced videos."""
    if not candidate or not candidate.strip():
        return True
    cand_slug = slugify(candidate)
    if cand_slug in used_slugs:
        return True
    cand_is_p2 = "part 2" in candidate.lower() or "part-2" in cand_slug
    cand_toks = _core_topic_tokens(candidate)
    if len(cand_toks) < 2:
        return False
    for prev in used_topics:
        prev_is_p2 = "part 2" in (prev or "").lower()
        # Allow a genuine Part 2 sequel to reference Part 1's topic (but never duplicate an existing Part 2!)
        if cand_is_p2 != prev_is_p2:
            continue
        prev_toks = _core_topic_tokens(prev)
        if len(prev_toks) < 2:
            continue
        overlap = len(cand_toks & prev_toks)
        smaller = min(len(cand_toks), len(prev_toks))
        if smaller > 0 and (overlap / smaller) >= 0.65:
            return True
    return False


def _looks_academic_jargon(title: str) -> bool:
    low = (title or "").lower()
    if not low.strip():
        return True
    if any(m in low for m in _ACADEMIC_JARGON_MARKERS):
        return True
    # Reject overly dense/long news headlines (> 85 chars)
    if len(title.strip()) > 85:
        return True
    return False


@dataclass
class TopicIdea:
    topic: str
    angle: str
    hook: str
    source: str
    source_url: str = ""
    keywords: list[str] | None = None
    discovered_at: str = ""
    pillar: str = "prophetic_habits"
    pillar_label: str = "Prophetic Habits & Daily Sunnah"
    dalil: dict[str, Any] | None = None
    long_format: str = ""
    chapter_outline: list[str] | None = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["keywords"] = self.keywords or []
        data["discovered_at"] = data["discovered_at"] or datetime.now(timezone.utc).isoformat()
        return data


def load_history(history_file: Path) -> list[dict[str, Any]]:
    if not history_file.exists():
        return []
    try:
        return json.loads(history_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def select_next_pillar(history: list[dict[str, Any]], config: dict[str, Any]) -> dict[str, str]:
    """Rotate deterministically across the 3 content pillars so consecutive runs never collide."""
    configured = (config.get("content_pillars") or {}).get("rotation")
    pillars = configured if isinstance(configured, list) and configured else DEFAULT_CONTENT_PILLARS
    valid = [p for p in pillars if isinstance(p, dict) and p.get("id")]
    if not valid:
        valid = DEFAULT_CONTENT_PILLARS

    # Look at the most recent run's pillar first so we strictly advance to the NEXT pillar
    if history:
        last_pillar = str(history[-1].get("pillar") or "").strip()
        ids = [str(p["id"]) for p in valid]
        if last_pillar in ids:
            nxt_idx = (ids.index(last_pillar) + 1) % len(valid)
            return valid[nxt_idx]

    return valid[len(history) % len(valid)]


def _fetch_google_news_rss(query: str, hl: str = "id", gl: str = "ID", ceid: str = "ID:id", limit: int = 5) -> list[dict[str, str]]:
    encoded = urllib.parse.quote_plus(query)
    url = f"https://news.google.com/rss/search?q={encoded}&hl={hl}&gl={gl}&ceid={ceid}"
    req = urllib.request.Request(url, headers={"User-Agent": "ContentAutomationStudio/1.0"})
    items: list[dict[str, str]] = []
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        for item in root.findall(".//item")[:limit]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            if title:
                clean_title = title.rsplit(" - ", 1)[0].strip() if " - " in title else title
                items.append({
                    "title": clean_title,
                    "raw_title": title,
                    "url": link,
                    "published": pub_date,
                    "query": query,
                })
    except Exception:
        return []
    return items


def discover_trending_candidates(config: dict[str, Any], limit_per_query: int = 4) -> list[dict[str, str]]:
    trends_cfg = config.get("trends", {})
    queries = trends_cfg.get("queries") or [config.get("channel", {}).get("niche", "AI produktivitas")]
    hl = trends_cfg.get("locale_hl", "id")
    gl = trends_cfg.get("locale_gl", "ID")
    ceid = trends_cfg.get("locale_ceid", "ID:id")

    seen_slugs: set[str] = set()
    candidates: list[dict[str, str]] = []
    for query in queries:
        for item in _fetch_google_news_rss(query, hl=hl, gl=gl, ceid=ceid, limit=limit_per_query):
            s = slugify(item["title"])
            if s not in seen_slugs:
                seen_slugs.add(s)
                candidates.append(item)

    for feed_url in trends_cfg.get("custom_rss_feeds") or []:
        try:
            req = urllib.request.Request(feed_url, headers={"User-Agent": "ContentAutomationStudio/1.0"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                root = ET.fromstring(resp.read())
            for item in root.findall(".//item")[:limit_per_query]:
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                if title:
                    s = slugify(title)
                    if s not in seen_slugs:
                        seen_slugs.add(s)
                        candidates.append({"title": title, "raw_title": title, "url": link, "published": "", "query": feed_url})
        except Exception:
            continue

    return candidates


def _load_analytics_insights(history_file: Path) -> dict[str, Any]:
    ins_file = history_file.parent / "analytics_insights.json"
    if not ins_file.exists():
        return {}
    try:
        return json.loads(ins_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def _rank_topic_with_gemini(
    candidates: list[dict[str, str]],
    config: dict[str, Any],
    used_slugs: set[str],
    pillar: dict[str, str],
    winning_patterns: list[str] | None = None,
    used_topics: list[str] | None = None,
) -> TopicIdea | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        channel = config.get("channel", {})
        model = config.get("ai", {}).get("text_model", "gemini-3.8-flash")
        pat_txt = (
            f"\nProven high-view patterns from our channel analytics (prioritize matching these!):\n- "
            + "\n- ".join(winning_patterns[:4])
            + "\n"
            if winning_patterns
            else ""
        )

        lang = channel.get("language", "en")
        pillar_id = pillar.get("id", "focus_habits")
        pillar_label = pillar.get("label", "Everyday Focus & Habits")
        pillar_desc = pillar.get("description", "")

        if lang == "en":
            prompt = (
                f"You are the Viral Content Strategist for '{channel.get('name')}' (audience: everyday viewers worldwide, language: super-simple conversational English).\n"
                f"TODAY'S SCHEDULED CONTENT PILLAR (MUST MATCH THIS PILLAR SO DAILY VIDEOS NEVER COLLIDE):\n"
                f"- Pillar ID: {pillar_id} ({pillar_label})\n"
                f"- Pillar Goal: {pillar_desc}\n\n"
                "PLAIN-ENGLISH CLARITY RULES (CRITICAL — ZERO JARGON):\n"
                "1. NEVER copy an academic study title verbatim (e.g. NEVER write 'Dopamine Supports Coupling of Attention-Related Networks' or 'fMRI reveals...').\n"
                "2. Rewrite or invent 1 crystal-clear, bingeable everyday topic a 14-year-old IMMEDIATELY understands in 2 seconds (max 68 chars).\n"
                "   - Good examples for focus_habits: 'Why Checking Your Phone at 7 AM Ruins Your Focus All Day', 'You Are Not Lazy: Why Starting Simple Tasks Feels Hard'\n"
                "   - Good examples for everyday_science: 'Why Coffee Right After Waking Up Makes You Crash at 2 PM', 'Why You Still Feel Tired After Sleeping 8 Hours'\n"
                "   - Good examples for pov_survival: '72 Hours Without Your Phone: Hour 1 Brain Test', 'You Have 6 Hours Left—One Phone Tap Resets the Clock'\n"
                "3. Strictly FORBID jargon words: coupling, prefrontal, correlates, modulates, cortical, striatal, cognitive load, executive function, adolescents.\n"
                f"4. NEVER repeat or paraphrase ANY of these already-produced videos: {json.dumps((used_topics or [])[-25:], ensure_ascii=False)}\n"
                f"{pat_txt}\n"
                f"Optional inspiration news headlines (ONLY use if you rewrite into plain everyday English matching pillar '{pillar_id}'):\n"
                f"{json.dumps(candidates[:10], ensure_ascii=False, indent=2)}\n\n"
                "Return valid JSON with keys: topic, angle, hook, source_url, keywords (array of 5 simple strings)."
            )
        else:
            prompt = (
                f"Kamu adalah Content Strategist untuk channel '{channel.get('name')}' "
                f"(niche: {channel.get('niche')}, audiens: {channel.get('target_audience')}, bahasa: {lang}).\n"
                f"Pilih 1 topik paling potensial viral dan gampang dipahami dari daftar tren berikut, hindari topik yang sudah dipakai ({sorted(list(used_slugs))[:15]}).\n"
                f"Kandidat tren:\n{json.dumps(candidates[:12], ensure_ascii=False, indent=2)}\n\n"
                "Kembalikan JSON valid dengan keys: topic, angle, hook, source_url, keywords (array 5 string)."
            )
        resp = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.65,
            ),
        )
        data = json.loads(resp.text)
        picked_topic = str(data.get("topic") or "").strip()
        if not picked_topic or (lang == "en" and _looks_academic_jargon(picked_topic)):
            print(f"[ideation] Rejected overly academic/empty Gemini topic: {picked_topic!r}; using curated pillar bank.", flush=True)
            return None
        if _is_near_duplicate_topic(picked_topic, used_topics or [], used_slugs):
            print(f"[ideation] Rejected duplicate/paraphrased Gemini topic: {picked_topic!r}; using curated pillar bank.", flush=True)
            return None
        return TopicIdea(
            topic=picked_topic,
            angle=str(data.get("angle") or f"Super-simple everyday breakdown for {pillar_label}").strip(),
            hook=str(data.get("hook") or f"Ever wonder why this happens to your brain? Let's break down {picked_topic}.").strip(),
            source=f"gemini_pillar:{pillar_id}",
            source_url=str(data.get("source_url") or ""),
            keywords=[str(k) for k in (data.get("keywords") or [])][:8],
            discovered_at=datetime.now(timezone.utc).isoformat(),
            pillar=pillar_id,
            pillar_label=pillar_label,
        )
    except Exception:
        return None


def gregorian_to_hijri(year: int, month: int, day: int) -> tuple[int, int, int]:
    """Convert civil Gregorian date (Y, M, D) to tabular Hijri (year, month, day) with zero dependencies."""
    jd = (
        (1461 * (year + 4800 + (month - 14) // 12)) // 4
        + (367 * (month - 2 - 12 * ((month - 14) // 12))) // 12
        - (3 * ((year + 4900 + (month - 14) // 12) // 100)) // 4
        + day
        - 32075
    )
    l = jd - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    hm = (24 * l) // 709
    hd = l - (709 * hm) // 24
    hy = 30 * n + j - 30
    return hy, hm, hd


def get_active_islamic_seasons(now_dt: datetime | None = None) -> set[str]:
    """Return active Islamic calendar seasons (starting ~8 days ahead of each sacred month)."""
    dt = now_dt or datetime.now(timezone.utc)
    _, hm, hd = gregorian_to_hijri(dt.year, dt.month, dt.day)
    active: set[str] = set()
    if (hm == 6 and hd >= 22) or hm == 7:
        active.add("rajab")
    if (hm == 7 and hd >= 24) or hm == 8:
        active.add("shaban")
    if (hm == 8 and hd >= 22) or hm == 9:
        active.add("ramadan")
    if (hm == 11 and hd >= 24) or (hm == 12 and hd <= 13):
        active.add("dhul_hijjah")
    if (hm == 12 and hd >= 25) or (hm == 1 and hd <= 15):
        active.add("muharram")
    return active


def _pick_from_pillar_bank(
    pillar: dict[str, str],
    used_slugs: set[str],
    now_iso: str,
    used_topics: list[str] | None = None,
    now_dt: datetime | None = None,
) -> TopicIdea:
    pillar_id = pillar.get("id", "prophetic_habits")
    pillar_label = pillar.get("label", "Prophetic Habits & Daily Sunnah")
    bank = PILLAR_TOPIC_BANKS.get(pillar_id) or PILLAR_TOPIC_BANKS["prophetic_habits"]
    prev_topics = used_topics or []
    active_seasons = get_active_islamic_seasons(now_dt)

    unused_in_bank = [item for item in bank if not _is_near_duplicate_topic(item["topic"], prev_topics, used_slugs)]
    chosen = next((item for item in unused_in_bank if str(item.get("season") or "").lower() in active_seasons), None)
    if chosen is None:
        chosen = next((item for item in unused_in_bank if not item.get("season")), None)
    if chosen is None and unused_in_bank:
        chosen = unused_in_bank[0]
    if chosen is None:
        # Try any active-season or evergreen unused topic across other banks before wrapping around
        all_other_unused = [
            item
            for alt_bank in PILLAR_TOPIC_BANKS.values()
            for item in alt_bank
            if not _is_near_duplicate_topic(item["topic"], prev_topics, used_slugs)
        ]
        chosen = next((item for item in all_other_unused if str(item.get("season") or "").lower() in active_seasons), None)
        if chosen is None:
            chosen = next((item for item in all_other_unused if not item.get("season")), None)
        if chosen is None and all_other_unused:
            chosen = all_other_unused[0]
    if chosen is None:
        chosen = bank[len(used_slugs) % len(bank)]

    return TopicIdea(
        topic=str(chosen["topic"]),
        angle=str(chosen["angle"]),
        hook=str(chosen["hook"]),
        source=f"verified_dalil_pillar:{pillar_id}",
        source_url="",
        keywords=list(chosen.get("keywords") or ["sunnah", "quran", "habits", "brain"]),
        discovered_at=now_iso,
        pillar=pillar_id,
        pillar_label=pillar_label,
        dalil=dict(chosen["dalil"]) if isinstance(chosen.get("dalil"), dict) else None,
    )


def select_topic(
    config: dict[str, Any],
    history_file: Path,
    manual_topic: str | None = None,
    manual_angle: str | None = None,
    preferred_pillar: str | None = None,
    now_dt: datetime | None = None,
    prefer_long_guide: bool = False,
) -> TopicIdea:
    now_iso = datetime.now(timezone.utc).isoformat()
    channel = config.get("channel", {})
    niche = channel.get("niche", "AI & Produktivitas")
    history = load_history(history_file)
    pillar = select_next_pillar(history, config)
    if preferred_pillar:
        configured = (config.get("content_pillars") or {}).get("rotation") or DEFAULT_CONTENT_PILLARS
        matched_p = next((p for p in configured if isinstance(p, dict) and p.get("id") == preferred_pillar), None)
        if matched_p:
            pillar = {"id": str(matched_p["id"]), "label": str(matched_p.get("label") or matched_p["id"])}
    pillar_id = pillar["id"]
    pillar_label = pillar["label"]

    lang = channel.get("language", "en")
    if manual_topic and manual_topic.strip():
        clean_topic = manual_topic.strip()
        if lang == "en":
            # Attach matching verified dalil if manual topic resembles one in our bank
            matched_dalil = None
            low_manual = clean_topic.lower()
            for _bank in PILLAR_TOPIC_BANKS.values():
                for _item in _bank:
                    if any(kw.lower() in low_manual for kw in (_item.get("keywords") or [])[:2]):
                        matched_dalil = dict(_item["dalil"]) if isinstance(_item.get("dalil"), dict) else None
                        break
                if matched_dalil:
                    break
            return TopicIdea(
                topic=clean_topic,
                angle=(manual_angle or "Reflective breakdown connecting authentic Prophetic/Qur'anic wisdom with simple everyday brain & habit science").strip(),
                hook=f"Pause for thirty seconds—here is the timeless wisdom behind {clean_topic}.",
                source="manual_input",
                keywords=[w for w in slugify(clean_topic).split("-") if len(w) > 2][:6] + ["sunnah", "quran", "habits"],
                discovered_at=now_iso,
                pillar=pillar_id,
                pillar_label=pillar_label,
                dalil=matched_dalil,
            )
        return TopicIdea(
            topic=clean_topic,
            angle=(manual_angle or f"Blueprint praktis dan strategi eksekusi cepat untuk {channel.get('target_audience', 'kreator')}").strip(),
            hook=f"Masih menghabiskan berjam-jam untuk satu konten? Begini cara kerja {clean_topic} dari ide sampai siap publish!",
            source="manual_input",
            keywords=[w for w in slugify(clean_topic).split("-") if len(w) > 2][:6] + ["automasi", "konten"],
            discovered_at=now_iso,
            pillar=pillar_id,
            pillar_label=pillar_label,
        )

    used_slugs = {item.get("slug", "") for item in history}
    used_topics = [str(item.get("topic") or "") for item in history if item.get("topic")]
    insights = _load_analytics_insights(history_file)

    # Studio v22: On scheduled YouTube Long days (Wed/Sun), pick high-search evergreen/seasonal 12-chapter guides first!
    if prefer_long_guide and lang == "en" and not preferred_pillar:
        active_seasons = get_active_islamic_seasons(now_dt)
        unused_longs = [
            item for item in HIGH_SEARCH_LONG_BLUEPRINTS
            if not _is_near_duplicate_topic(item["topic"], used_topics, used_slugs)
        ]
        chosen_l = next((it for it in unused_longs if str(it.get("season") or "").lower() in active_seasons), None)
        if chosen_l is None:
            chosen_l = next((it for it in unused_longs if not it.get("season")), None)
        if chosen_l is None and unused_longs:
            chosen_l = unused_longs[0]
        if chosen_l is not None:
            l_pillar = str(chosen_l["pillar"])
            return TopicIdea(
                topic=str(chosen_l["topic"]),
                angle=str(chosen_l["angle"]),
                hook=str(chosen_l["hook"]),
                source=f"high_search_long:{l_pillar}",
                source_url="",
                keywords=list(chosen_l.get("keywords") or ["sunnah", "quran", "habits"]),
                discovered_at=now_iso,
                pillar=l_pillar,
                pillar_label=str(chosen_l.get("pillar_label") or "Prophetic Habits & Daily Sunnah"),
                dalil=dict(chosen_l["dalil"]) if isinstance(chosen_l.get("dalil"), dict) else None,
                long_format=str(chosen_l.get("long_format") or "deep_dive_guide"),
                chapter_outline=list(chosen_l.get("chapter_outline") or []),
            )

    # Closed-Loop Sequel Engine: skip when user explicitly locked a pillar (--visual-style)
    # or when running the verified Islamic nature_only channel (keep verified Dalil bank anchored!).
    sequels = insights.get("recommended_sequels") or []
    is_islamic_live_cfg = str((config.get("video") or {}).get("ambient_bgm_mode") or "").lower() == "nature_only"
    if (
        not preferred_pillar
        and not is_islamic_live_cfg
        and len(history) > 0
        and (len(history) % 3 == 0)
        and int(insights.get("total_views_all_platforms", 0)) > 0
    ):
        for seq in sequels:
            seq_topic = str(seq.get("topic") or "").strip()
            if seq_topic and not _is_near_duplicate_topic(seq_topic, used_topics, used_slugs):
                return TopicIdea(
                    topic=seq_topic,
                    angle=str(seq.get("angle") or f"Direct Part 2 sequel expanding our most-watched {niche} episode").strip(),
                    hook=str(seq.get("hook") or f"Because so many of you watched Part 1, here is what happens next: {seq_topic}").strip(),
                    source="analytics_sequel",
                    source_url="",
                    keywords=[str(k) for k in (seq.get("keywords") or ["part 2", "focus", "habits"])][:8],
                    discovered_at=now_iso,
                    pillar=pillar_id,
                    pillar_label=pillar_label,
                )

    # For verified Islamic + Brain Science pillars: ALWAYS pick an unused topic with human-verified Arabic text,
    # harakat, and authentic Qur'an/Hadith citation from our curated bank first (0% chance of hallucinated dalil!).
    if lang == "en" and pillar_id in PILLAR_TOPIC_BANKS:
        bank = PILLAR_TOPIC_BANKS[pillar_id]
        has_fresh_verified = any(not _is_near_duplicate_topic(item["topic"], used_topics, used_slugs) for item in bank)
        if has_fresh_verified:
            return _pick_from_pillar_bank(pillar, used_slugs, now_iso, used_topics=used_topics, now_dt=now_dt)

    candidates = discover_trending_candidates(config)
    fresh = [c for c in candidates if not _is_near_duplicate_topic(c["title"], used_topics, used_slugs)]
    pool = fresh or candidates

    gemini_pick = _rank_topic_with_gemini(
        pool,
        config,
        used_slugs,
        pillar=pillar,
        winning_patterns=insights.get("winning_patterns"),
        used_topics=used_topics,
    )
    if gemini_pick:
        return gemini_pick

    # For English HabitSains: NEVER dump raw academic Google News titles straight into a video!
    # Always select a crisp, zero-jargon, everyday topic from the active rotating pillar bank.
    if lang == "en":
        return _pick_from_pillar_bank(pillar, used_slugs, now_iso, used_topics=used_topics, now_dt=now_dt)

    if pool:
        top = pool[0]
        return TopicIdea(
            topic=top["title"],
            angle=f"Analisis tren & cara praktik langsung untuk niche {niche}",
            hook=f"Tren ini sedang ramai dibahas: {top['title']} — dan ini dampaknya buat kreator hari ini!",
            source="google_news_rss",
            source_url=top.get("url", ""),
            keywords=[w for w in slugify(top["title"]).split("-") if len(w) > 2][:6],
            discovered_at=now_iso,
            pillar=pillar_id,
            pillar_label=pillar_label,
        )

    fallback_topics = [
        "Cara Membangun Pabrik Konten AI Otomatis untuk YouTube dan Sosmed",
        "Strategi Repurpose 1 Ide Konten Menjadi 7 Format Siap Publish",
        "Workflow AI Harian Kreator: Dari Riset Tren Sampai Auto-Draft dalam 10 Menit",
    ]
    chosen = next((t for t in fallback_topics if slugify(t) not in used_slugs), fallback_topics[0])
    return TopicIdea(
        topic=chosen,
        angle="Framework end-to-end yang langsung bisa dipraktikkan kreator hari ini",
        hook=f"Satu topik bisa berubah jadi video panjang, Shorts, Reels, TikTok, dan Carousel sekaligus—ini caranya!",
        source="evergreen_fallback",
        keywords=["automasi konten", "youtube ai", "repurpose konten", "sosial media", "produktivitas"],
        discovered_at=now_iso,
        pillar=pillar_id,
        pillar_label=pillar_label,
    )
