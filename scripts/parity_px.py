#!/usr/bin/env python3
"""Whole-preview parity: each component's live preview against its Invar audit frame, and the frames themselves where a
wave builds them from the reference's scenes. Standard library only.

  python3 scripts/parity_px.py block <slug> <light|dark> --ref <captures> [--renderer <arc_shots>] (Pillow)
  python3 scripts/parity_px.py --wave <w2a|w3a|w3b|w6a|w6b|w7b|w7c2> --cand <arc_shots out> [--ref <captures>] [--out <dir>]
                               [--only <slug> | --slugs a,b] [--themes light,dark] [--json <file>] [--search 48]
  python3 scripts/parity_px.py frames --wave w4b [--ref <captures>] [--out <file.pion>]

Compare (`--wave`): `--ref` (default ~/.cache/invar-arc-ref) holds `<slug>/<theme>-neutral/preview.png`; `--cand`
holds `px-<slug>-<theme>.png` (ARC_SHOTS_SET=<wave>-px ARC_SHOTS_OUT=<cand> $PIONC run packages/arc_shots). The demos
place a component a little differently from our frames, so the candidate is moved onto the reference first, then
scripts/pixel_compare.py's metrics are taken. Each wave says how it aligns (WAVES):

  content   by the offset between the two pictures' content boxes (inside the frame's edge), refined by the best
            match within a few pixels; a triple per slug and theme (<out>/<slug>-<theme>.png: reference | Invar |
            heat map, half size) and a summary table. References: node scripts/capture_uiarc_ref.mjs --slug <slug>
            --out <captures>/<slug>.
  preview   by the integer offset (within `--search`) that differs least over the drawn region (a component the demo
            wraps in a scene of its own: only its box, FOCUS), the reference's words and icons (preview.json) set
            apart so what shapes, colours and geometry leave is counted alone (`outside_glyphs`); one triple per slug
            and theme under <out>/<wave>/ and one sheet per theme <out>/<wave>-parity-<theme>.png. References: node
            scripts/capture_uiarc_scene.mjs --preview --slugs <slug,...> (preview.png and preview.json).

Frames (`frames`): the wave's audit frames as Pion (`FRAMES`), from the scenes node scripts/capture_uiarc_scene.mjs
<slug> ... keeps in `--ref`/<slug>/scene.json; run `pionc fmt` on the file after.

The sheets are evidence for review, never committed (`.gitignore` keeps `shots/parity/` out).
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel_compare as pc  # noqa: E402
from parity_report import text  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "invar-arc-ref")

# Each wave's slugs and how its frames line up with the reference (see the head).
WAVES = {
    "w2a": ("content", [
        "tabs", "breadcrumb", "mega-menu-morph", "toc-progress", "scroll-area", "accordion", "expandable-card",
        "resizable-panels", "expandable-text", "dialog", "drawer", "bottom-sheet", "popover", "hover-card", "tooltip",
        "share-access", "confirm-popover",
    ]),
    "w3a": ("preview", [
        "input", "textarea", "password-field", "password-strength", "search-field", "expanding-search", "inline-edit",
        "number-field", "money-input", "phone-input", "scrub-input", "tag-input", "mention-input",
        "shortcut-recorder", "select", "combobox", "multi-select", "morph-select", "chip-group", "radio-cards",
        "billing-toggle",
    ]),
    "w3b": ("content", [
        "checkbox", "radio-group", "switch", "segmented-control", "rating", "toggle-group", "slider",
        "elastic-slider", "range-histogram-slider", "ruler-slider", "window-range", "lens-range", "calendar",
        "date-picker", "date-range-picker", "time-picker", "color-picker", "emoji-picker", "signature-pad",
        "file-dropzone", "avatar-upload",
    ]),
    "w6a": ("content", [
        "agent-status", "tool-call", "agent-plan", "agent-timeline", "context-window",
        "source-cards", "model-card", "ai-workflow", "code-suggestion", "response-feedback",
        "generation-stats", "dictation-button",
        "image-generation", "pii-redaction", "provider-keys", "llm-cost-calculator",
        "ai-translate", "connector-setup", "enrich-column", "ticket-router",
        "ask-your-data", "agent-cursor",
    ]),
    "w7b": ("content", [
        "celebrate-button", "slide-to-confirm", "dot-matrix-loader",
        "ticket-tear", "orbit-logos", "prize-wheel", "image-trail",
        "cursor-trail-draw",
    ]),
    "w6b": ("content", [
        "provider-status", "training-run", "ai-command", "ai-mascot",
        "upgrade-prompt", "referral-card", "trial-banner",
        "team-switcher", "live-visitors", "social-proof-toast", "install-snippet", "data-flow",
        "dns-resolution", "branch-graph", "prompt-cache",
    ]),
    "w7c1": ("content", ["holo-card", "cover-flow"]),
    "w7c2": ("content", ["spoiler-dust"]),
    "w7c3": ("content", ["voice-orb", "voice-recorder"]),
    "w7a": ("content", [
        "share-sheet", "action-morph", "liquid-tab-bar", "orbit-menu", "gooey-menu",
        "sheet-stack", "wallet-stack",
        "control-center", "card-to-article", "link-unfurl", "product-gallery",
        "infinite-moodboard", "now-playing", "booking-pill", "activity-rings", "time-dial", "date-reel",
        "keycap-keyboard", "code-magic-move", "typewriter-terminal", "stretch-refresh", "feedback-morph",
        "morph-loader", "skeleton-morph",
    ]),
    "v2-new3": ("content", ["status-dot", "glass-magnifier", "agent-console"]),
    "v2-wave13": ("content", ["plan-matrix", "model-race"]),
    "v2-components": ("content", [
        "button", "segmented-control", "tabs", "badge", "switch", "checkbox", "radio-group", "select", "slider",
        "toggle-group", "billing-toggle", "accordion", "breadcrumb", "tree-view", "dialog", "toast", "model-card",
        "upgrade-prompt", "dot-matrix-loader", "kbd", "shortcut-recorder", "orbit-menu", "theme-switch",
    ]),
    "v2-blocks": ("content", [
        "account-health", "activity-feed", "activity-terrain", "agent-approvals", "agent-orchestrator",
        "agent-routines", "agent-run", "agent-tasks", "ai-answer", "ai-chat", "ai-composer", "ai-feature-launch",
        "ai-inline-edit", "ai-insight-card", "ai-search-bar", "ai-side-panel", "api-keys", "billing-overview",
        "budget-variance", "call-insights", "cancel-flow", "checkout-live", "checkout-summary",
        "choropleth-explorer", "code-review", "cohort-retention", "command-palette", "comparison-table",
        "connected-scatter", "contact-section", "crm-contacts", "cta-section", "customer-galaxy",
        "delivery-tracker", "docs-sidebar", "docs-site", "document-extract", "domain-verify", "empty-states",
        "env-variables", "eval-suite", "exploded-view", "faq-section", "feature-voting", "feedback-board",
        "gantt-timeline", "glass-split-signin", "goal-tracker", "help-center", "horizon-chart", "import-wizard",
        "inbox-sidebar", "inbox-triage", "invite-people", "invoice-studio", "journey-flow", "kanban-board",
        "knowledge-base", "kpi-drilldown", "layout-morph", "lead-scoring", "line-replay", "login-centered",
        "login-split", "logo-field", "logo-marquee", "magic-link", "manifesto-scroll", "market-terminal",
        "mcp-servers", "metric-explorer", "metrics-dashboard", "model-arena", "model-picker", "month-calendar",
        "mrr-waterfall", "multi-step-form", "notification-center", "notification-preferences", "offices-map",
        "onboarding-illustration", "onboarding-survey", "onboarding-tour", "otp-input", "page-header",
        "pivot-builder", "plan-comparison", "pricing-calculator", "product-listing", "profile-page",
        "project-board", "prompt-studio", "release-readiness", "revenue-explorer", "revenue-globe",
        "roles-permissions", "seat-manager", "seat-map", "security-settings", "selection-toolbar",
        "semantic-zoom", "settings-command", "sidebar-rail", "signup-form", "site-footer", "small-multiples",
        "smart-scheduler", "spend-alert", "stats-band", "support-conversation", "support-widget",
        "team-directory", "team-members", "team-showcase", "testimonial-stage", "turntable-viewer",
        "two-factor-setup", "uptime-status", "usage-billing", "usage-forecast", "wallet-card", "webhook-tester",
        "webhooks", "week-calendar", "workspace-sidebar",
    ]),
}

# Slugs compared in several states: each state's reference is the capture_uiarc_ref.mjs cell of the whole preview
# (<slug>/<theme>-neutral/<case>.png, taken with --cell 640x560), its candidate px-<slug>-<case>-<theme>.png.
PX_CASES = {
    "voice-orb": ["rest", "live"],
    "voice-recorder": ["rest", "recording", "review"],
    "status-dot": ["rest", "away_settled", "busy_settled", "offline_settled"],
    "glass-magnifier": ["rest", "hover_settled"],
    "agent-console": ["rest", "stopped", "expanded"],
    "plan-matrix": ["rest", "diff", "mid", "narrow"],
    "model-race": ["rest", "keep", "blind", "narrow"],
}
_V2_STATIC_BLOCKS = {"call-insights", "domain-verify", "manifesto-scroll", "otp-input", "stats-band"}
for _s in WAVES["v2-blocks"][1]:
    PX_CASES[_s] = ["rest"] if _s in _V2_STATIC_BLOCKS else ["rest", "act1_mid", "act1_settled"]

INSET = 24  # pixels kept off the preview frame's edge when looking for content


def content_box(img, bg, tol=10, inset=INSET):
    x0, y0, x1, y1 = img.w, img.h, -1, -1
    for y in range(inset, img.h - inset, 2):
        for x in range(inset, img.w - inset, 2):
            if pc.delta(img.get(x, y), bg) > tol:
                x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    return None if x1 < 0 else (x0, y0, x1, y1)


def shifted(img, w, h, dx, dy, fill):
    out = pc.Img(w, h, fill=fill)
    out.blit(img, dx, dy)
    return out


def score(a, b, dx, dy, box):
    x0, y0, x1, y1 = box
    s = 0
    for y in range(y0, y1, 6):
        for x in range(x0, x1, 6):
            bx, by = x - dx, y - dy
            if 0 <= bx < b.w and 0 <= by < b.h:
                s += pc.delta(a.get(x, y), b.get(bx, by))
            else:
                s += 255
    return s


def halve(img):
    out = pc.Img(img.w // 2, img.h // 2)
    for y in range(out.h):
        for x in range(out.w):
            out.put(x, y, img.get(x * 2, y * 2))
    return out


def one(ref_path, cand_path, sbs, inset=INSET):
    ref = pc.Img.load(ref_path)
    cand = pc.Img.load(cand_path, ground=ref.corner())
    bg_r, bg_c = ref.get(ref.w // 2, inset), cand.get(cand.w // 2, inset)
    br, bc = content_box(ref, bg_r, inset=inset), content_box(cand, bg_c, inset=inset)
    dx = dy = 0
    if br and bc:
        dx, dy = br[0] - bc[0], br[1] - bc[1]
        best = None
        for ddy in range(-6, 7, 2):
            for ddx in range(-6, 7, 2):
                s = score(ref, cand, dx + ddx, dy + ddy, br)
                if best is None or s < best[0]:
                    best = (s, dx + ddx, dy + ddy)
        _, dx, dy = best
        for ddy in (-1, 0, 1):
            for ddx in (-1, 0, 1):
                s = score(ref, cand, dx + ddx, dy + ddy, br)
                if s < best[0]:
                    best = (s, dx + ddx, dy + ddy)
        _, dx, dy = best
    moved = shifted(cand, ref.w, ref.h, dx, dy, ref.corner())
    heat = pc.Img(ref.w, ref.h)
    res, a, b = pc.compare(ref, moved, heat=heat, loose=24)
    halve(pc.triple(a, b, heat)).save(sbs)
    res["offset"] = [dx, dy]
    res["sbs"] = sbs
    return res



# Components whose reference demo wraps them in a scene of its own (a card, a form, an inspector): the audit frame draws
# the component alone where the demo draws it (packages/arc_shots/src/w3a_px.pion, `w3a_px_place`), and only its box
# (left, top, width, height in points, padded 12 pt) is compared; the scene around it is the reference's in both.
FOCUS = {
    "inline-edit": (105.8, 151.7, 407.0, 34.0),
    "number-field": (197.8, 146.7, 232.0, 91.0),
    "money-input": (104.8, 132.0, 418.0, 169.0),
    "phone-input": (123.8, 85.0, 380.0, 91.0),
    "scrub-input": (68.0, 342.0, 241.8, 32.0),
    "tag-input": (103.8, 147.0, 420.0, 95.0),
    "mention-input": (66.8, 103.0, 494.0, 48.0),
    "shortcut-recorder": (74.0, 130.0, 479.6, 66.2),
    "select": (45.0, 197.5, 537.6, 91.0),
    "combobox": (45.0, 209.9, 537.6, 66.2),
    "multi-select": (45.0, 197.5, 537.6, 91.0),
    "morph-select": (406.6, 165.6, 147.0, 40.0),
    "chip-group": (53.0, 96.0, 521.6, 72.0),
    "radio-cards": (53.0, 81.2, 521.6, 219.6),
    "billing-toggle": (318.2, 128.2, 235.4, 42.0),
}


def lum(c):
    return (c[0] * 3 + c[1] * 6 + c[2]) // 10


def best_offset(ref, cand, region, search):
    """The (dx, dy) moving `cand` onto `ref` that differs least over `region` (x0, y0, x1, y1), coarse then fine."""
    x0, y0, x1, y1 = region

    def cost(dx, dy, step):
        s = 0
        n = 0
        for y in range(y0, y1, step):
            cy = y - dy
            if cy < 0 or cy >= cand.h:
                s += 64
                n += 1
                continue
            for x in range(x0, x1, step):
                cx = x - dx
                if cx < 0 or cx >= cand.w:
                    s += 64
                else:
                    s += abs(lum(ref.get(x, y)) - lum(cand.get(cx, cy)))
                n += 1
        return s / max(n, 1)

    best = (0, 0)
    bc = cost(0, 0, 6)
    for dy in range(-search, search + 1, 4):
        for dx in range(-search, search + 1, 4):
            c = cost(dx, dy, 6)
            if c < bc:
                bc, best = c, (dx, dy)
    bx, by = best
    for dy in range(by - 4, by + 5):
        for dx in range(bx - 4, bx + 5):
            c = cost(dx, dy, 3)
            if c < bc or (dx, dy) == best:
                if c <= bc:
                    bc, best = c, (dx, dy)
    return best


def moved_by(img, dx, dy, ground):
    out = pc.Img(img.w, img.h, fill=ground)
    out.blit(img, dx, dy)
    return out


def w13_has_nested_accent_dir(ref_root, cand_root, slugs):
    accents = ("blue", "neutral", "violet")
    themes = ("light", "dark")
    for slug in slugs:
        for theme in themes:
            for acc in accents:
                if os.path.isdir(os.path.join(ref_root, slug, f"{theme}-{acc}")):
                    return True
                if os.path.isdir(os.path.join(ref_root, f"{theme}-{acc}", slug)):
                    return True
                if os.path.isdir(os.path.join(cand_root, f"{theme}-{acc}", slug)):
                    return True
    return False


def resolve_content_ref(ref_root, slug, theme, accent, case, wave="", allow_flat=True):
    fname = "preview.png" if case is None else f"{case}.png"
    candidates = [
        os.path.join(ref_root, slug, f"{theme}-{accent}", fname),
        os.path.join(ref_root, f"{theme}-{accent}", slug, fname),
    ]
    if case == "rest" and wave != "v2-wave13":
        candidates.append(os.path.join(ref_root, slug, f"{theme}-{accent}", "preview.png"))
    if allow_flat:
        candidates.append(os.path.join(ref_root, f"{slug}-{theme}-{case or 'rest'}.png"))
    for p in candidates:
        if os.path.exists(p):
            return p
    return candidates[0]


def resolve_content_cand(cand_root, slug, theme, accent, case, wave="", allow_flat=True):
    name = slug if case is None else f"{slug}-{case}"
    alt_case = case or "rest"
    nested = os.path.join(cand_root, f"{theme}-{accent}", slug, f"{alt_case}.png")
    if not allow_flat:
        return nested
    flat_px = os.path.join(cand_root, f"px-{name}-{theme}.png")
    flat_v2 = os.path.join(cand_root, f"v2-{slug}-{theme}-{alt_case}.png")
    for p in (nested, flat_px, flat_v2):
        if os.path.exists(p):
            return p
    return nested if wave == "v2-wave13" else flat_px


def strip_outer_bg(img, tol=6):
    """Crop away uniform outer background margins from `img` (fast row/col byte scan)."""
    bg = img.get(0, 0)
    w, h = img.w, img.h
    px = img.px
    bg_row = bytes(bg) * w
    stride = w * 3

    def row_matches(y):
        off = y * stride
        row = px[off:off + stride]
        if row == bg_row:
            return True
        if tol <= 0:
            return False
        br, bgg, bb = bg
        for i in range(0, stride, 3):
            if abs(row[i] - br) > tol or abs(row[i + 1] - bgg) > tol or abs(row[i + 2] - bb) > tol:
                return False
        return True

    y0 = 0
    while y0 < h and row_matches(y0):
        y0 += 1
    if y0 >= h:
        return img
    y1 = h - 1
    while y1 > y0 and row_matches(y1):
        y1 -= 1

    br, bgg, bb = bg
    x0 = w
    x1 = -1
    for y in range(y0, y1 + 1):
        off = y * stride
        row = px[off:off + stride]
        if row == bg_row:
            continue
        for x in range(0, min(x0, w)):
            i = x * 3
            if abs(row[i] - br) > tol or abs(row[i + 1] - bgg) > tol or abs(row[i + 2] - bb) > tol:
                x0 = x
                break
        for x in range(w - 1, max(x1, -1), -1):
            i = x * 3
            if abs(row[i] - br) > tol or abs(row[i + 1] - bgg) > tol or abs(row[i + 2] - bb) > tol:
                x1 = x
                break
        if x0 == 0 and x1 == w - 1:
            break
    if x1 < x0:
        return img
    cw, ch = x1 - x0 + 1, y1 - y0 + 1
    if cw == w and ch == h:
        return img
    out = pc.Img(cw, ch)
    out.blit(img, -x0, -y0)
    return out


def compare_card_half_gray(ref_path, cand_path, sbs_path, bg_tol=6, loose=24):
    """Card-cropped top-left aligned half-size grayscale `|diff| > loose` parity metric (matches v2-components.md)."""
    ref = pc.Img.load(ref_path)
    raw_cand = pc.Img.load(cand_path, ground=ref.corner())
    cand = strip_outer_bg(raw_cand, tol=bg_tol)
    rw, rh = ref.w, ref.h
    cw, ch = cand.w, cand.h
    uw, uh = max(rw, cw), max(rh, ch)
    fill = ref.corner()
    a = pc.Img(uw, uh, fill=fill)
    b = pc.Img(uw, uh, fill=fill)
    a.blit(ref, 0, 0)
    b.blit(cand, 0, 0)
    hw, hh = uw // 2, uh // 2
    heat = pc.Img(uw, uh, fill=(0, 0, 0))
    apx, bpx, hpx = a.px, b.px, heat.px
    ustr = uw * 3
    changed = 0
    total = hw * hh
    for y in range(hh):
        r0 = (y * 2) * ustr
        r1 = r0 + ustr
        for x in range(hw):
            o = x * 6
            ra = (apx[r0 + o] + apx[r0 + o + 3] + apx[r1 + o] + apx[r1 + o + 3]) >> 2
            ga = (apx[r0 + o + 1] + apx[r0 + o + 4] + apx[r1 + o + 1] + apx[r1 + o + 4]) >> 2
            ba = (apx[r0 + o + 2] + apx[r0 + o + 5] + apx[r1 + o + 2] + apx[r1 + o + 5]) >> 2
            rb = (bpx[r0 + o] + bpx[r0 + o + 3] + bpx[r1 + o] + bpx[r1 + o + 3]) >> 2
            gb = (bpx[r0 + o + 1] + bpx[r0 + o + 4] + bpx[r1 + o + 1] + bpx[r1 + o + 4]) >> 2
            bb = (bpx[r0 + o + 2] + bpx[r0 + o + 5] + bpx[r1 + o + 2] + bpx[r1 + o + 5]) >> 2
            la = (299 * ra + 587 * ga + 114 * ba + 500) // 1000
            lb = (299 * rb + 587 * gb + 114 * bb + 500) // 1000
            d = abs(la - lb)
            if d > loose:
                changed += 1
                hc = (min(255, d * 4), 24, 24)
            else:
                v = (la * 90) // 255
                hc = (v, v, v)
            for dy in (0, 1):
                ho = (y * 2 + dy) * ustr + o
                hpx[ho:ho + 3] = bytes(hc)
                hpx[ho + 3:ho + 6] = bytes(hc)
    if sbs_path:
        halve(pc.triple(a, b, heat)).save(sbs_path)
    pct = round(100.0 * changed / max(total, 1), 3)
    return {
        "ref_px": [rw, rh],
        "cand_px": [cw, ch],
        "union_px": [uw, uh],
        "half_px": [hw, hh],
        "diff24_px": changed,
        "total_px": total,
        "diff24_pct": pct,
        "changed_pct": {f"t{loose}": pct},
        "sbs": sbs_path,
    }


def wave13_accents_and_cases(accent_arg, cases_arg, slug):
    explicit_cases = [c.strip() for c in cases_arg.split(",") if c.strip()] if cases_arg else None
    if accent_arg == "all":
        accents = ["blue", "neutral", "violet"]
    else:
        accents = [accent_arg]
    plan = []
    for acc in accents:
        if explicit_cases is not None:
            cs = explicit_cases
        elif acc == "blue":
            cs = PX_CASES.get(slug, ["rest"])
        else:
            cs = ["rest"]
        for c in cs:
            plan.append((acc, c))
    return plan


def run_content(a, slugs):
    """The content method over `slugs` (see the head): returns 1 if any reference or candidate is missing."""
    os.makedirs(a.out, exist_ok=True)
    rows = {}
    missing = []
    is_w13 = a.wave == "v2-wave13"
    allow_flat = (not is_w13) or (a.accent != "all" and not w13_has_nested_accent_dir(a.ref, a.cand, slugs))
    explicit_cases = [c.strip() for c in a.cases.split(",") if c.strip()] if a.cases else None
    for slug in slugs:
        if is_w13:
            plan = wave13_accents_and_cases(a.accent, a.cases, slug)
        else:
            cs = explicit_cases if explicit_cases is not None else PX_CASES.get(slug, [None])
            plan = [(a.accent, c) for c in cs]
        for acc, case in plan:
            name = slug if case is None else f"{slug}-{case}"
            row_key = f"{name}-{acc}" if a.accent == "all" else name
            for theme in a.themes.split(","):
                ref = resolve_content_ref(a.ref, slug, theme, acc, case, wave=a.wave, allow_flat=allow_flat)
                cand = resolve_content_cand(a.cand, slug, theme, acc, case, wave=a.wave, allow_flat=allow_flat)
                if not os.path.exists(ref) or not os.path.exists(cand):
                    kind = "reference" if not os.path.exists(ref) else "candidate"
                    msg = f"{row_key} {theme}: missing {kind} ({ref if kind == 'reference' else cand})"
                    missing.append(msg)
                    print(msg)
                    continue
                sbs_name = f"{name}-{theme}-{acc}.png" if a.accent == "all" else f"{name}-{theme}.png"
                sbs_path = os.path.join(a.out, sbs_name)
                if is_w13:
                    r = compare_card_half_gray(ref, cand, sbs_path, bg_tol=6, loose=24)
                    r["accent"] = acc
                    r["case"] = case
                    r["slug"] = slug
                    rows.setdefault(row_key, {})[theme] = r
                    print(
                        f"{row_key:28} {theme:5} ref={r['ref_px'][0]}x{r['ref_px'][1]:<4} "
                        f"cand={r['cand_px'][0]}x{r['cand_px'][1]:<4} "
                        f"diff24: {r['diff24_pct']:6.3f} % ({r['diff24_px']}/{r['total_px']})"
                    )
                else:
                    # (a state's cell holds the page round the preview's frame: look for content past the frame's corners)
                    r = one(ref, cand, sbs_path, inset=INSET if case is None else 56)
                    rows.setdefault(row_key, {})[theme] = r
                    print(f"{row_key:24} {theme:5} changed>24: {r['changed_pct']['t24']:6.2f} %  rmse {r['rmse']:6.2f}  offset {r['offset']}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(rows, f, indent=1)
    if missing or not rows:
        return 1
    return 0

def run_preview(a, slugs):
    """The preview method over `slugs` (see the head): 1 where a reference or a candidate is missing."""
    os.makedirs(os.path.join(a.out, a.wave), exist_ok=True)
    summary = {"wave": a.wave, "cases": []}
    missing = []
    for theme in a.themes.split(","):
        rows = []
        for slug in slugs:
            rd = os.path.join(a.ref, slug, f"{theme}-neutral")
            rp, jp = os.path.join(rd, "preview.png"), os.path.join(rd, "preview.json")
            cp = os.path.join(a.cand, f"px-{slug}-{theme}.png")
            if not os.path.exists(rp) or not os.path.exists(jp):
                missing.append(f"{slug} {theme}: no reference (capture_uiarc_scene.mjs --preview --slugs {slug})")
                continue
            if not os.path.exists(cp):
                missing.append(f"{slug} {theme}: no candidate at {cp}")
                continue
            with open(jp) as f:
                meta = json.load(f)
            ref = pc.Img.load(rp)
            cand = pc.Img.load(cp, ground=ref.corner())
            # The drawn region: the preview's fit layer (inside the frame's border and padding).
            region = (90, 90, min(ref.w, cand.w) - 90, min(ref.h, cand.h) - 90)
            if slug in FOCUS:
                fx, fy, fw, fh = FOCUS[slug]
                region = (max(0, int((fx - 12) * 2)), max(0, int((fy - 12) * 2)), min(ref.w, int((fx + fw + 12) * 2)), min(ref.h, int((fy + fh + 12) * 2)))
            dx, dy = best_offset(ref, cand, region, a.search if slug not in FOCUS else 16)
            cand = moved_by(cand, dx, dy, ref.corner())
            # The frame (border and padding band) is the reference's own in both: only what the frame holds moved.
            x0, y0, x1, y1 = region
            if slug in FOCUS:
                # The scene's own ground (the demo's card) where the audit frame shows its plain preview ground.
                sx, sy = x0 + 12, (y0 + y1) // 2
                scene, plain = ref.get(sx, sy), cand.get(sx, sy)
                if scene != plain:
                    for y in range(y0, min(y1, cand.h)):
                        for x in range(x0, min(x1, cand.w)):
                            if cand.get(x, y) == plain:
                                cand.put(x, y, scene)
            for y in range(min(ref.h, cand.h)):
                for x in range(min(ref.w, cand.w)):
                    if x < x0 or x >= x1 or y < y0 or y >= y1:
                        cand.put(x, y, ref.get(x, y))
            glyphs = []
            for p in meta["parts"]:
                if (p.get("text") or p.get("ph")) or p["tag"] in ("svg", "img", "input", "textarea", "kbd"):
                    x, y, w, h = p["box"]
                    glyphs.append((int(x * 2) - 6, int(y * 2) - 6, int(w * 2) + 12, int(h * 2) + 12))
            heat = pc.Img(max(ref.w, cand.w), max(ref.h, cand.h))
            res, ra, cb = pc.compare(ref, cand, box=(0, 0, ref.w, ref.h), heat=heat, glyphs=glyphs or None)
            res.update({"slug": slug, "theme": theme, "offset": [dx, dy]})
            summary["cases"].append(res)
            tri = pc.triple(ra, cb, heat)
            bar = 34
            img = pc.Img(tri.w, tri.h + bar, fill=(250, 250, 250))
            img.fill_rect(0, 0, tri.w, bar, (236, 236, 236))
            c = list(res["changed_pct"].values())
            og = res.get("outside_glyphs") or {}
            x = text(img, 8, 10, f"{slug}  {theme}", (20, 20, 20))
            text(img, max(x + 24, 520), 10, f"RMSE {res['rmse']:.1f}  CHANGED {c[0]:.2f}% / {c[1]:.2f}%  OUTSIDE WORDS {og.get('t16', 0):.2f}%  SHIFT {dx},{dy}", (90, 90, 90))
            img.blit(tri, 0, bar)
            img.save(os.path.join(a.out, a.wave, f"{slug}-{theme}.png"))
            rows.append(img)
        if rows:
            W = max(r.w for r in rows)
            head = 44
            H = head + sum(r.h + 12 for r in rows)
            sheet = pc.Img(W, H, fill=(200, 200, 200))
            sheet.fill_rect(0, 0, W, head, (255, 255, 255))
            text(sheet, 10, 12, f"INVAR ARC {a.wave.upper()} PARITY  {theme.upper()}   UIARC.DEV  |  INVAR METAL  |  DIFF X4 (RED >16, AMBER >2)", (20, 20, 20), 2)
            y = head
            for r in rows:
                sheet.blit(r, 0, y)
                y += r.h + 12
            sp = os.path.join(a.out, f"{a.wave}-parity-{theme}.png")
            sheet.save(sp)
            summary.setdefault("sheets", []).append(sp)
    summary["missing"] = missing
    if a.json_out:
        with open(a.json_out, "w") as f:
            json.dump(summary, f, indent=1)
    for r in summary["cases"]:
        c = list(r["changed_pct"].values())
        og = r.get("outside_glyphs") or {}
        print(f"{r['theme']:<5} {r['slug']:<20} rmse {r['rmse']:6.2f}  t2 {c[0]:6.2f}%  t16 {c[1]:6.2f}%  outside-words t16 {og.get('t16', 0):6.3f}%  shift {r['offset']}")
    for m in missing:
        print("MISSING", m)
    return 1 if missing else 0


# ---------------------------------------------------------------- frames


def frames_w4b(ref_root, out_path):
    """Each Wave 4B chart in a frame the size of its reference preview, with the demo card, words and switches where
    the reference lays them out and the demo's data, from the scenes in `ref_root`/<slug>/scene.json."""
    def scene(s):
        with open(os.path.join(ref_root, s, 'scene.json')) as f:
            return json.load(f)
    class _Lay(dict):
        def __missing__(self, s):
            v=scene(s)['layout']; self[s]=v; return v
    lay=_Lay()
    def ref(s): return scene(s)['data']
    def num(s):
        s=s.replace('−','-').replace(',','').replace('$','').replace('%','').replace('+','').strip()
        m=re.match(r'^(-?[\d.]+)\s*([KMB]?)',s)
        if not m: return 0.0
        v=float(m.group(1)); k=m.group(2)
        return v*{'':1,'K':1e3,'M':1e6,'B':1e9}[k]
    def S(s): return json.dumps(s, ensure_ascii=False)
    def D(v): 
        r=repr(float(v))
        return r if ('e' not in r) else ('%.1f'%v)
    def arr(xs): return '['+', '.join(xs)+']'
    order=['line-chart','bar-chart','donut-chart','streamgraph','brush-chart','waffle-chart','slope-chart','sparkline','gauge','activity-heatmap','ridgeline','treemap','split-bar','beeswarm','sunburst','sankey-flow','funnel-chart','radar-chart','realtime-stream','race-bar-chart']

    def ink_of(c):
        if '162' in c: return 3
        if '0.46' in c: return 1
        if '0.59' in c: return 2
        return 0

    def frame_code(slug):
        L=lay[slug]
        out=[]
        groups=[]
        seen=set()
        for g in L['groups']:
            if g['items'] and abs(g['r'][3]-40)<0.6:
                key=tuple(i['t'] for i in g['items'])
                if key in seen: continue
                seen.add(key); groups.append(g)
        def inside(r, g):
            return r[0]>=g[0]-1 and r[1]>=g[1]-1 and r[0]+r[2]<=g[0]+g[2]+1 and r[1]+r[3]<=g[1]+g[3]+1
        fig=L['figure']
        if L['card']:
            x,y,w,h=L['card']
            out.append(f'  w4b_card(f, {D(x)}, {D(y)}, {D(w)}, {D(h)})')
        for g in groups:
            x,y,w,h=g['r']
            opts=arr(['(%s, %s, %s)'%(S(i['t']),D(i['r'][0]-x),D(i['r'][2])) for i in g['items']])
            on=[k for k,i in enumerate(g['items']) if i['on']]
            out.append(f'  w4b_segments(f, {D(x)}, {D(y)}, {D(w)}, {opts}, {on[0] if on else 0})')
        for sw in L['switches']:
            x,y,w,h=sw['r']
            out.append(f'  w4b_switch(f, {D(x)}, {D(y)}, {"true" if sw["on"] else "false"})')
        for t in L['texts']:
            if fig is None:
                break
            r=t['r']
            if any(inside(r,g['r']) for g in groups): continue
            if fig and inside(r, fig): continue
            if not t['t'].strip(): continue
            out.append(f'  w4b_say(f, {D(r[0])}, {D(r[1])}, {D(r[3])}, {S(t["t"])}, {D(t["fs"])}, {t["fw"]}, {ink_of(t["c"])})')
        return out

    charts={}
    # ---- line
    charts['line-chart']='''<arc::LineChart in={b} label="Trial signups" data={px_line_data()} series={[arc::line_series("signups", "This period"), arc::line_series("previous", "Previous period", dashed=true)]} />'''
    charts['bar-chart']='''{
      let vals = [46.0, 58.0, 24.0, 41.0, 86.0, 67.0, 18.0]
      let names = ["Tue, Sep 15", "Wed, Sep 16", "Thu, Sep 17", "Fri, Sep 18", "Sat, Sep 19", "Sun, Sep 20", "Today, Sep 21"]
      let ax = ["T", "W", "T", "F", "S", "S", "M"]
      let data : Array[arc_charts::ArcBarDatum] = []
      for i, v in vals {
        data.push(arc::bar_datum("d\\{i}", names[i], v, axis_label=ax[i]))
      }
      let _ = arc::BarChart(b, label=.Is("Active minutes"), period=.Is("Sep 15–21, 2026"), unit="min", data=.Is(data), format_value=fn(v : Double) -> String { arc_charts::fmt_grouped(v) })
    }'''
    charts['donut-chart']='''{
      let data = [arc::donut_datum("search", "Search", 16840.0), arc::donut_datum("direct", "Direct", 8120.0), arc::donut_datum("news", "Newsletter", 5260.0), arc::donut_datum("ref", "Referrals", 6430.0), arc::donut_datum("social", "Social", 2910.0), arc::donut_datum("pod", "Podcasts", 640.0), arc::donut_datum("partners", "Partners", 410.0)]
      let _ = arc::DonutChart(b, label=.Is("Visits by source"), unit="visits", total_label="Visits", data=.Is(data))
    }'''
    # streamgraph
    t=ref('streamgraph')['tables'][0]
    keys=[h.lower().replace(' ','_') for h in t[0][1:]]
    rows=[]
    for r in t[1:]:
        lab=r[0]
        m=re.search(r'of (\w+) (\d+)',lab)
        ax=''
        if m and int(m.group(2))<=7: ax=m.group(1)
        vals=', '.join('(%s, %s)'%(S(keys[k]),D(num(v))) for k,v in enumerate(r[1:]))
        rows.append('arc::line_datum(%s, %s, [%s], axis_label=%s)'%(S('w%d'%len(rows)),S(lab),vals,S(ax)))
    charts['streamgraph']='''{
      let data = %s
      let series = %s
      let _ = arc::Streamgraph(b, label=.Is("Support tickets by topic"), unit="tickets", data=.Is(data), series=.Is(series))
    }'''%(arr(rows), arr(['arc::stream_series(%s, %s)'%(S(k),S(h)) for k,h in zip(keys,t[0][1:])]))
    # brush: 90 days in the table; the history before it synthesised for the strip
    t=ref('brush-chart')['tables'][0]
    vals=[num(r[1]) for r in t[1:]]
    charts['brush-chart']='''{
      let recent = %s
      let data : Array[arc_charts::ArcTimePoint] = []
      let t0 = arc_charts::date_ms(2026, 6, 23)
      // the year before the table's ninety days, a gentle climb with the same weekly rhythm (the reference's history is not published)
      for i in 0..<275 {
        let k = 275 - i
        let base = recent[i %% 7] * (0.55 + 0.45 * i.to_double() / 275.0)
        data.push(arc::time_point(t0 - k.to_double() * arc_charts::day_ms, base))
      }
      for i, v in recent {
        data.push(arc::time_point(t0 + i.to_double() * arc_charts::day_ms, v))
      }
      let _ = arc::BrushChart(b, label=.Is("Daily active users"), unit="users", data=.Is(data), default_range=(t0, t0 + 89.0 * arc_charts::day_ms))
    }'''%arr([D(v) for v in vals])
    # waffle
    t=ref('waffle-chart')['tables'][0]
    shapes={'Nuclear':'.Round','Gas':'.Framed','Other':'.Round'}
    items=[]
    for r in t[1:]:
        sh=shapes.get(r[0],'.Square')
        items.append('arc::waffle_category(%s, %s, %s, shape=%s)'%(S(r[0].lower().replace(' ','-')),S(r[0]),D(num(r[1])),sh))
    charts['waffle-chart']='''{
      let _ = arc::WaffleChart(b, label=.Is("Electricity generation, 2023"), unit="TWh", data=.Is(%s))
    }'''%arr(items)
    t=ref('slope-chart')['tables'][0]
    items=['arc::slope_item(%s, %s, %s, %s)'%(S(r[0].lower().replace(' ','-')),S(r[0]),D(num(r[1])),D(num(r[2]))) for r in t[1:]]
    charts['slope-chart']='''{
      let _ = arc::SlopeChart(b, label=.Is("Conversion by channel"), start_label=.Is("Q1"), end_label=.Is("Q2"), highlight_key="email", data=.Is(%s), format_value=fn(v : Double) -> String { arc_charts::fmt_fixed(v, 1) + "%%" })
    }'''%arr(items)
    charts['sparkline']='''{
      let _ = arc::Sparkline(b, label=.Is("Daily active users"), data=.Is([2318.0, 2402.0, 2376.0, 2451.0, 2433.0, 2390.0, 2486.0]), labels=.Is(["Sep 15", "Sep 16", "Sep 17", "Sep 18", "Sep 19", "Sep 20", "Sep 21"]), value=.Is("2,486"), change=.Is("+7.2%"), tone=.Success, width=360.0, height=99.0)
    }'''
    charts['gauge']='''{
      let _ = arc::Gauge(b, label=.Is("Workspace health"), value=.Is(72.0), detail=.Is("14 of 20 checks passing"), thresholds=[arc::gauge_band(0.0, .Danger, "At risk"), arc::gauge_band(40.0, .Warning, "Needs work"), arc::gauge_band(70.0, .Success, "Healthy")])
    }'''
    # heatmap
    labs=[l[2] for l in ref('activity-heatmap')['labels'] if l[1]=='gridcell']
    months={m:i+1 for i,m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'])}
    days=[]
    for l in labs:
        m=re.match(r'(No|[\d,]+) contributions?, \w+, (\w+) (\d+), (\d+)',l)
        if not m: continue
        c=0 if m.group(1)=='No' else int(m.group(1).replace(',',''))
        days.append((int(m.group(4)),months[m.group(2)],int(m.group(3)),c))
    days.sort()
    charts['activity-heatmap']='''{
      let counts = %s
      let days : Array[arc_charts::ArcDay] = []
      let t0 = arc_charts::date_ms(%d, %d, %d)
      let two = fn(n : Int) -> String { if n < 10 { "0" + n.to_string() } else { n.to_string() } }
      for i, c in counts {
        let (y, m, d) = arc_charts::ymd_of(t0 + i.to_double() * arc_charts::day_ms)
        days.push(arc::activity_day(y.to_string() + "-" + two(m) + "-" + two(d), c))
      }
      let _ = arc::ActivityHeatmap(b, label=.Is("Contributions in 2025"), period=.Is("2025"), days=.Is(days), actions=fn(h : view::View) -> Unit {
        // room for the demo's year switch (drawn by the frame where the reference has it)
        let _ = h.box(fn(sp : view::View) -> Unit { let _ = sp.size(180.0, 40.0) })
      })
    }'''%(arr([D(d[3]) for d in days]), days[0][0], days[0][1], days[0][2])
    # ridgeline
    t=ref('ridgeline')['tables'][0]
    ser=[]
    for r in t[1:]:
        med,q1,q3,lo,hi,n=num(r[1]),num(r[2]),num(r[3]),num(r[4]),num(r[5]),int(num(r[6]))
        ser.append('px_ridge(%s, %s, %s, %s, %s, %s, %d)'%(S(r[0]),D(lo),D(q1),D(med),D(q3),D(hi),n))
    charts['ridgeline']='''{
      let _ = arc::Ridgeline(b, label=.Is("Daily highs"), unit="°", domain=(-10.0, 40.0), series=.Is(%s))
    }'''%arr(ser)
    # treemap
    t=ref('treemap')['tables'][0]
    tree={}
    for r in t[1:]:
        path=[p.strip() for p in r[0].split('/')]
        node=tree
        for p in path:
            node=node.setdefault(p,{})
        node['__v']=num(r[1]); node['__c']=num(r[3])
    def emit(name,node,prefix):
        kids=[k for k in node if not k.startswith('__')]
        nid=(prefix+'/'+name).strip('/').lower().replace(' ','-')
        if not kids:
            return 'arc::tree_leaf(%s, %s, %s, color=%s)'%(S(nid),S(name),D(node.get('__v',0)),D(node.get('__c',0)))
        return 'arc::tree_branch(%s, %s, %s)'%(S(nid),S(name),arr([emit(k,node[k],nid) for k in kids]))
    charts['treemap']='''{
      let _ = arc::Treemap(b, label=.Is("ARR"), color_label="Growth", format_color=fn(v : Double) -> String { "+" + arc_charts::fmt_grouped(v) + "%%" }, format_value=fn(v : Double) -> String { if v >= 1.0e6 { "$" + arc_charts::fmt_grouped(v / 1.0e6, decimals=1, keep_zeros=true) + "M" } else { "$" + arc_charts::fmt_compact(v) } }, height=420.0, data=.Is(arc::tree_branch("all", "All regions", %s)))
    }'''%arr([emit(k,tree[k],'') for k in tree])
    lb=[l[2] for l in ref('split-bar')['labels'] if l[0]=='BUTTON']
    segs=[]
    for l in lb:
        name,share=l.rsplit(', ',1)
        segs.append('arc::split_segment(%s, %s, %s)'%(S(name.lower().replace(' ','-')),S(name),D(round(num(share)/100*99300))))
    charts['split-bar']='''{
      let _ = arc::SplitBar(b, title=.Is("Traffic by source"), description=.Is("Sessions on northwind.shop"), unit="sessions", segments=.Is(%s))
    }'''%arr(segs)
    t=ref('beeswarm')['tables'][0]
    cat={'Enterprise':'enterprise','Mid-market':'mid','Self-serve':'self'}
    its=[]
    for i,r in enumerate(t[1:]):
        its.append('arc::swarm_item(%s, %s, %s, [("mrr", %s), ("seats", %s), ("months", %s)])'%(S('c%d'%i),S(r[0]),S(cat.get(r[1],r[1])),D(num(r[2])),D(num(r[3])),D(num(r[4]))))
    charts['beeswarm']='''{
      let metrics = [arc::swarm_metric("mrr", "MRR", log=true, format=fn(v : Double) -> String { "$" + arc_charts::fmt_grouped(v) }, format_tick=fn(v : Double) -> String { "$" + arc_charts::fmt_compact(v) }), arc::swarm_metric("seats", "Seats", log=true), arc::swarm_metric("months", "Tenure")]
      let cats = [arc::swarm_category("enterprise", "Enterprise"), arc::swarm_category("mid", "Mid-market"), arc::swarm_category("self", "Self-serve")]
      let _ = arc::Beeswarm(b, label=.Is("Customers by MRR"), data=.Is(%s), metrics=metrics, metric=.Is("mrr"), categories=.Is(cats), summarize=fn(items : Array[arc_charts::ArcSwarmItem], _b : Bool) -> String {
        let mut total = 0.0
        for it in items {
          for kv in it.values {
            if kv.0 == "mrr" {
              total = total + kv.1
            }
          }
        }
        "\\{items.length()} customers, $" + arc_charts::fmt_compact(total) + " MRR"
      })
    }'''%arr(its)
    t=ref('sunburst')['tables'][0]
    tree={}
    for r in t[1:]:
        path=[p.strip() for p in r[0].split('/')]
        node=tree
        for p in path:
            node=node.setdefault(p,{})
        node['__v']=num(r[1])
    def emit2(name,node,prefix):
        kids=[k for k in node if not k.startswith('__')]
        nid=(prefix+'/'+name).strip('/').lower()
        if not kids:
            return 'arc::tree_leaf(%s, %s, %s)'%(S(nid),S(name),D(node.get('__v',0)))
        return 'arc::tree_branch(%s, %s, %s)'%(S(nid),S(name),arr([emit2(k,node[k],nid) for k in kids]))
    charts['sunburst']='''{
      let _ = arc::Sunburst(b, label=.Is("Cloud spend, September"), format_value=fn(v : Double) -> String { "$" + arc_charts::fmt_grouped(v / 1000.0, decimals=1, keep_zeros=true) + "K" }, data=.Is(arc::tree_branch("all", "All teams", %s)))
    }'''%arr([emit2(k,tree[k],'') for k in tree])
    t=ref('sankey-flow')['tables'][0]
    nodes=[]
    for r in t[1:]:
        for n in (r[0],r[1]):
            if n not in nodes: nodes.append(n)
    order_pref=['Organic','Paid','Referral','Activated','Not activated','Free','Pro','Team','Retained','Churned']
    nodes=sorted(nodes,key=lambda n: order_pref.index(n) if n in order_pref else 99)
    nid=lambda n: n.lower().replace(' ','-')
    charts['sankey-flow']='''{
      let _ = arc::SankeyFlow(b, label=.Is("Signup journey"), unit="people", total_label="signups", columns=["Source", "Activation", "Plan", "90 days"], default_particles=false, nodes=.Is(%s), links=.Is(%s))
    }'''%(arr(['arc::sankey_node(%s, %s)'%(S(nid(n)),S(n)) for n in nodes]), arr(['arc::sankey_link(%s, %s, %s)'%(S(nid(r[0])),S(nid(r[1])),D(num(r[2]))) for r in t[1:]]))
    t=ref('funnel-chart')['tables'][0]
    charts['funnel-chart']='''{
      let _ = arc::FunnelChart(b, label=.Is("Checkout funnel"), unit="sessions", flow=.Is(false), segments=.Is([arc::funnel_segment("mobile", "Mobile"), arc::funnel_segment("desktop", "Desktop")]), stages=.Is(%s))
    }'''%arr(['arc::funnel_stage(%s, %s, values=[("mobile", %s), ("desktop", %s)])'%(S(nid(r[0])),S(r[0]),D(num(r[1])),D(num(r[2]))) for r in t[1:]])
    t=ref('radar-chart')['tables'][0]
    axes=['arc::radar_axis(%s, %s)'%(S(nid(r[0])),S(r[0])) for r in t[1:]]
    ser=[]
    for k,h in enumerate(t[0][1:]):
        ser.append('arc::radar_series(%s, %s, %s)'%(S(nid(h)),S(h),arr(['(%s, %s)'%(S(nid(r[0])),D(num(r[k+1]))) for r in t[1:]])))
    charts['radar-chart']='''{
      let _ = arc::RadarChart(b, label=.Is("Office locations"), axes=.Is(%s), series=.Is(%s))
    }'''%(arr(axes),arr(ser))
    t=ref('realtime-stream')['tables'][0]
    vals=[num(r[1]) for r in t[1:]]
    charts['realtime-stream']='''{
      let vals = %s
      let pts : Array[arc_charts::ArcStreamPoint] = []
      // sixty readings half a second apart: the table's last twenty after a quieter forty (with the spike the preview shows)
      for i in 0..<60 {
        let v = if i >= 40 { vals[i - 40] } else if i >= 16 && i <= 18 { 380.0 + (if i == 17 { 60.0 } else { 0.0 }) } else { vals[i %% 20] - 4.0 }
        pts.push(arc::stream_point(1.0e12 + i.to_double() * 500.0, v, anomaly=if i == 17 { "Spike" } else { "" }))
      }
      let _ = arc::RealtimeStream(b, label=.Is("p95 latency"), unit="ms", interval=500.0, points=.Is(pts))
    }'''%arr([D(v) for v in vals])
    t=ref('race-bar-chart')['tables'][0]
    grp={'Oak lounge chair':'furniture','Walnut sideboard':'furniture','Mushroom lamp':'lighting','Ceramic lamp':'lighting','Linen throw':'textiles','Wool rug':'textiles','Striped pillow':'textiles','Stoneware cups':'tableware','Stacked bowls':'tableware','Glass carafe':'tableware'}
    items=['arc::race_item(%s, %s, group=%s)'%(S(nid(r[0])),S(r[0]),S(grp.get(r[0],''))) for r in t[1:]]
    frames=[]
    for k,per in enumerate(t[0][1:]):
        frames.append('arc::race_frame(%s, %s)'%(S(per),arr(['(%s, %s)'%(S(nid(r[0])),D(num(r[k+1]))) for r in t[1:]])))
    charts['race-bar-chart']='''{
      let groups = [arc::race_group("furniture", "Furniture"), arc::race_group("lighting", "Lighting"), arc::race_group("textiles", "Textiles"), arc::race_group("tableware", "Tableware")]
      let _ = arc::RaceBarChart(b, label=.Is("Revenue by product"), auto_play=false, highlight="oak-lounge-chair", format_value=fn(v : Double) -> String { "$" + arc_charts::fmt_compact(v) }, format_tick=fn(v : Double) -> String { "$" + arc_charts::fmt_compact(v) }, items=.Is(%s), frames=.Is(%s), groups=.Is(groups))
    }'''%(arr(items),arr(frames))

    out=['// Wave 4B pixel frames: each chart in a frame the size of its reference preview, its demo card, words and controls',
         '// placed where the reference lays them out (measured from the live page), the chart where the reference\'s figure',
         '// is, fed the reference demo\'s data (as its screen reader table publishes it). Generated; the data is the demo\'s.',
         '','import "arc"','import "arc_charts"','import "view"','']
    out.append('fn w4b_px_scene(f : view::View, slug : String) -> Unit {')
    out.append('  match slug {')
    for s in order:
        L=lay[s]
        out.append(f'    {S(s)} => {{')
        out.extend(['  '+l for l in frame_code(s)])
        fig=L['figure']
        if fig is None:
            # the heatmap is its card's whole content: inside the card padding
            x,y,w,h=L['card']; fig=[x+21,y+21,w-42,h-42]
        if s=='gauge':
            out.append('      w4b_round_button(f, 278.0, 356.5, "−")')
            out.append('      w4b_round_button(f, 318.0, 356.5, "+")')
        x,y,w,h=fig
        out.append(f'      w4b_put(f, {D(x)}, {D(y)}, {D(w)}, fn(b : view::View) -> Unit ' + (charts[s] if charts[s].startswith('{') else '{\n      '+charts[s]+'\n    }') + ')')
        out.append('    }')
    out.append('    _ => ()')
    out.append('  }')
    out.append('}')
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out)+'\n')
    print('ok', sum(len(c) for c in charts.values()))


# Each wave whose audit frames are generated: the file written and its generator.
FRAMES = {
    "w4b": ("packages/arc_shots/src/w4b_px.pion", frames_w4b),
}


def frames_main(argv):
    ap = argparse.ArgumentParser(prog="parity_px.py frames", description="Generate a wave's audit frames as Pion.")
    ap.add_argument("--wave", default="w4b", choices=sorted(FRAMES))
    ap.add_argument("--ref", default=CACHE)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    path, make = FRAMES[a.wave]
    make(a.ref, a.out or os.path.join(ROOT, path))
    return 0


# ---------------------------------------------------------------- the command





def block_main(argv):
    """Compare native-scale block frames. Keep one alignment for the entire action."""
    import subprocess
    import tempfile
    from pathlib import Path

    ap = argparse.ArgumentParser(prog="parity_px.py block")
    ap.add_argument("slug")
    ap.add_argument("theme", choices=("light", "dark"))
    ap.add_argument("--ref", type=Path, required=True, help="directory with the original 2x captures, or their parent")
    ap.add_argument("--out", type=Path, default=Path("shots/parity"))
    ap.add_argument("--cand", type=Path, help="compare an existing arc_shots output directory without rendering")
    ap.add_argument("--renderer", help="prebuilt arc_shots executable (defaults to pionc run)")
    a = ap.parse_args(argv)
    try:
        from PIL import Image, ImageChops, ImageStat
    except ImportError:
        ap.error("block comparisons require Pillow")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", a.slug):
        ap.error("expected a block slug")
    try:
        fonts = reference_faces(os.environ.get("ARC_FONT_DIR"))
    except (OSError, ValueError) as err:
        ap.error(str(err))
    name = f"{a.slug}-{a.theme}"
    keys = ["rest", "act1_mid", "act1_settled"]
    matches = list(a.ref.rglob(f"{name}-meta.json"))
    if len(matches) != 1:
        ap.error(f"expected a single reference in {a.ref} for {name}, got {len(matches)}")
    meta = json.loads(matches[0].read_text())
    if meta.get("scale") != 2 or meta.get("status") != "OK":
        ap.error("invalid reference status or scale")
    size = tuple(2 * meta["clipBox"][d] for d in ("width", "height"))
    a.out.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix=name + "-", dir=a.out)).resolve()
    cand = a.cand or out
    if not a.cand:
        env = dict(os.environ, ARC_FONT_DIR=str(Path(os.environ["ARC_FONT_DIR"]).resolve()),
                   ARC_SHOTS_SET="v2-blocks", ARC_SHOTS_ONLY=a.slug,
                   ARC_SHOTS_V2_THEME=a.theme, ARC_SHOTS_OUT=str(out), ARC_SHOTS_V2_STILL="",
                   ARC_SHOTS_PARITY="", ARC_SHOTS_V2_FRAME="60", ARC_SHOTS_V2_MID_FRAME="68",
                   ARC_SHOTS_V2_DYN_FRAME="90", ARC_SHOTS_V2_HEIGHT=str(meta["clipBox"]["height"]))
        cmd = [str(Path(a.renderer).resolve())] if a.renderer else [env.get("PIONC", "pionc"), "run", "packages/arc_shots"]
        subprocess.run(cmd, check=True, env=env, cwd=ROOT, stdout=sys.stderr)

    def read(path, bg=None):
        with Image.open(path) as im:
            if im.size != size:
                ap.error(f"{path}: expected {size} at 2x, got {im.size}")
            if im.mode == "RGBA":
                canvas = Image.new("RGB", size, bg or (255, 255, 255))
                canvas.paste(im, mask=im.getchannel("A"))
                return canvas
            return im.convert("RGB")

    refs = [read(matches[0].parent / f"{name}-{key}.png") for key in keys]
    ground = refs[0].getpixel((1, 1))
    paths = [cand / f"v2-{name}-{key}.png" for key in keys]
    if not all(p.is_file() for p in paths):
        ap.error("missing candidate frames: " + ", ".join(str(p) for p in paths if not p.is_file()))
    raw = [read(p, ground) for p in paths]
    w, h = size

    def shift(im, x, y):
        canvas = Image.new("RGB", size, ground)
        canvas.paste(im, (x, y))
        return canvas

    def score(dx, dy):
        diff = ImageChops.difference(refs[0], shift(raw[0], dx, dy))
        return sum(ImageStat.Stat(diff).sum), abs(dx) + abs(dy)

    # Same +/- 2pt registration window as the batch comparison. Never fit motion separately.
    dx, dy = min(((x, y) for y in range(-4, 5) for x in range(-4, 5)), key=lambda xy: score(*xy))
    frames = [shift(im, dx, dy) for im in raw]

    def delta(left, right):
        r, g, b = ImageChops.difference(left, right).split()
        return ImageChops.lighter(ImageChops.lighter(r, g), b)

    def change(row):
        return [delta(row[0], frame).getextrema()[1] for frame in row[1:]]

    results = {}
    for key, ref, frame in zip(keys, refs, frames):
        heat = delta(ref, frame)
        results[key] = round(100 * sum(heat.histogram()[25:]) / (w * h), 4)
        if key == "rest":
            dim = ref.point(lambda v: v * 90 // 255)
            red = Image.new("RGB", size, (255, 0, 0))
            heatmap = Image.composite(red, dim, heat.point(lambda v: min(255, v * 4) if v > 2 else 0))
            triple = Image.new("RGB", (3 * w, h))
            for col, image in enumerate((ref, frame, heatmap)):
                triple.paste(image, (col * w, 0))
            triple.save(out / f"pair-{name}.png")
    strip = Image.new("RGB", (3 * w, 2 * h))
    for y, row in enumerate((refs, frames)):
        for x, image in enumerate(row):
            strip.paste(image, (x * w, y * h))
    strip.save(out / f"filmstrip-{name}.png")
    warnings = []
    if a.cand:
        warnings.append("External frames: verify renderer font hashes independently")
    if a.slug == "lead-scoring":
        warnings.append("Inspect the lower edge for page content outside the preview")
    for side, row in (("reference", refs), ("candidate", raw)):
        mid, end = change(row)
        if not end:
            warnings.append(f"{side}: 动态证据无效 (" + ("identical endpoints despite intermediate change" if mid else "all frames identical") + ")")
    result = dict(slug=a.slug, theme=a.theme, scale=2, size=size, locked_offset=[dx, dy],
                  diff24_pct=results, ref_delta=change(refs), cand_delta=change(raw),
                  warnings=warnings, output=str(out), font_sha256=fonts,
                  reference_dir=str(matches[0].resolve().parent), candidate_dir=str(cand.resolve()))
    report = json.dumps(result, indent=2, ensure_ascii=False)
    (out / "metrics.json").write_text(report + "\n")
    print(report)
    return 0


# Static Google Fonts files and their SIL Open Font License texts.
FONT_FILES = {
    "Inter-OFL.txt": (
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/inter/OFL.txt",
        "5b9321a4298cfeb6b34354164a1c3afc3db114569984c502b9b35d988fd58c57",
    ),
    "Inter-400.ttf": (
        "https://fonts.gstatic.com/s/inter/v21/UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuLyfMZg.ttf",
        "1b08e7fc267a5c7e1d614100f604b83e7e8a0be241f0f288faa2b3ac93a683ba",
    ),
    "Inter-500.ttf": (
        "https://fonts.gstatic.com/s/inter/v21/UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuI6fMZg.ttf",
        "8c883f63b2c4157d997319f2c8bc6995ed4357ef371940d31ca159004a4aae63",
    ),
    "Inter-600.ttf": (
        "https://fonts.gstatic.com/s/inter/v21/UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuGKYMZg.ttf",
        "e7a1aaf7eda9f2fad4131725fa556265ec75ca7b2d756260173a040363e8d4f7",
    ),
    "Inter-700.ttf": (
        "https://fonts.gstatic.com/s/inter/v21/UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuFuYMZg.ttf",
        "b37284b5701b6b168dfc770aa1a4ac492106422fd3ba76bc7641e37434e8019c",
    ),
    "Geist-OFL.txt": (
        "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/geist/OFL.txt",
        "1781d2806a07d91c4edf4740b88449fab7d0eadad53f7c351b94cd4d4eb8c00f",
    ),
    "Geist-400.ttf": (
        "https://fonts.gstatic.com/s/geist/v5/gyBhhwUxId8gMGYQMKR3pzfaWI_RnOM4nQ.ttf",
        "ccce59465ae5c61930ada5453834f60500fbd95084d85db63e0e65fad0125455",
    ),
    "Geist-500.ttf": (
        "https://fonts.gstatic.com/s/geist/v5/gyBhhwUxId8gMGYQMKR3pzfaWI_RruM4nQ.ttf",
        "a8eefb873ba9c9020665f8a98302697ce1f3b79ab2deef6ee508c0ca6a82e876",
    ),
    "Geist-600.ttf": (
        "https://fonts.gstatic.com/s/geist/v5/gyBhhwUxId8gMGYQMKR3pzfaWI_RQuQ4nQ.ttf",
        "7171f481b121803d007f5c6c76cd9988c0d41cce4202db9a18dff9945505d36d",
    ),
    "Geist-700.ttf": (
        "https://fonts.gstatic.com/s/geist/v5/gyBhhwUxId8gMGYQMKR3pzfaWI_Re-Q4nQ.ttf",
        "1a9874b3be0fc168692a3d2327bccb4d28835653d3b91537a755296a467a83e3",
    ),
}


def reference_faces(directory):
    """Check the family and weight inside each static TrueType file, not just its name."""
    import hashlib
    import struct
    from pathlib import Path

    if not directory:
        raise ValueError("set ARC_FONT_DIR to the directory containing Inter and Geist (400/500/600/700)")
    hashes = {}
    for weight in (400, 500, 600, 700):
        path = Path(directory) / f"Inter-{weight}.ttf"
        data = path.read_bytes()
        try:
            if data[:4] != b"\x00\x01\x00\x00":
                raise ValueError(f"{path}: expected a TrueType file")
            tables = {}
            for i in range(struct.unpack_from(">H", data, 4)[0]):
                tag, _, offset, size = struct.unpack_from(">4sIII", data, 12 + 16 * i)
                tables[tag] = data[offset:offset + size]
            # The Apple UI font slot activates cv11 when available, even if
            # this file maps U+0061 to a double-storey glyph by default.
            if b"GSUB" in tables:
                gsub = tables[b"GSUB"]
                features = struct.unpack_from(">H", gsub, 6)[0]
                count = struct.unpack_from(">H", gsub, features)[0]
                for i in range(count):
                    tag, _ = struct.unpack_from(">4sH", gsub, features + 2 + i * 6)
                    if tag == b"cv11":
                        raise ValueError(f"{path}: cv11 changes the UI glyph for a. Use static web Inter without cv11.")
            names = tables[b"name"]
            _, count, start = struct.unpack_from(">HHH", names)
            families = set()
            for i in range(count):
                platform, _, _, key, size, offset = struct.unpack_from(">6H", names, 6 + i * 12)
                if platform in (0, 3) and key in (1, 16):
                    families.add(names[start + offset:start + offset + size].decode("utf-16-be"))
            if "Inter" not in families or struct.unpack_from(">H", tables[b"OS/2"], 4)[0] != weight:
                raise ValueError(f"{path}: expected Inter weight {weight}")
        except (KeyError, struct.error, UnicodeError) as err:
            raise ValueError(f"{path}: invalid font tables") from err
        hashes[path.name] = hashlib.sha256(data).hexdigest()
        if hashes[path.name] != FONT_FILES[path.name][1]:
            raise ValueError(f"{path}: unexpected Inter file")
        path = Path(directory) / f"Geist-{weight}.ttf"
        hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if hashes[path.name] != FONT_FILES[path.name][1]:
            raise ValueError(f"{path}: unexpected Geist file")
    return hashes


def fonts_main(argv):
    import hashlib
    import tempfile
    from pathlib import Path
    from urllib.request import urlopen

    ap = argparse.ArgumentParser(prog="parity_px.py fonts")
    ap.add_argument("--download", action="store_true", help="fetch missing files into ARC_FONT_DIR")
    args = ap.parse_args(argv)
    if not os.environ.get("ARC_FONT_DIR"):
        ap.error("set ARC_FONT_DIR to a dedicated font directory")
    folder = Path(os.environ["ARC_FONT_DIR"])
    try:
        if args.download:
            folder.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=folder) as temp:
                for name, (url, digest) in FONT_FILES.items():
                    target = folder / name
                    if target.exists():
                        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
                            ap.error(f"{target}: unexpected file, use an empty directory")
                        continue
                    with urlopen(url, timeout=30) as response:
                        data = response.read()
                    if hashlib.sha256(data).hexdigest() != digest:
                        ap.error(f"{name}: download checksum mismatch")
                    staged = Path(temp) / name
                    staged.write_bytes(data)
                    staged.replace(target)
        print(json.dumps(reference_faces(folder), indent=2))
    except (ValueError, OSError) as exc:
        ap.error(str(exc))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "block":
        return block_main(argv[1:])
    if argv and argv[0] == "fonts":
        return fonts_main(argv[1:])
    if argv and argv[0] == "frames":
        return frames_main(argv[1:])
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--wave", required=True, choices=sorted(WAVES))
    ap.add_argument("--ref", default=CACHE)
    ap.add_argument("--cand", required=True)
    ap.add_argument("--out", default="shots/parity")
    ap.add_argument("--only", help="one slug")
    ap.add_argument("--slugs", default="", help="some slugs, comma-separated")
    ap.add_argument("--themes", default="light,dark")
    ap.add_argument("--cases", default="", help="override cases per slug, comma-separated (e.g. rest,narrow)")
    ap.add_argument("--accent", default=None, help="reference/candidate accent (default blue for v2-wave13, neutral otherwise; v2-wave13 supports all)")
    ap.add_argument("--json", dest="json")
    ap.add_argument("--search", type=int, default=48, help="preview method: how far (2x pixels) to look for the offset")
    a = ap.parse_args(argv)
    if a.accent is None:
        a.accent = "blue" if a.wave == "v2-wave13" else "neutral"
    a.json_out = a.json
    method, all_slugs = WAVES[a.wave]
    slugs = [a.only] if a.only else ([s for s in a.slugs.split(",") if s] or all_slugs)
    return run_preview(a, slugs) if method == "preview" else run_content(a, slugs)


if __name__ == "__main__":
    sys.exit(main())
