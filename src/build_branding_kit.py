"""Compose pixel-exact unified branding assets for HabitSains featuring the 2D Host Mascot."""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from src.config_loader import resolve_font_path


BG_MIDNIGHT_EMERALD = (11, 24, 30)   # #0B181E
BG_RADIAL_TEAL = (20, 62, 74)        # #143E4A subtle glow behind mascot & typography
GOLD_ANTIQUE = (234, 179, 8)         # #EAB308
GOLD_SOFT = (244, 201, 93)           # #F4C95D
TEAL_CALM = (45, 212, 191)           # #2DD4BF
TEXT_LIGHT = (248, 250, 252)         # #F8FAFC
TEXT_MUTED = (203, 213, 225)         # #CBD5E1


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fp = resolve_font_path("bahnschrift.ttf" if bold else "segoeui.ttf", bold=bold)
    return ImageFont.truetype(fp, size=size) if fp else ImageFont.load_default()


def _draw_rub_el_hizb(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: tuple[int, int, int, int],
    width: int = 2,
) -> None:
    """Draw a delicate symmetric 8-point Islamic geometric star outline."""
    for angle_offset in (0.0, 45.0):
        pts = []
        for k in range(4):
            ang = math.radians(angle_offset + 45.0 + k * 90.0)
            pts.append((cx + radius * math.cos(ang), cy + radius * math.sin(ang)))
        draw.polygon(pts, outline=color, width=width)


def _is_transparent_sprite(img: Image.Image) -> bool:
    if img.mode not in ("RGBA", "LA"):
        return False
    rgba = img.convert("RGBA")
    corners = [
        rgba.getpixel((0, 0))[3],
        rgba.getpixel((rgba.width - 1, 0))[3],
        rgba.getpixel((0, rgba.height - 1))[3],
        rgba.getpixel((rgba.width - 1, rgba.height - 1))[3],
    ]
    return sum(1 for a in corners if a < 200) >= 3


def _build_mascot_avatar(mascot_png: Path, size: int = 1024) -> Image.Image:
    """Render the 2D Host Mascot into a midnight-emerald Islamic+Brain-Science circular portrait medallion."""
    sprite = Image.open(mascot_png).convert("RGBA")
    bbox = sprite.getbbox()
    if bbox:
        sprite = sprite.crop(bbox)

    # 1. Midnight-emerald radial gradient square backdrop
    small_s = 256
    grad_small = Image.new("RGB", (small_s, small_s), BG_MIDNIGHT_EMERALD)
    px = grad_small.load()
    c = small_s * 0.5
    max_r = math.hypot(c, c)
    for y in range(small_s):
        for x in range(small_s):
            d = math.hypot(x - c, y - (small_s * 0.48)) / (small_s * 0.52)
            glow = max(0.0, 1.0 - min(1.0, d)) ** 1.7
            vignette = max(0.78, 1.0 - 0.22 * (math.hypot(x - c, y - c) / max_r))
            r = int((BG_MIDNIGHT_EMERALD[0] + (BG_RADIAL_TEAL[0] - BG_MIDNIGHT_EMERALD[0]) * glow) * vignette)
            g = int((BG_MIDNIGHT_EMERALD[1] + (BG_RADIAL_TEAL[1] - BG_MIDNIGHT_EMERALD[1]) * glow) * vignette)
            b = int((BG_MIDNIGHT_EMERALD[2] + (BG_RADIAL_TEAL[2] - BG_MIDNIGHT_EMERALD[2]) * glow) * vignette)
            px[x, y] = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))

    canvas = grad_small.resize((size, size), Image.Resampling.BICUBIC).convert("RGBA")

    # 2. Delicate Rub el Hizb sacred geometry halo behind the 2D Host Mascot inside circle safe bounds
    halo = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(halo, "RGBA")
    cx, cy = size * 0.5, size * 0.5
    ring_r = size * 0.435
    hdraw.ellipse((cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r), fill=(13, 35, 44, 180))
    _draw_rub_el_hizb(hdraw, cx, cy, ring_r * 0.90, (*GOLD_SOFT, 48), width=max(2, size // 260))
    _draw_rub_el_hizb(hdraw, cx, cy, ring_r * 0.68, (*TEAL_CALM, 42), width=max(2, size // 320))
    canvas = Image.alpha_composite(canvas, halo)

    # 3. Scale & place mascot inside the circular medallion so head/smile/koko crescent shine even at 36px icons
    med_d = int(ring_r * 2)
    target_h = int(size * 0.77)
    scale = target_h / max(1, sprite.height)
    new_w = max(1, int(round(sprite.width * scale)))
    new_h = max(1, int(round(sprite.height * scale)))
    if new_w > int(size * 0.77):
        scale = int(size * 0.77) / max(1, sprite.width)
        new_w = max(1, int(round(sprite.width * scale)))
        new_h = max(1, int(round(sprite.height * scale)))

    resized = sprite.resize((new_w, new_h), Image.Resampling.LANCZOS)
    mascot_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mx = (size - new_w) // 2
    my = int(size * 0.145)
    mascot_layer.paste(resized, (mx, my), resized)

    # Clip cleanly inside the inner medallion circle so bottom edges look tailored & zero rectangular cut shows
    clip_mask = Image.new("L", (size, size), 0)
    cdraw = ImageDraw.Draw(clip_mask)
    inner_r = ring_r - max(4, size // 128)
    cdraw.ellipse((cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r), fill=255)
    clipped_mascot = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    clipped_mascot.paste(mascot_layer, (0, 0), clip_mask)
    canvas = Image.alpha_composite(canvas, clipped_mascot)

    # 4. Crisp antique-gold & calm-teal circular rim inside universal crop margin
    rim = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    rdraw = ImageDraw.Draw(rim, "RGBA")
    rdraw.ellipse(
        (cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r),
        outline=(*GOLD_SOFT, 235),
        width=max(3, size // 95),
    )
    in_ring = ring_r - max(6, size // 64)
    rdraw.ellipse(
        (cx - in_ring, cy - in_ring, cx + in_ring, cy + in_ring),
        outline=(*TEAL_CALM, 155),
        width=max(2, size // 180),
    )
    canvas = Image.alpha_composite(canvas, rim)
    return canvas.convert("RGB")


def _load_square_emblem(logo_src: Path, size: int = 1024) -> Image.Image:
    logo_img = Image.open(logo_src)
    if _is_transparent_sprite(logo_img):
        return _build_mascot_avatar(logo_src, size=size)
    rgb = logo_img.convert("RGB")
    side = min(rgb.width, rgb.height)
    left = (rgb.width - side) // 2
    top = (rgb.height - side) // 2
    return rgb.crop((left, top, left + side, top + side)).resize((size, size), Image.Resampling.LANCZOS)


def _build_editorial_backdrop(width: int, height: int) -> Image.Image:
    """Create a deep midnight-emerald (#0B181E) backdrop with subtle Islamic & neural filigree wings."""
    small_w, small_h = 320, max(120, round(320 * height / width))
    grad_small = Image.new("RGB", (small_w, small_h), BG_MIDNIGHT_EMERALD)
    px = grad_small.load()
    cx_s, cy_s = small_w * 0.5, small_h * 0.5
    max_r = math.hypot(cx_s, cy_s)
    for y in range(small_h):
        dy = (y - cy_s) / (small_h * 0.55)
        for x in range(small_w):
            dx = (x - cx_s) / (small_w * 0.65)
            d = math.hypot(dx, dy)
            glow = max(0.0, 1.0 - d) ** 1.8
            vignette = max(0.76, 1.0 - 0.24 * (math.hypot(x - cx_s, y - cy_s) / max_r))
            r = int((BG_MIDNIGHT_EMERALD[0] + (BG_RADIAL_TEAL[0] - BG_MIDNIGHT_EMERALD[0]) * glow * 0.85) * vignette)
            g = int((BG_MIDNIGHT_EMERALD[1] + (BG_RADIAL_TEAL[1] - BG_MIDNIGHT_EMERALD[1]) * glow * 0.90) * vignette)
            b = int((BG_MIDNIGHT_EMERALD[2] + (BG_RADIAL_TEAL[2] - BG_MIDNIGHT_EMERALD[2]) * glow * 0.90) * vignette)
            px[x, y] = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))

    canvas = grad_small.resize((width, height), Image.Resampling.BICUBIC).convert("RGBA")
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay, "RGBA")

    wing_r = min(width, height) * 0.34
    left_cx, right_cx = width * 0.08, width * 0.92
    cy = height * 0.50

    for wcx in (left_cx, right_cx):
        for mult, alpha in ((1.05, 22), (0.78, 30), (0.50, 24)):
            rad = wing_r * mult
            odraw.ellipse((wcx - rad, cy - rad, wcx + rad, cy + rad), outline=(*GOLD_ANTIQUE, alpha), width=2)
        _draw_rub_el_hizb(odraw, wcx, cy, wing_r * 0.92, (*GOLD_SOFT, 34), width=2)
        _draw_rub_el_hizb(odraw, wcx, cy, wing_r * 0.62, (*TEAL_CALM, 30), width=2)

    left_nodes = [
        (width * 0.04, height * 0.26),
        (width * 0.11, height * 0.34),
        (width * 0.17, height * 0.45),
        (width * 0.13, height * 0.60),
        (width * 0.05, height * 0.72),
        (width * 0.19, height * 0.70),
    ]
    right_nodes = [(width - x, y) for (x, y) in left_nodes]
    for nodes in (left_nodes, right_nodes):
        edges = ((0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (3, 5))
        for i, j in edges:
            odraw.line([nodes[i], nodes[j]], fill=(*TEAL_CALM, 42), width=2)
        for idx, (nx, ny) in enumerate(nodes):
            col = GOLD_SOFT if idx % 2 == 1 else TEAL_CALM
            rr = 7 if idx % 2 == 0 else 5
            odraw.ellipse((nx - rr - 4, ny - rr - 4, nx + rr + 4, ny + rr + 4), fill=(*col, 24))
            odraw.ellipse((nx - rr, ny - rr, nx + rr, ny + rr), fill=(*col, 130))

    line_y_top = int(height * 0.14)
    line_y_bot = int(height * 0.86)
    odraw.line([(int(width * 0.18), line_y_top), (int(width * 0.82), line_y_top)], fill=(*GOLD_SOFT, 26), width=1)
    odraw.line([(int(width * 0.18), line_y_bot), (int(width * 0.82), line_y_bot)], fill=(*GOLD_SOFT, 26), width=1)

    return Image.alpha_composite(canvas, overlay)


def _prepare_circular_emblem_badge(logo_sq: Image.Image, size: int) -> Image.Image:
    """Create a crisp circular badge of the HabitSains avatar/emblem."""
    # Crop slightly closer into the medallion center (discarding outer square padding) so the circular badge stays bold!
    inset = int(logo_sq.width * 0.06)
    trimmed = logo_sq.crop((inset, inset, logo_sq.width - inset, logo_sq.height - inset))
    base = trimmed.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")
    mask = Image.new("L", (size, size), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.ellipse((2, 2, size - 2, size - 2), fill=255)
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    badge.paste(base, (0, 0), mask)
    bdraw = ImageDraw.Draw(badge, "RGBA")
    bdraw.ellipse((2, 2, size - 2, size - 2), outline=(*GOLD_SOFT, 230), width=max(2, size // 64))
    bdraw.ellipse((6, 6, size - 6, size - 6), outline=(*TEAL_CALM, 145), width=max(1, size // 120))
    return badge


def _compose_brand_lockup(
    canvas: Image.Image,
    logo_sq: Image.Image,
    safe_w: int,
    safe_h: int,
    emblem_d: int,
    eyebrow_sz: int,
    title_sz: int,
    sub_sz: int,
    tag_sz: int,
) -> Image.Image:
    """Center the circular mascot emblem + HabitSains wordmark strictly inside `safe_w x safe_h`."""
    cw, ch = canvas.size
    draw = ImageDraw.Draw(canvas, "RGBA")

    f_eyebrow = _font(eyebrow_sz, bold=True)
    f_title = _font(title_sz, bold=True)
    f_sub = _font(sub_sz, bold=False)
    f_tag = _font(tag_sz, bold=True)

    eyebrow = "PROPHETIC HABITS  •  QUR'AN WISDOM  •  BRAIN SCIENCE"
    title = "HABITSAINS"
    sub = "Ancient Sunnah. Modern Brain Science."
    tag = "@HabitSains   •   DAILY SHORTS  •  DEEP DIVES WED & SUN"

    def _measure(txt: str, font: ImageFont.FreeTypeFont | ImageFont.ImageFont) -> tuple[int, int, int, int]:
        bb = draw.textbbox((0, 0), txt, font=font)
        return bb[2] - bb[0], bb[3] - bb[1], bb[0], bb[1]

    ew, eh, ex0, ey0 = _measure(eyebrow, f_eyebrow)
    tw, th, tx0, ty0 = _measure(title, f_title)
    sw, sh, sx0, sy0 = _measure(sub, f_sub)
    gw, gh, gx0, gy0 = _measure(tag, f_tag)
    max_text_w = max(ew, tw, sw, gw)

    gap_x = max(32, emblem_d // 5)
    lockup_w = emblem_d + gap_x + max_text_w
    pad_x = max(28, emblem_d // 5)
    pad_y = max(26, safe_h // 11)

    gap_y1 = max(14, eyebrow_sz // 2)
    gap_y2 = max(16, title_sz // 5)
    gap_y3 = max(18, sub_sz // 2)
    gap_y4 = max(16, tag_sz // 2)
    div_h = max(5, title_sz // 20)
    block_h = eh + gap_y1 + th + gap_y2 + div_h + gap_y3 + sh + gap_y4 + gh

    pill_w = min(safe_w - 16, lockup_w + pad_x * 2)
    pill_h = min(safe_h - 12, max(emblem_d, block_h) + pad_y * 2)
    pill_x0 = (cw - pill_w) // 2
    pill_y0 = (ch - pill_h) // 2
    pill_x1 = pill_x0 + pill_w
    pill_y1 = pill_y0 + pill_h

    scrim = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(scrim, "RGBA")
    sdraw.rounded_rectangle(
        (pill_x0, pill_y0, pill_x1, pill_y1),
        radius=max(24, pill_h // 10),
        fill=(8, 17, 22, 196),
        outline=(*GOLD_SOFT, 78),
        width=2,
    )
    canvas = Image.alpha_composite(canvas, scrim)
    draw = ImageDraw.Draw(canvas, "RGBA")

    content_x0 = (cw - lockup_w) // 2
    badge = _prepare_circular_emblem_badge(logo_sq, emblem_d)
    badge_y = (ch - emblem_d) // 2
    canvas.alpha_composite(badge, (content_x0, badge_y))

    tx = content_x0 + emblem_d + gap_x
    y = (ch - block_h) // 2
    draw.text((tx - ex0, y - ey0), eyebrow, font=f_eyebrow, fill=(*TEAL_CALM, 255))
    y += eh + gap_y1

    draw.text((tx - tx0 + 3, y - ty0 + 3), title, font=f_title, fill=(0, 0, 0, 215))
    draw.text((tx - tx0, y - ty0), title, font=f_title, fill=(*TEXT_LIGHT, 255))
    y += th + gap_y2

    div_w = min(260, max(140, tw // 3))
    draw.rounded_rectangle((tx, y, tx + div_w, y + div_h), radius=max(2, div_h // 2), fill=(*GOLD_ANTIQUE, 255))
    y += div_h + gap_y3

    draw.text((tx - sx0, y - sy0), sub, font=f_sub, fill=(*TEXT_MUTED, 255))
    y += sh + gap_y4

    draw.text((tx - gx0, y - gy0), tag, font=f_tag, fill=(*GOLD_SOFT, 240))
    return canvas


def build_kit(
    logo_src: Path,
    banner_bg_src: Path | str | None = None,
    out_dir: Path | None = None,
    alt_hook_src: Path | None = None,
) -> None:
    if out_dir is None:
        raise ValueError("out_dir is required")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Profile Picture / Logo (1024x1024 PNG) for YouTube, Instagram, Threads, and Facebook
    logo_sq = _load_square_emblem(logo_src, 1024)
    logo_sq.save(out_dir / "youtube_logo_1024x1024.png", format="PNG")
    logo_sq.save(out_dir / "habitsains_avatar_1024x1024.png", format="PNG")

    if alt_hook_src and alt_hook_src.exists():
        alt_sq = _load_square_emblem(alt_hook_src, 1024)
        alt_sq.save(out_dir / "habitsains_avatar_hook_1024x1024.png", format="PNG")

    # 2. Video Subscribe Watermark (150x150 transparent circular PNG)
    wm_out = _prepare_circular_emblem_badge(logo_sq, 150)
    wm_out.save(out_dir / "youtube_watermark_150x150.png", format="PNG")

    # 3. YouTube Channel Banner (2560x1440 PNG + <2MB JPG for API upload; strict 1546x423 safe zone)
    use_external_bg = (
        banner_bg_src is not None
        and str(banner_bg_src).strip().lower() not in ("", "auto", "none")
        and Path(banner_bg_src).exists()
    )
    if use_external_bg:
        bg = Image.open(Path(banner_bg_src)).convert("RGB")
        bw, bh = 2560, 1440
        src_r, dst_r = bg.width / bg.height, bw / bh
        if src_r > dst_r:
            nw = int(bg.height * dst_r)
            bg = bg.crop(((bg.width - nw) // 2, 0, (bg.width + nw) // 2, bg.height))
        else:
            nh = int(bg.width / dst_r)
            bg = bg.crop((0, (bg.height - nh) // 2, bg.width, (bg.height + nh) // 2))
        yt_canvas = bg.resize((bw, bh), Image.Resampling.LANCZOS).convert("RGBA")
    else:
        yt_canvas = _build_editorial_backdrop(2560, 1440)

    yt_banner = _compose_brand_lockup(
        canvas=yt_canvas,
        logo_sq=logo_sq,
        safe_w=1500,
        safe_h=400,
        emblem_d=270,
        eyebrow_sz=26,
        title_sz=104,
        sub_sz=38,
        tag_sz=25,
    ).convert("RGB")
    yt_banner.save(out_dir / "youtube_banner_2560x1440.png", format="PNG")
    yt_banner.save(out_dir / "youtube_banner_2560x1440.jpg", format="JPEG", quality=92, optimize=True)

    # 4. Facebook Page Cover (1640x624 PNG = 2x 820x312 desktop + safe mobile crop)
    fb_canvas = _build_editorial_backdrop(1640, 624)
    fb_cover = _compose_brand_lockup(
        canvas=fb_canvas,
        logo_sq=logo_sq,
        safe_w=1220,
        safe_h=370,
        emblem_d=230,
        eyebrow_sz=21,
        title_sz=86,
        sub_sz=32,
        tag_sz=21,
    ).convert("RGB")
    fb_cover.save(out_dir / "facebook_cover_1640x624.png", format="PNG")
    print("HabitSains 2D Host Mascot Branding Kit built cleanly in:", out_dir)


if __name__ == "__main__":
    arg1 = Path(sys.argv[1])
    if len(sys.argv) >= 4:
        arg2: Path | str | None = sys.argv[2]
        arg3 = Path(sys.argv[3])
    else:
        arg2 = "auto"
        arg3 = Path(sys.argv[2])
    hook_cand = arg1.parent / "pose_hook.png"
    build_kit(arg1, arg2, arg3, alt_hook_src=hook_cand if hook_cand.exists() and hook_cand != arg1 else None)
