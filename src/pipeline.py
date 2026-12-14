from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from src.analytics_engine import choose_next_visual_styles
from src.config_loader import get_project_paths, load_config, slugify
from src.ideation import load_history, select_topic
from src.media_assets import (
    generate_carousel_slides,
    generate_episode_flux_art_pack,
    generate_long_scene_images,
    generate_short_scene_images,
    generate_youtube_thumbnail,
)
from src.publisher import publish_all_platforms, send_report_notification
from src.reporter import generate_publish_report
from src.scheduler_state import should_produce_youtube_long
from src.scriptwriter import generate_content_blueprint
from src.video_builder import build_video_from_scenes
from src.voiceover import generate_voiceover_bundle


WIB = timezone(timedelta(hours=7))


def _write_social_captions_md(blueprint: dict[str, Any], out_file: Path) -> None:
    carousel = blueprint.get("carousel_social", {})
    shorts = blueprint.get("shorts_reels_tiktok", {})
    lines = [
        f"# Copywriting Semua Platform — {blueprint['meta']['topic']}",
        "",
        "## Instagram Carousel",
        carousel.get("caption_instagram", ""),
        "",
        "## LinkedIn",
        carousel.get("caption_linkedin", ""),
        "",
        "## X (Thread)",
        *[f"{i}. {t}" for i, t in enumerate(carousel.get("thread_x", []), start=1)],
        "",
        "## Threads",
        carousel.get("post_threads", ""),
        "",
        "## Facebook",
        carousel.get("post_facebook", ""),
        "",
        "## TikTok",
        shorts.get("caption_tiktok", ""),
        "",
        "## Instagram Reels",
        shorts.get("caption_ig_reels", ""),
        "",
        "## YouTube Shorts",
        shorts.get("caption_yt_shorts", ""),
    ]
    out_file.write_text("\n".join(lines), encoding="utf-8")


def run_pipeline(
    topic: str | None = None,
    angle: str | None = None,
    brief_path: Path | None = None,
    custom_assets_dir: Path | None = None,
    config_path: Path | None = None,
    publish_mode: str | None = None,
    visual_style: str | None = None,
    skip_video: bool = False,
    force_long: bool = False,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    paths = get_project_paths()
    config = load_config(config_path=config_path, project_root=paths.root)
    if visual_style:
        config.setdefault("video", {})["engine_mode"] = visual_style
    effective_mode = publish_mode or config.get("publishing", {}).get("default_mode", "draft")

    # Select topic & active Pillar FIRST so visual style can rotate distinctly per Pillar!
    # Anti-Rancu lock: if user explicitly overrides --visual-style to one of the 6 locked Islamic engines,
    # automatically lock topic & script selection to that exact matching Pillar!
    preferred_pillar: str | None = None
    if visual_style and visual_style != "hybrid_cozy_3dpov":
        for _p in ((config.get("content_pillars") or {}).get("rotation") or []):
            if isinstance(_p, dict) and (
                _p.get("visual_style_short") == visual_style or _p.get("visual_style_long") == visual_style
            ):
                preferred_pillar = str(_p.get("id"))
                break

    print("[1/7] Riset & pemilihan topik...", flush=True)
    sched_state_file = paths.output_dir / "schedule_state.json"
    if topic or force_long or effective_mode == "dry-run":
        produce_long, long_reason = True, "explicit_or_dry_run"
    else:
        produce_long, long_reason = should_produce_youtube_long(
            sched_state_file, config=config, force_long=force_long
        )
    prefer_long_guide = bool(produce_long and not topic and not preferred_pillar)
    idea = select_topic(
        config=config,
        history_file=paths.history_file,
        manual_topic=topic,
        manual_angle=angle,
        preferred_pillar=preferred_pillar,
        prefer_long_guide=prefer_long_guide,
    )

    vid_cfg = config.setdefault("video", {})
    base_mode = str(vid_cfg.get("engine_mode", "hybrid_cozy_3dpov")).lower().strip()
    pillar_map = {
        str(p.get("id")): p
        for p in ((config.get("content_pillars") or {}).get("rotation") or [])
        if isinstance(p, dict) and p.get("id")
    }
    active_pillar_cfg = pillar_map.get(getattr(idea, "pillar", ""), {})

    if base_mode == "hybrid_cozy_3dpov" and bool(vid_cfg.get("pillar_visual_styles", True)) and active_pillar_cfg:
        opt_long = str(active_pillar_cfg.get("visual_style_long") or "cozy_diorama").strip()
        opt_short = str(active_pillar_cfg.get("visual_style_short") or "pov_3d_toon").strip()
        opt_reason = f"pillar_style:{idea.pillar}"
        vid_cfg.setdefault("youtube_long", {})["engine_mode"] = opt_long
        vid_cfg.setdefault("shorts", {})["engine_mode"] = opt_short
        print(
            f"[0/7] Gaya Visual Per-Pillar aktif ({idea.pillar_label}) -> Long={opt_long}, Shorts={opt_short}",
            flush=True,
        )
    elif base_mode == "hybrid_cozy_3dpov" and bool(vid_cfg.get("auto_optimize_style", False)):
        hist_len = len(load_history(paths.history_file))
        opt_long, opt_short, opt_reason = choose_next_visual_styles(
            paths.output_dir / "analytics_insights.json", hist_len, config
        )
        vid_cfg.setdefault("youtube_long", {})["engine_mode"] = opt_long
        vid_cfg.setdefault("shorts", {})["engine_mode"] = opt_short
        print(f"[0/7] Visual Style Optimizer aktif -> Long={opt_long}, Shorts={opt_short} ({opt_reason})", flush=True)
    elif base_mode == "hybrid_cozy_3dpov":
        opt_long, opt_short, opt_reason = "cozy_diorama", "pov_3d_toon", "hybrid_default"
    else:
        opt_long, opt_short, opt_reason = base_mode, base_mode, "manual_override"

    print(f"[2/7] Menyusun Master Script & Repurpose multi-format untuk: {idea.topic}", flush=True)
    blueprint = generate_content_blueprint(
        idea=idea,
        config=config,
        brief_override_path=brief_path,
        include_long=produce_long,
    )
    blueprint.setdefault("meta", {})["visual_style_long"] = opt_long
    blueprint["meta"]["visual_style_short"] = opt_short
    blueprint["meta"]["visual_style_reason"] = opt_reason

    blueprint["meta"]["youtube_long_skipped_rhythm"] = not produce_long
    print(f"[2/7] Ritme YouTube Long: produce_long={produce_long} ({long_reason})", flush=True)

    stamp = datetime.now(WIB).strftime("%Y-%m-%d_%H%M%S")
    run_slug = slugify(blueprint["meta"]["topic"], max_length=36)
    run_id = f"{stamp}_{run_slug}"
    run_dir = paths.output_dir / run_id
    yt_long_dir = run_dir / "youtube_long"
    shorts_dir = run_dir / "shorts_reels_tiktok"
    carousel_dir = run_dir / "carousel_social"
    for d in (yt_long_dir, shorts_dir, carousel_dir):
        d.mkdir(parents=True, exist_ok=True)

    (run_dir / "brief_and_scripts.json").write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")
    (yt_long_dir / "metadata.json").write_text(json.dumps(blueprint.get("youtube_long", {}), ensure_ascii=False, indent=2), encoding="utf-8")
    (shorts_dir / "metadata.json").write_text(json.dumps(blueprint.get("shorts_reels_tiktok", {}), ensure_ascii=False, indent=2), encoding="utf-8")
    (carousel_dir / "metadata.json").write_text(json.dumps(blueprint.get("carousel_social", {}), ensure_ascii=False, indent=2), encoding="utf-8")
    _write_social_captions_md(blueprint, carousel_dir / "captions_all_platforms.md")

    print("[3/7] Membuat aset visual (Fresh FLUX Art Pack, Thumbnail 16:9, Scene 16:9 & 9:16, Carousel 5 slide 4:5)...", flush=True)
    flux_art_pack = generate_episode_flux_art_pack(
        topic_meta=blueprint.get("meta"),
        scenes_meta=blueprint.get("shorts_reels_tiktok", {}).get("scenes") or blueprint.get("youtube_long", {}).get("scenes"),
        out_dir=run_dir / "_flux_art",
        config=config,
    )
    if flux_art_pack:
        blueprint.setdefault("meta", {})["fresh_art_paths"] = {k: str(v) for k, v in flux_art_pack.items()}
        blueprint["meta"]["fresh_art_source"] = "cloudflare_flux"
        print(f"[3/7] Fresh Cloudflare FLUX Art Pack siap ({len(flux_art_pack)} ilustrasi unik episode ini).", flush=True)

    thumb_bg = None
    if custom_assets_dir and custom_assets_dir.exists():
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            cand = custom_assets_dir / f"thumbnail_bg{ext}"
            if cand.exists():
                thumb_bg = cand
                break
    thumb_path = generate_youtube_thumbnail(blueprint, config, yt_long_dir / "thumbnail.png", custom_bg=thumb_bg)
    # Programmatic video engines (Studio v10-v16 Islamic modes & 3D POV) already consume the fresh 3-art FLUX pack
    # directly inside HTML5 Canvas; avoid 10 redundant legacy scene FLUX calls when those engines are active!
    _prog_modes = {
        "islamic_nature_transform", "islamic_luminous_sky", "islamic_paper_craft",
        "islamic_gold_visualizer", "islamic_particle_map", "islamic_cinematic_metaphor",
        "islamic_science_qa_3d", "pov_3d_toon", "cozy_diorama", "minimal_line_story",
    }
    _scene_img_cfg = config
    if opt_long in _prog_modes and opt_short in _prog_modes:
        _scene_img_cfg = dict(config)
        _scene_img_cfg["ai"] = {**dict(config.get("ai") or {}), "use_cloudflare_flux": False}
    long_scene_imgs = (
        generate_long_scene_images(blueprint, _scene_img_cfg, yt_long_dir / "scenes", custom_assets_dir=custom_assets_dir)
        if produce_long
        else []
    )
    short_scene_imgs = generate_short_scene_images(blueprint, _scene_img_cfg, shorts_dir / "scenes", custom_assets_dir=custom_assets_dir)
    carousel_slides = generate_carousel_slides(blueprint, config, carousel_dir, custom_assets_dir=custom_assets_dir)

    print("[4/7] Memproduksi neural voiceover (Edge TTS) & subtitle .SRT sinkron...", flush=True)
    long_audio = (
        generate_voiceover_bundle(blueprint["youtube_long"]["scenes"], yt_long_dir, config, is_short=False)
        if produce_long
        else None
    )
    short_audio = generate_voiceover_bundle(blueprint["shorts_reels_tiktok"]["scenes"], shorts_dir, config, is_short=True)

    long_video_info: dict[str, Any] = {"skipped_rhythm": True} if not produce_long else {}
    short_video_info: dict[str, Any] = {}
    long_video_path = yt_long_dir / "video_16x9.mp4"
    short_video_path = shorts_dir / "video_9x16.mp4"

    if not skip_video:
        print("[5/7] Merender True Motion Video 30fps (Shorts 9:16" + (" + YouTube Long 16:9" if produce_long else "") + ")...", flush=True)
        if produce_long and long_audio is not None:
            long_video_info = build_video_from_scenes(
                long_scene_imgs,
                long_audio,
                long_video_path,
                config,
                is_short=False,
                scenes_meta=blueprint["youtube_long"]["scenes"],
                topic_meta=blueprint.get("meta"),
            )
        short_video_info = build_video_from_scenes(
            short_scene_imgs,
            short_audio,
            short_video_path,
            config,
            is_short=True,
            scenes_meta=blueprint["shorts_reels_tiktok"]["scenes"],
            pov_episode=blueprint.get("shorts_reels_tiktok", {}).get("pov_3d_episode"),
            topic_meta=blueprint.get("meta"),
        )
    else:
        print("[5/7] Melewati render video (--skip-video aktif).", flush=True)

    assets: dict[str, Any] = {
        "youtube_long": {
            "thumbnail_path": str(thumb_path),
            "scene_images": [str(p) for p in long_scene_imgs],
            "audio_path": long_audio.master_audio_path if long_audio else "",
            "audio_duration_sec": round(long_audio.total_duration_sec, 2) if long_audio else 0.0,
            "voice": long_audio.voice if long_audio else "",
            "srt_path": long_audio.srt_path if long_audio else "",
            "video_path": str(long_video_path) if (produce_long and long_video_path.exists()) else "",
            "video_info": long_video_info,
        },
        "shorts_reels_tiktok": {
            "scene_images": [str(p) for p in short_scene_imgs],
            "audio_path": short_audio.master_audio_path,
            "audio_duration_sec": round(short_audio.total_duration_sec, 2),
            "voice": short_audio.voice,
            "srt_path": short_audio.srt_path,
            "video_path": str(short_video_path) if short_video_path.exists() else "",
            "video_info": short_video_info,
        },
        "carousel_social": {
            "slide_paths": [str(p) for p in carousel_slides],
            "captions_md": str(carousel_dir / "captions_all_platforms.md"),
        },
    }

    print(f"[6/7] Menjalankan publisher multi-platform (mode={effective_mode})...", flush=True)
    publish_summary = publish_all_platforms(
        blueprint=blueprint,
        assets=assets,
        run_dir=run_dir,
        config=config,
        project_root=paths.root,
        publish_mode=effective_mode,
        include_long=produce_long,
    )

    elapsed = time.perf_counter() - t0
    print("[7/7] Membuat laporan detail PUBLISH_REPORT.md & report.json...", flush=True)
    report_md, report_json, report_data = generate_publish_report(
        run_id=run_id,
        run_dir=run_dir,
        blueprint=blueprint,
        assets=assets,
        publish_summary=publish_summary,
        elapsed_sec=elapsed,
        history_file=paths.history_file,
    )
    notified = send_report_notification(report_data, report_md)
    report_data["notification_sent"] = notified

    print("\n=== PIPELINE SELESAI ===", flush=True)
    print(json.dumps({
        "run_id": run_id,
        "topic": blueprint["meta"]["topic"],
        "publish_mode": effective_mode,
        "qa_passed_all": report_data["qa_passed_all"],
        "counts": publish_summary["counts"],
        "report_md": str(report_md),
        "run_dir": str(run_dir),
    }, ensure_ascii=False, indent=2), flush=True)

    return report_data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Content Automation Studio — End-to-End Pipeline")
    parser.add_argument("--topic", type=str, default=None, help="Topik konten manual (kosongkan untuk riset tren otomatis)")
    parser.add_argument("--angle", type=str, default=None, help="Sudut pandang / angle konten")
    parser.add_argument("--brief", type=str, default=None, help="Path ke file JSON blueprint buatan Antigravity/manual")
    parser.add_argument("--custom-assets", type=str, default=None, help="Folder gambar custom (thumbnail_bg.png, long_scene_1.png, dll.)")
    parser.add_argument("--config", type=str, default=None, help="Path ke file channel_config.yaml")
    parser.add_argument(
        "--publish-mode",
        type=str,
        choices=["dry-run", "draft", "scheduled", "publish"],
        default=None,
        help="Mode publikasi: dry-run (simulasi), draft (auto-draft), scheduled (antre beda tanggal YT + US Prime Time sosmed), publish (langsung publik)",
    )
    parser.add_argument(
        "--visual-style",
        type=str,
        choices=[
            "hybrid_cozy_3dpov",
            "islamic_nature_transform",
            "islamic_luminous_sky",
            "islamic_paper_craft",
            "islamic_gold_visualizer",
            "islamic_particle_map",
            "islamic_cinematic_metaphor",
            "pov_3d_toon",
            "cozy_diorama",
            "minimal_line_story",
            "cinema_broll_html",
            "flat_vector_2d",
            "motion_hybrid",
            "ken_burns_images",
        ],
        default=None,
        help="Override gaya visual video (default dari config/channel_config.yaml)",
    )
    parser.add_argument("--skip-video", action="store_true", help="Lewati tahap render MP4 FFmpeg")
    parser.add_argument("--force-long", action="store_true", help="Paksa produksi & upload YouTube Long 16:9 di run ini")
    args = parser.parse_args(argv)

    run_pipeline(
        topic=args.topic,
        angle=args.angle,
        brief_path=Path(args.brief).resolve() if args.brief else None,
        custom_assets_dir=Path(args.custom_assets).resolve() if args.custom_assets else None,
        config_path=Path(args.config).resolve() if args.config else None,
        publish_mode=args.publish_mode,
        visual_style=args.visual_style,
        skip_video=args.skip_video,
        force_long=args.force_long,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
