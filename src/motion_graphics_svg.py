from __future__ import annotations

import html
from typing import Any


VALID_MOTION_GRAPHIC_KINDS: tuple[str, ...] = (
    "rajab_seed_arc",
    "one_third_pie",
    "posture_cool_down",
    "brain_wave_calm",
    "focus_battery_charge",
    "four_pillar_map",
    "needle_ocean",
    "before_after_cards",
)


def _esc_svg(val: Any) -> str:
    return html.escape(str(val or "").strip(), quote=True)


def _short_chip_label(val: Any, fallback: str, max_chars: int = 20) -> str:
    txt = " ".join(str(val or "").replace("->", "→").split()).strip()
    if not txt:
        return fallback
    if len(txt) <= max_chars:
        return txt.upper()
    words = txt.split()
    out: list[str] = []
    cur = 0
    for w in words:
        nxt = cur + len(w) + (1 if out else 0)
        if nxt > max_chars:
            break
        out.append(w)
        cur = nxt
    return (" ".join(out) if out else txt[:max_chars]).upper()


def resolve_motion_graphic_kind(
    story_acts: dict[str, Any] | None,
    dalil: dict[str, Any] | None = None,
) -> str:
    """Resolve core-concept SVG motion graphic archetype deterministically across all 61 topics."""
    acts = story_acts if isinstance(story_acts, dict) else {}
    d = dalil if isinstance(dalil, dict) else {}
    haystack = " ".join(
        [
            str(d.get("topic") or ""),
            str(d.get("citation") or ""),
            str(acts.get("hook_kicker") or ""),
            str(acts.get("after_label") or ""),
            str(acts.get("stat_badge") or ""),
            str(acts.get("core_lesson") or ""),
        ]
    ).lower()

    if any(
        k in haystack
        for k in ("rajab", "sha'ban", "shaban", "60-day", "60 day", "ramadan", "sacred month", "3197", "9:36", "2357")
    ):
        return "rajab_seed_arc"

    hook_vis = str(acts.get("hook_visual") or "").strip().lower()
    if hook_vis == "needle_ocean" or any(k in haystack for k in ("needle", "ocean", "2577", "21:87", "yunus")):
        return "needle_ocean"

    expl_vis = str(acts.get("explainer_visual") or "").strip().lower()
    if expl_vis in (
        "one_third_pie",
        "posture_cool_down",
        "four_pillar_map",
        "brain_wave_calm",
        "focus_battery_charge",
    ):
        return expl_vis

    return "before_after_cards"


def build_act3_motion_graphic_svg(
    kind: str,
    before_lbl: str,
    after_lbl: str,
    stat_badge: str,
    accent: str,
    accent2: str,
    is_short: bool = True,
) -> str:
    """Build crisp, high-contrast, CPU-safe Act 3 SVG + CSS 3D Depth motion graphic markup."""
    k = kind if kind in VALID_MOTION_GRAPHIC_KINDS else "before_after_cards"
    ac1 = _esc_svg(accent or "#F59E0B")
    ac2 = _esc_svg(accent2 or "#34D399")
    b_chip = _esc_svg(_short_chip_label(before_lbl, "NOISY STATE", 20))
    a_chip = _esc_svg(_short_chip_label(after_lbl, "SUNNAH SHIFT", 20))
    s_chip = _esc_svg(_short_chip_label(stat_badge, "CALM CLARITY", 28))

    if k == "rajab_seed_arc":
        svg_inner = f"""
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="{ac1}" stroke-width="3"/>
        <text x="420" y="40" text-anchor="middle" fill="#FDE68A" font-size="23" font-weight="900" letter-spacing="1.6">DAY 1 → DAY 60 • STEADY GROWTH</text>
        <path d="M 155 186 Q 420 56 685 186" fill="none" stroke="#1E293B" stroke-width="10" stroke-linecap="round"/>
        <path id="mgArcPath" d="M 155 186 Q 420 56 685 186" fill="none" stroke="{ac1}" stroke-width="8" stroke-linecap="round"/>
        <circle id="mgNode1" cx="155" cy="186" r="24" fill="#0F172A" stroke="#F59E0B" stroke-width="4"/>
        <ellipse id="mgSeed" cx="155" cy="190" rx="10" ry="7" fill="#FBBF24"/>
        <path id="mgSprout" d="M 155 186 Q 155 170 166 164 M 155 186 Q 145 174 142 168" fill="none" stroke="#34D399" stroke-width="4" stroke-linecap="round"/>
        <circle id="mgNode2" cx="420" cy="121" r="28" fill="#0F172A" stroke="#34D399" stroke-width="4"/>
        <path id="mgStem" d="M 420 138 L 420 105 M 420 122 Q 436 112 438 104 M 420 126 Q 404 116 402 108" fill="none" stroke="#34D399" stroke-width="4.5" stroke-linecap="round"/>
        <circle id="mgHalo" cx="685" cy="186" r="40" fill="rgba(250,204,21,0.20)" stroke="{ac2}" stroke-width="2.5"/>
        <circle id="mgNode3" cx="685" cy="186" r="28" fill="#0F172A" stroke="#FDE68A" stroke-width="4.5"/>
        <g id="mgBloom">
          <path d="M 692 172 A 14 14 0 1 0 701 195 A 11 11 0 1 1 692 172 Z" fill="#FDE68A"/>
          <circle cx="674" cy="176" r="4" fill="#34D399"/>
          <circle cx="696" cy="182" r="3.5" fill="#F59E0B"/>
        </g>
        <text x="155" y="242" text-anchor="middle" fill="#FDE68A" font-size="24" font-weight="900">RAJAB</text>
        <text x="420" y="242" text-anchor="middle" fill="#6EE7B7" font-size="24" font-weight="900">SHA'BAN</text>
        <text x="685" y="242" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">RAMADAN</text>
        """
    elif k == "one_third_pie":
        # Circle circumference at r=84 is ~527.79; one-third ~175.93
        svg_inner = f"""
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="{ac1}" stroke-width="3"/>
        <text x="580" y="44" text-anchor="middle" fill="#FDE68A" font-size="23" font-weight="900" letter-spacing="1.4">SUNNAH STOMACH BALANCE</text>
        <circle cx="220" cy="142" r="84" fill="#0F172A" stroke="#1E293B" stroke-width="34"/>
        <g transform="rotate(-90 220 142)">
          <circle id="mgPieFood" cx="220" cy="142" r="84" fill="none" stroke="#F59E0B" stroke-width="34" stroke-dasharray="176 528" stroke-linecap="butt"/>
        </g>
        <g transform="rotate(30 220 142)">
          <circle id="mgPieWater" cx="220" cy="142" r="84" fill="none" stroke="#38BDF8" stroke-width="34" stroke-dasharray="176 528" stroke-linecap="butt"/>
        </g>
        <g transform="rotate(150 220 142)">
          <circle id="mgPieBreath" cx="220" cy="142" r="84" fill="none" stroke="#34D399" stroke-width="34" stroke-dasharray="176 528" stroke-linecap="butt"/>
        </g>
        <circle cx="220" cy="142" r="54" fill="#080F1C" stroke="rgba(255,255,255,0.22)" stroke-width="2"/>
        <text id="mgPieCenter" x="220" y="152" text-anchor="middle" fill="#FFFFFF" font-size="30" font-weight="900">1/3</text>
        <g id="mgLeg1">
          <rect x="380" y="68" width="404" height="50" rx="14" fill="#1E293B" stroke="#F59E0B" stroke-width="2.5"/>
          <circle cx="412" cy="93" r="11" fill="#F59E0B"/>
          <text x="438" y="102" fill="#FFFFFF" font-size="25" font-weight="900">1/3 FOOD • STOP EARLY</text>
        </g>
        <g id="mgLeg2">
          <rect x="380" y="130" width="404" height="50" rx="14" fill="#1E293B" stroke="#38BDF8" stroke-width="2.5"/>
          <circle cx="412" cy="155" r="11" fill="#38BDF8"/>
          <text x="438" y="164" fill="#FFFFFF" font-size="25" font-weight="900">1/3 WATER • CLEAN HYDRATION</text>
        </g>
        <g id="mgLeg3">
          <rect x="380" y="192" width="404" height="50" rx="14" fill="#1E293B" stroke="#34D399" stroke-width="2.5"/>
          <circle cx="412" cy="217" r="11" fill="#34D399"/>
          <text x="438" y="226" fill="#FFFFFF" font-size="25" font-weight="900">1/3 BREATH • SHARP FOCUS</text>
        </g>
        """
    elif k == "posture_cool_down":
        svg_inner = f"""
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="#38BDF8" stroke-width="3"/>
        <text x="420" y="42" text-anchor="middle" fill="#7DD3FC" font-size="24" font-weight="900" letter-spacing="1.5">HEAT DROPS FAST • COOL RESET</text>
        <rect x="92" y="64" width="42" height="148" rx="21" fill="#1E293B" stroke="#E2E8F0" stroke-width="3"/>
        <rect id="mgHeatFill" x="100" y="72" width="26" height="132" rx="13" fill="#FB7185"/>
        <rect id="mgCoolFill" x="100" y="114" width="26" height="90" rx="13" fill="#38BDF8"/>
        <circle cx="113" cy="214" r="24" fill="#38BDF8" stroke="#FFFFFF" stroke-width="3"/>
        <text x="166" y="100" fill="#FCA5A5" font-size="23" font-weight="900">SURGE HEAT</text>
        <text x="166" y="196" fill="#7DD3FC" font-size="23" font-weight="900">COOL STATE</text>
        <g id="mgCoolArrow">
          <path d="M 380 86 L 380 182 M 356 158 L 380 186 L 404 158" fill="none" stroke="#38BDF8" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <path id="mgDrop1" d="M 455 74 Q 470 96 455 110 Q 440 96 455 74 Z" fill="#7DD3FC"/>
        <path id="mgDrop2" d="M 495 104 Q 510 126 495 140 Q 480 126 495 104 Z" fill="#34D399"/>
        <path id="mgDrop3" d="M 465 148 Q 480 170 465 184 Q 450 170 465 148 Z" fill="#38BDF8"/>
        <rect x="536" y="68" width="264" height="146" rx="20" fill="#0F172A" stroke="#34D399" stroke-width="3"/>
        <path id="mgCoolWave" d="M 558 134 Q 596 96 634 134 T 710 134 T 778 134" fill="none" stroke="#34D399" stroke-width="6" stroke-linecap="round"/>
        <text x="668" y="188" text-anchor="middle" fill="#6EE7B7" font-size="24" font-weight="900">30S CALM DOWN</text>
        """
    elif k == "brain_wave_calm":
        svg_inner = f"""
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="{ac1}" stroke-width="3"/>
        <text x="218" y="46" text-anchor="middle" fill="#FCA5A5" font-size="24" font-weight="900" letter-spacing="1.4">▲ RACING NOISE</text>
        <text x="622" y="46" text-anchor="middle" fill="#6EE7B7" font-size="24" font-weight="900" letter-spacing="1.4">▼ CALM CLARITY</text>
        <line x1="36" y1="142" x2="804" y2="142" stroke="rgba(148,163,184,0.28)" stroke-width="2"/>
        <line id="mgWaveMid" x1="420" y1="54" x2="420" y2="232" stroke="#FDE68A" stroke-width="3" stroke-dasharray="8 8"/>
        <path id="mgWaveStress" d="M 38 142 L 66 76 L 94 206 L 124 80 L 154 202 L 184 74 L 214 208 L 244 82 L 274 200 L 304 92 L 334 190 L 364 114 L 414 142" fill="none" stroke="#FB7185" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
        <circle id="mgCalmRing1" cx="622" cy="142" r="56" fill="none" stroke="rgba(52,211,153,0.34)" stroke-width="2.5"/>
        <circle id="mgCalmRing2" cx="622" cy="142" r="36" fill="none" stroke="rgba(253,230,138,0.40)" stroke-width="2.5"/>
        <path id="mgWaveCalm" d="M 426 142 Q 478 104 530 142 T 634 142 T 738 142 T 802 142" fill="none" stroke="#34D399" stroke-width="6.5" stroke-linecap="round"/>
        <text x="420" y="246" text-anchor="middle" fill="#FDE68A" font-size="23" font-weight="900">{s_chip}</text>
        """
    elif k == "focus_battery_charge":
        svg_inner = f"""
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="{ac2}" stroke-width="3"/>
        <text x="420" y="42" text-anchor="middle" fill="#FDE68A" font-size="24" font-weight="900" letter-spacing="1.4">DAILY ENERGY &amp; STEADY FOCUS</text>
        <rect x="64" y="76" width="296" height="122" rx="20" fill="#0F172A" stroke="#E2E8F0" stroke-width="4.5"/>
        <rect x="360" y="114" width="18" height="46" rx="6" fill="#E2E8F0"/>
        <rect id="mgCell1" x="80" y="92" width="58" height="90" rx="10" fill="#F59E0B"/>
        <rect id="mgCell2" x="148" y="92" width="58" height="90" rx="10" fill="#FACC15"/>
        <rect id="mgCell3" x="216" y="92" width="58" height="90" rx="10" fill="#34D399"/>
        <rect id="mgCell4" x="284" y="92" width="58" height="90" rx="10" fill="#2DD4BF"/>
        <text x="212" y="236" text-anchor="middle" fill="#6EE7B7" font-size="24" font-weight="900">100% CHARGED</text>
        <rect x="422" y="76" width="356" height="122" rx="20" fill="#0F172A" stroke="#334155" stroke-width="2.5"/>
        <path id="mgGrowthPath" d="M 450 174 Q 534 166 604 134 T 744 96" fill="none" stroke="{ac1}" stroke-width="7" stroke-linecap="round"/>
        <circle id="mgPeakStar" cx="744" cy="96" r="14" fill="#34D399" stroke="#FFFFFF" stroke-width="3"/>
        <text x="600" y="236" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">{a_chip}</text>
        """
    elif k == "four_pillar_map":
        svg_inner = f"""
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="{ac1}" stroke-width="3"/>
        <line id="mgRay1" x1="420" y1="135" x2="210" y2="78" stroke="#38BDF8" stroke-width="4"/>
        <line id="mgRay2" x1="420" y1="135" x2="630" y2="78" stroke="#F59E0B" stroke-width="4"/>
        <line id="mgRay3" x1="420" y1="135" x2="210" y2="198" stroke="#A78BFA" stroke-width="4"/>
        <line id="mgRay4" x1="420" y1="135" x2="630" y2="198" stroke="#34D399" stroke-width="4"/>
        <g id="mgPillar1">
          <rect x="44" y="44" width="276" height="64" rx="16" fill="#0F172A" stroke="#38BDF8" stroke-width="3"/>
          <text x="182" y="85" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">01 • FAITH TRIAL</text>
        </g>
        <g id="mgPillar2">
          <rect x="520" y="44" width="276" height="64" rx="16" fill="#0F172A" stroke="#F59E0B" stroke-width="3"/>
          <text x="658" y="85" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">02 • WEALTH TRAP</text>
        </g>
        <g id="mgPillar3">
          <rect x="44" y="164" width="276" height="64" rx="16" fill="#0F172A" stroke="#A78BFA" stroke-width="3"/>
          <text x="182" y="205" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">03 • PRIDE &amp; KNOWLEDGE</text>
        </g>
        <g id="mgPillar4">
          <rect x="520" y="164" width="276" height="64" rx="16" fill="#0F172A" stroke="#34D399" stroke-width="3"/>
          <text x="658" y="205" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">04 • POWER &amp; JUSTICE</text>
        </g>
        <g id="mgCompassHub">
          <circle cx="420" cy="135" r="44" fill="#1E293B" stroke="#FDE68A" stroke-width="4.5"/>
          <polygon points="420,99 432,135 420,171 408,135" fill="#FDE68A"/>
          <circle cx="420" cy="135" r="9" fill="#0F172A"/>
        </g>
        """
    elif k == "needle_ocean":
        svg_inner = f"""
        <defs>
          <clipPath id="mgOceanClip">
            <rect x="16" y="16" width="808" height="238" rx="20"/>
          </clipPath>
        </defs>
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="#2DD4BF" stroke-width="3"/>
        <text x="420" y="44" text-anchor="middle" fill="#FDE68A" font-size="24" font-weight="900" letter-spacing="1.4">ENDLESS MERCY • NEVER RUNS DRY</text>
        <g clip-path="url(#mgOceanClip)">
          <path id="mgWaveBack" d="M -60 172 Q 40 148 140 172 T 340 172 T 540 172 T 740 172 T 940 172 L 940 264 L -60 264 Z" fill="rgba(14,116,144,0.55)"/>
          <path id="mgWaveMid" d="M -80 188 Q 20 164 120 188 T 320 188 T 520 188 T 720 188 T 920 188 L 920 264 L -80 264 Z" fill="rgba(20,184,166,0.52)"/>
          <path id="mgWaveFront" d="M -40 206 Q 60 186 160 206 T 360 206 T 560 206 T 760 206 T 960 206 L 960 264 L -40 264 Z" fill="rgba(45,212,191,0.42)"/>
          <ellipse id="mgRipple1" cx="420" cy="196" rx="54" ry="12" fill="none" stroke="#FDE68A" stroke-width="3.5"/>
          <ellipse id="mgRipple2" cx="420" cy="196" rx="108" ry="20" fill="none" stroke="#6EE7B7" stroke-width="3"/>
        </g>
        <g id="mgNeedle">
          <rect x="415" y="72" width="10" height="94" rx="5" fill="#FDE68A" stroke="#0F172A" stroke-width="2"/>
          <circle cx="420" cy="68" r="10" fill="none" stroke="#FDE68A" stroke-width="4.5"/>
          <polygon points="415,164 425,164 420,194" fill="#FFFFFF"/>
        </g>
        """
    else:  # before_after_cards
        svg_inner = f"""
        <rect x="4" y="4" width="832" height="262" rx="24" fill="#080F1C" stroke="{ac1}" stroke-width="3"/>
        <text x="420" y="42" text-anchor="middle" fill="#FDE68A" font-size="23" font-weight="900" letter-spacing="1.4">{s_chip}</text>
        <g id="mgLeftNode">
          <rect x="34" y="74" width="276" height="150" rx="20" fill="rgba(127,29,29,0.72)" stroke="#FCA5A5" stroke-width="3"/>
          <text x="172" y="114" text-anchor="middle" fill="#FCA5A5" font-size="22" font-weight="900">OLD HABIT</text>
          <text x="172" y="164" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">{b_chip}</text>
        </g>
        <path d="M 326 150 Q 420 82 514 150" fill="none" stroke="#1E293B" stroke-width="8" stroke-linecap="round"/>
        <path id="mgBridgePath" d="M 326 150 Q 420 82 514 150" fill="none" stroke="{ac1}" stroke-width="7" stroke-linecap="round"/>
        <circle id="mgBridgeSeal" cx="420" cy="116" r="22" fill="#0F172A" stroke="#FDE68A" stroke-width="3.5"/>
        <text x="420" y="124" text-anchor="middle" fill="#FDE68A" font-size="24" font-weight="900">→</text>
        <g id="mgRightNode">
          <rect x="530" y="74" width="276" height="150" rx="20" fill="rgba(6,78,59,0.78)" stroke="#34D399" stroke-width="3"/>
          <text x="668" y="114" text-anchor="middle" fill="#6EE7B7" font-size="22" font-weight="900">SUNNAH SHIFT</text>
          <text x="668" y="164" text-anchor="middle" fill="#FFFFFF" font-size="24" font-weight="900">{a_chip}</text>
        </g>
        """

    return (
        f'<div id="mgStage" class="mg-stage" data-mg-kind="{_esc_svg(k)}">'
        f'<div id="mgCard3d" class="mg-card-3d">'
        f'<svg class="mg-svg" viewBox="0 0 840 270" aria-hidden="true">{svg_inner}</svg>'
        f"</div></div>"
    )


def build_act3_motion_graphic_gsap(kind: str) -> str:
    """Return deterministic, timeline-bound GSAP animation script for Act 3 SVG + CSS 3D Depth stage."""
    k = kind if kind in VALID_MOTION_GRAPHIC_KINDS else "before_after_cards"
    base = """
    if (document.getElementById("mgCard3d")) {
      tl.fromTo("#mgCard3d", { rotateX: 16, y: 26, scale: 0.94, opacity: 0 }, { rotateX: 0, y: 0, scale: 1.0, opacity: 1, duration: 0.52, ease: "power3.out" }, A3S + 0.06);
    }
    const mgDraw = (id, tStart, dur, easeStr) => {
      const el = document.getElementById(id);
      if (!el) return;
      const len = el.getTotalLength ? el.getTotalLength() : 620;
      tl.fromTo(el, { strokeDasharray: len, strokeDashoffset: len }, { strokeDashoffset: 0, duration: dur, ease: easeStr || "power2.out" }, tStart);
    };
    """

    if k == "rajab_seed_arc":
        anim = """
    mgDraw("mgArcPath", A3S + 0.18, 1.35, "power2.inOut");
    mgDraw("mgSprout", A3S + 0.35, 0.55, "power2.out");
    mgDraw("mgStem", A3S + 0.72, 0.65, "power2.out");
    if (document.getElementById("mgNode1")) tl.fromTo("#mgNode1", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.36, ease: "back.out(1.7)", transformOrigin: "50% 50%" }, A3S + 0.16);
    if (document.getElementById("mgNode2")) tl.fromTo("#mgNode2", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.38, ease: "back.out(1.7)", transformOrigin: "50% 50%" }, A3S + 0.68);
    if (document.getElementById("mgNode3")) tl.fromTo("#mgNode3", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.44, ease: "back.out(1.8)", transformOrigin: "50% 50%" }, A3S + 1.18);
    if (document.getElementById("mgBloom")) tl.fromTo("#mgBloom", { scale: 0.4, rotation: -30, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: 0.52, ease: "back.out(2.0)", transformOrigin: "50% 50%" }, A3S + 1.26);
    if (document.getElementById("mgHalo")) tl.fromTo("#mgHalo", { scale: 0.7, opacity: 0.15 }, { scale: 1.16, opacity: 0.72, duration: 0.90, ease: "sine.inOut", transformOrigin: "50% 50%" }, A3S + 1.32);
        """
    elif k == "one_third_pie":
        anim = """
    tl.fromTo("#mgPieFood", { strokeDasharray: "0 528" }, { strokeDasharray: "176 528", duration: 0.52, ease: "power2.out" }, A3S + 0.18);
    tl.fromTo("#mgPieWater", { strokeDasharray: "0 528" }, { strokeDasharray: "176 528", duration: 0.52, ease: "power2.out" }, A3S + 0.52);
    tl.fromTo("#mgPieBreath", { strokeDasharray: "0 528" }, { strokeDasharray: "176 528", duration: 0.52, ease: "power2.out" }, A3S + 0.86);
    if (document.getElementById("mgLeg1")) tl.fromTo("#mgLeg1", { x: 26, opacity: 0 }, { x: 0, opacity: 1, duration: 0.38, ease: "power2.out" }, A3S + 0.22);
    if (document.getElementById("mgLeg2")) tl.fromTo("#mgLeg2", { x: 26, opacity: 0 }, { x: 0, opacity: 1, duration: 0.38, ease: "power2.out" }, A3S + 0.56);
    if (document.getElementById("mgLeg3")) tl.fromTo("#mgLeg3", { x: 26, opacity: 0 }, { x: 0, opacity: 1, duration: 0.38, ease: "power2.out" }, A3S + 0.90);
    if (document.getElementById("mgPieCenter")) tl.fromTo("#mgPieCenter", { scale: 0.65, opacity: 0 }, { scale: 1.0, opacity: 1, duration: 0.42, ease: "back.out(1.8)", transformOrigin: "50% 50%" }, A3S + 1.15);
        """
    elif k == "posture_cool_down":
        anim = """
    if (document.getElementById("mgHeatFill")) tl.fromTo("#mgHeatFill", { scaleY: 1, opacity: 1 }, { scaleY: 0.18, opacity: 0.45, duration: 1.10, ease: "power2.inOut", transformOrigin: "50% 100%" }, A3S + 0.22);
    if (document.getElementById("mgCoolFill")) tl.fromTo("#mgCoolFill", { scaleY: 0.2, opacity: 0.6 }, { scaleY: 1.0, opacity: 1.0, duration: 1.10, ease: "power2.out", transformOrigin: "50% 100%" }, A3S + 0.28);
    if (document.getElementById("mgCoolArrow")) tl.fromTo("#mgCoolArrow", { y: -18, opacity: 0 }, { y: 12, opacity: 1, duration: 0.80, ease: "power2.out" }, A3S + 0.30);
    if (document.getElementById("mgDrop1")) tl.fromTo("#mgDrop1", { y: -22, opacity: 0 }, { y: 14, opacity: 1, duration: 0.65, ease: "power2.inOut" }, A3S + 0.38);
    if (document.getElementById("mgDrop2")) tl.fromTo("#mgDrop2", { y: -22, opacity: 0 }, { y: 16, opacity: 1, duration: 0.65, ease: "power2.inOut" }, A3S + 0.56);
    if (document.getElementById("mgDrop3")) tl.fromTo("#mgDrop3", { y: -20, opacity: 0 }, { y: 12, opacity: 1, duration: 0.65, ease: "power2.inOut" }, A3S + 0.74);
    mgDraw("mgCoolWave", A3S + 0.85, 0.90, "power2.out");
        """
    elif k == "brain_wave_calm":
        anim = """
    mgDraw("mgWaveStress", A3S + 0.18, 0.78, "power2.out");
    mgDraw("mgWaveCalm", A3S + 0.82, 0.88, "power2.out");
    if (document.getElementById("mgCalmRing1")) tl.fromTo("#mgCalmRing1", { scale: 0.72, opacity: 0.2 }, { scale: 1.14, opacity: 0.82, duration: 1.10, ease: "sine.inOut", transformOrigin: "50% 50%" }, A3S + 0.95);
    if (document.getElementById("mgCalmRing2")) tl.fromTo("#mgCalmRing2", { scale: 0.78, opacity: 0.2 }, { scale: 1.10, opacity: 0.92, duration: 0.95, ease: "sine.inOut", transformOrigin: "50% 50%" }, A3S + 1.08);
        """
    elif k == "focus_battery_charge":
        anim = """
    if (document.getElementById("mgCell1")) tl.fromTo("#mgCell1", { scaleY: 0.1, opacity: 0 }, { scaleY: 1, opacity: 1, duration: 0.28, ease: "back.out(1.6)", transformOrigin: "50% 100%" }, A3S + 0.22);
    if (document.getElementById("mgCell2")) tl.fromTo("#mgCell2", { scaleY: 0.1, opacity: 0 }, { scaleY: 1, opacity: 1, duration: 0.28, ease: "back.out(1.6)", transformOrigin: "50% 100%" }, A3S + 0.44);
    if (document.getElementById("mgCell3")) tl.fromTo("#mgCell3", { scaleY: 0.1, opacity: 0 }, { scaleY: 1, opacity: 1, duration: 0.28, ease: "back.out(1.6)", transformOrigin: "50% 100%" }, A3S + 0.66);
    if (document.getElementById("mgCell4")) tl.fromTo("#mgCell4", { scaleY: 0.1, opacity: 0 }, { scaleY: 1, opacity: 1, duration: 0.28, ease: "back.out(1.6)", transformOrigin: "50% 100%" }, A3S + 0.88);
    mgDraw("mgGrowthPath", A3S + 0.40, 1.05, "power2.inOut");
    if (document.getElementById("mgPeakStar")) tl.fromTo("#mgPeakStar", { scale: 0.3, opacity: 0 }, { scale: 1.12, opacity: 1, duration: 0.42, ease: "back.out(2.0)", transformOrigin: "50% 50%" }, A3S + 1.32);
        """
    elif k == "four_pillar_map":
        anim = """
    if (document.getElementById("mgCompassHub")) tl.fromTo("#mgCompassHub", { scale: 0.5, rotation: -45, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: 0.52, ease: "back.out(1.7)", transformOrigin: "50% 50%" }, A3S + 0.16);
    mgDraw("mgRay1", A3S + 0.28, 0.38, "power2.out");
    mgDraw("mgRay2", A3S + 0.46, 0.38, "power2.out");
    mgDraw("mgRay3", A3S + 0.64, 0.38, "power2.out");
    mgDraw("mgRay4", A3S + 0.82, 0.38, "power2.out");
    if (document.getElementById("mgPillar1")) tl.fromTo("#mgPillar1", { scale: 0.82, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.34, ease: "back.out(1.5)", transformOrigin: "50% 50%" }, A3S + 0.40);
    if (document.getElementById("mgPillar2")) tl.fromTo("#mgPillar2", { scale: 0.82, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.34, ease: "back.out(1.5)", transformOrigin: "50% 50%" }, A3S + 0.58);
    if (document.getElementById("mgPillar3")) tl.fromTo("#mgPillar3", { scale: 0.82, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.34, ease: "back.out(1.5)", transformOrigin: "50% 50%" }, A3S + 0.76);
    if (document.getElementById("mgPillar4")) tl.fromTo("#mgPillar4", { scale: 0.82, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.34, ease: "back.out(1.5)", transformOrigin: "50% 50%" }, A3S + 0.94);
        """
    elif k == "needle_ocean":
        anim = """
    if (document.getElementById("mgWaveBack")) tl.fromTo("#mgWaveBack", { x: -24 }, { x: 24, duration: 2.20, ease: "sine.inOut" }, A3S + 0.12);
    if (document.getElementById("mgWaveMid")) tl.fromTo("#mgWaveMid", { x: 28 }, { x: -28, duration: 2.20, ease: "sine.inOut" }, A3S + 0.12);
    if (document.getElementById("mgWaveFront")) tl.fromTo("#mgWaveFront", { x: -18 }, { x: 22, duration: 2.20, ease: "sine.inOut" }, A3S + 0.12);
    if (document.getElementById("mgNeedle")) tl.fromTo("#mgNeedle", { y: -38, opacity: 0 }, { y: 4, opacity: 1, duration: 0.65, ease: "back.out(1.5)" }, A3S + 0.25);
    if (document.getElementById("mgRipple1")) tl.fromTo("#mgRipple1", { scale: 0.45, opacity: 0.95 }, { scale: 1.45, opacity: 0.25, duration: 1.25, ease: "power2.out", transformOrigin: "50% 50%" }, A3S + 0.78);
    if (document.getElementById("mgRipple2")) tl.fromTo("#mgRipple2", { scale: 0.35, opacity: 0.85 }, { scale: 1.35, opacity: 0.20, duration: 1.35, ease: "power2.out", transformOrigin: "50% 50%" }, A3S + 0.98);
        """
    else:  # before_after_cards
        anim = """
    if (document.getElementById("mgLeftNode")) tl.fromTo("#mgLeftNode", { x: -24, opacity: 0 }, { x: 0, opacity: 1, duration: 0.42, ease: "power2.out" }, A3S + 0.20);
    mgDraw("mgBridgePath", A3S + 0.45, 0.85, "power2.inOut");
    if (document.getElementById("mgBridgeSeal")) tl.fromTo("#mgBridgeSeal", { scale: 0.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.36, ease: "back.out(1.8)", transformOrigin: "50% 50%" }, A3S + 0.85);
    if (document.getElementById("mgRightNode")) tl.fromTo("#mgRightNode", { x: 24, opacity: 0 }, { x: 0, opacity: 1, duration: 0.44, ease: "back.out(1.4)" }, A3S + 1.02);
        """

    return base + anim
