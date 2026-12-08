# HabitSains — Brand, Authentic Islamic & Brain Science Blueprint

## 1. Identitas Brand Global
- **Nama Brand**: **HabitSains**
- **Handle Utama**: `@HabitSains` (`https://youtube.com/@habitsains`)
- **Tagline**: *"Ancient Sunnah. Modern Brain Science."*
- **Target Pasar**: Global Muslim & mindful English-speaking audiences seeking inner peace, Prophetic daily habits, authentic Qur'an & Sahih Hadith wisdom, and calm focus backed by everyday science.
- **Visual Identity (Midnight Emerald, Antique Gold & Calm Teal)**:
  - Deep Midnight Emerald Obsidian: `#0B181E`
  - Ambient Slate-Teal Glow: `#12343E`
  - Antique Gold Primary: `#EAB308` / `#F4C95D`
  - Calm Neural Teal Accent: `#2DD4BF`
  - Sky Accent: `#38BDF8`
- **Voice Signature (Studio v21.7 Friendly Humanized + Warm EQ)**:
  - YouTube Long (16:9): `en-US-BrianMultilingualNeural` (`-10%`, `-1Hz`, `WARM_FRIENDLY_VOICE_EQ`)
  - Shorts / Reels / TikTok (9:16): `en-US-AndrewNeural` (`-14%`, `-1Hz`, `WARM_FRIENDLY_VOICE_EQ`)
  - Tilawah & Hadis Arab: Syaikh Mishary Rashid Alafasy (potongan ayat asli 1.00x) & `ar-SA-HamedNeural` (murni tanpa EQ/speedup)

---

## 2. Guardrail Keotentikan Dalil & Adab Visual
1. **100% Dalil Sahih & Terverifikasi**: Hanya Al-Qur'an (teks Uthmani berharakat lengkap & terjemah jelas) serta Hadis Sahih (Sahih al-Bukhari, Sahih Muslim, Sunan / Tirmidzi shahih). Zero riwayat palsu atau daif.
2. **Adab Visual Ketat**: Nol penggambaran Nabi/Rasul maupun figur suci; artwork episodik 100% bebas wajah manusia dan bebas teks AI acak; overlay Host 2D (`assets/host_2d/`) hanya digunakan sebagai pemandu modern pada Shorts.
3. **100% Audio Alam Bebas Alat Musik**: Hanya soundscape alam (`dawn_breeze`, `gentle_rain`, `calm_water`), tanpa instrumen musik.

---

## 3. Arsitektur 6 Pilar Aktif & Ritme Multi-Platform
- **6 Pilar Rotasi Otomatis** (`config/channel_config.yaml`):
  1. `minute_wisdom_dua` (`islamic_nature_transform`)
  2. `prophetic_habits` (`islamic_luminous_sky`)
  3. `quran_mental_peace` (`islamic_gold_visualizer`)
  4. `sunnah_particle_map` (`islamic_particle_map`)
  5. `hadith_cinematic_story` (`islamic_cinematic_metaphor`)
  6. `islamic_science_qa_pov` (`islamic_science_qa_3d`)
- **Ritme Terjadwal (US/Global Prime Time UTC)**:
  - **YouTube Shorts**: 3 slot/hari (`12:00`, `16:00`, `21:00 UTC`) dengan komentar jembatan otomatis ke episode Long aktif.
  - **YouTube Long**: 2x/minggu (**Rabu & Minggu pukul `15:00 UTC`**) agar antrean tetap sehat & view terkonsentrasi.
  - **Facebook Page Reels**: terjadwal otomatis di slot Prime Time berbeda (`allocate_facebook_schedule_ts`, nol tabrakan detik yang sama).
  - **Instagram Reels & Carousel**: Reels terbit tiap slot Prime Time; Carousel dibatasi minimum jarak **18 jam** (`min_gap_hours: 18`) agar tidak membanjiri feed berbarengan dengan Reels topik identik.
  - **Threads**: kutipan reflektif pendek + pertanyaan interaktif yang memicu balasan diskusi.
