#!/usr/bin/env python3
"""Full-pipeline renderer for 7repo.mov -> exports/7repo_final.mp4
Applies:
- High-res 1080x1920 canvas
- Midnight color grade to raw footage
- 100% solid, fully opaque cards in upper wall space (0-26% height, zero face obstruction)
- Completely covered CapCut watermark (gradient vignette + corner matte)
- 7-segment progress bar & status pills
- Playfair Display italic kinetic captions word-synced over collar
- Mastered audio + quiet tactile SFX bed
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/home/rishabh/Downloads/Claude-editor"
RAW_VIDEO = os.path.join(BASE_DIR, "raw footage/7repo.mov")
AUDIO_FILE = "/tmp/claude_video_analysis/final_audio.wav"
OUTPUT_FILE = os.path.join(BASE_DIR, "exports/7repo_final.mp4")

FONT_SERIF = os.path.join(BASE_DIR, "kit/fonts/PlayfairDisplay.ttf")
FONT_MONO = os.path.join(BASE_DIR, "kit/fonts/JetBrainsMono.ttf")

W, H = 1080, 1920
FPS = 30
TOTAL_FRAMES = 1371 # 45.7s * 30

f_step = ImageFont.truetype(FONT_MONO, 22)
f_tag = ImageFont.truetype(FONT_MONO, 20)
f_crumb = ImageFont.truetype(FONT_MONO, 22)
f_badge = ImageFont.truetype(FONT_MONO, 22)
f_title = ImageFont.truetype(FONT_SERIF, 40)
f_sub = ImageFont.truetype(FONT_MONO, 22)
f_cap = ImageFont.truetype(FONT_SERIF, 58)

# Colors
GOLD = (232, 154, 60, 255)
GOLD2 = (244, 180, 12, 255)
BLUE = (74, 144, 226, 255)
EMERALD = (47, 174, 91, 255)
CORAL = (231, 111, 81, 255)
CREAM = (244, 243, 237, 255)
INK = (26, 26, 46, 255)

# Captions timeline: (start_t, end_t, text)
CAPTIONS = [
    (0.00, 1.40, "creating AI agents"),
    (1.40, 2.20, "save these"),
    (2.20, 3.04, "7 GitHub repos"),
    (3.04, 4.12, "1. Browser Use"),
    (4.12, 6.20, "opens real browser"),
    (6.20, 8.10, "whole workflow"),
    (8.10, 9.88, "human controls"),
    (9.88, 11.20, "clicking pages"),
    (11.20, 12.72, "filling forms"),
    (12.72, 13.92, "2. Agent Memory"),
    (13.92, 16.50, "persistent memory"),
    (16.50, 19.44, "never from zero"),
    (19.44, 21.00, "learns to shift"),
    (21.00, 22.68, "task to task"),
    (22.68, 24.44, "3. Scientific Skills"),
    (24.44, 26.50, "160+ skills"),
    (26.50, 28.64, "research assistant"),
    (28.64, 29.96, "4. Diagram Design"),
    (29.96, 31.50, "clean diagrams"),
    (31.50, 33.08, "cloud workflows"),
    (33.08, 35.32, "5. Cybersecurity"),
    (35.32, 36.84, "modern coding"),
    (36.84, 38.60, "6. Harness Engineering"),
    (38.60, 40.48, "orchestration patterns"),
    (40.48, 42.52, "7. Open Viking Context"),
    (42.52, 44.00, "want 7 repos?"),
    (44.00, 45.70, "comment “REPOS”")
]

def get_caption(t):
    for s, e, txt in CAPTIONS:
        if s <= t < e:
            return txt
    return ""

def render_overlay_frame(t):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 1. Bottom CapCut watermark mask (gradient fade y=1680 to 1920 + corner patch)
    for y in range(1680, 1920):
        alpha = int(255 * ((y - 1680) / 240.0)**1.1)
        d.line([(0, y), (W, y)], fill=(12, 14, 18, alpha))
    d.rounded_rectangle([0, 1740, 260, 1920], radius=16, fill=(12, 14, 18, 255))

    # 2. Top Progress Header (100% opaque)
    d.rounded_rectangle([36, 26, W - 36, 105], radius=18, fill=(14, 18, 26, 255), outline=(48, 60, 84, 255), width=2)

    # Step logic & segments
    if t < 3.04:
        step_str = "THE HOOK"
        tag_str = "7 AI AGENTS"
        active_segs = 1
    elif t < 12.72:
        step_str = "REPO 01 / 07"
        tag_str = "BROWSER-USE"
        active_segs = 1
    elif t < 22.68:
        step_str = "REPO 02 / 07"
        tag_str = "AGENT MEMORY"
        active_segs = 2
    elif t < 28.64:
        step_str = "REPO 03 / 07"
        tag_str = "SCIENTIFIC SKILLS"
        active_segs = 3
    elif t < 33.08:
        step_str = "REPO 04 / 07"
        tag_str = "DIAGRAM DESIGN"
        active_segs = 4
    elif t < 36.84:
        step_str = "REPO 05 / 07"
        tag_str = "CYBERSECURITY"
        active_segs = 5
    elif t < 40.48:
        step_str = "REPO 06 / 07"
        tag_str = "HARNESS PATTERNS"
        active_segs = 6
    elif t < 42.52:
        step_str = "REPO 07 / 07"
        tag_str = "CONTEXT DB"
        active_segs = 7
    else:
        step_str = "ALL 7 REPOS"
        tag_str = "COMMENT REPOS"
        active_segs = 7

    d.text((56, 38), step_str, font=f_step, fill=GOLD2)
    tw = d.textlength(tag_str, font=f_tag)
    d.text((W - 56 - tw, 38), tag_str, font=f_tag, fill=BLUE)

    # 7 Segment bars
    seg_w = (W - 112) // 7
    for i in range(7):
        sx = 56 + i * seg_w
        col = GOLD2 if i < active_segs else (50, 58, 72, 255)
        d.rounded_rectangle([sx, 76, sx + seg_w - 6, 84], radius=4, fill=col)

    # 3. Floating UI Card in Upper Wall Space (y = 125 to 495, 100% OPAQUE)
    cx0, cy0, cx1, cy1 = 36, 125, W - 36, 495

    if t < 3.04:
        # Hook Floating Pill
        d.rounded_rectangle([cx0 + 100, cy0 + 80, cx1 - 100, cy0 + 220], radius=45, fill=(244, 243, 237, 255), outline=GOLD2, width=3)
        d.text((cx0 + 210, cy0 + 105), "[AI] 7 AGENT REPOS", font=f_title, fill=INK)
        d.text((cx0 + 310, cy0 + 165), "SAVE THESE RIGHT NOW", font=f_sub, fill=(100, 100, 115, 255))

    elif t < 9.88:
        # Repo 1: Browser Use
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 120))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(244, 243, 237, 255), outline=GOLD, width=2)
        # Header
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(235, 233, 223, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(235, 233, 223, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 280, cy0 + 14), "browser-use.py", font=f_crumb, fill=INK)

        # Badge + Title
        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 170, cy0 + 104], radius=6, fill=(242, 225, 202, 255), outline=GOLD, width=1)
        d.text((cx0 + 42, cy0 + 73), "REPO #01", font=f_badge, fill=GOLD)
        d.text((cx0 + 24, cy0 + 115), "Browser-Use", font=f_title, fill=INK)

        # 3 Flow Nodes (Opaque white with crisp border)
        fn_w = 280
        nodes = [("Browser", "Real Chrome"), ("Actions", "DOM & Click"), ("Control", "Human-like")]
        for ni, (nt, nb) in enumerate(nodes):
            nx = cx0 + 24 + ni * (fn_w + 35)
            ny = cy0 + 185
            d.rounded_rectangle([nx, ny, nx + fn_w, ny + 120], radius=12, fill=(255, 255, 255, 255), outline=(215, 215, 225, 255), width=1)
            d.text((nx + 20, ny + 20), nt, font=f_sub, fill=INK)
            d.text((nx + 20, ny + 62), nb, font=f_crumb, fill=(100, 105, 115, 255))
            if ni < 2:
                d.text((nx + fn_w + 10, ny + 40), "→", font=f_title, fill=GOLD)

    elif t < 12.72:
        # Repo 1 Evidence: Form Auto-Fill
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 120))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(244, 243, 237, 255), outline=BLUE, width=2)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(235, 233, 223, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(235, 233, 223, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 280, cy0 + 14), "agent_auth.py", font=f_crumb, fill=INK)

        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 190, cy0 + 104], radius=6, fill=(210, 230, 252, 255), outline=BLUE, width=1)
        d.text((cx0 + 42, cy0 + 73), "LIVE PROOF", font=f_badge, fill=BLUE)
        d.text((cx0 + 24, cy0 + 115), "Automated Form Fill", font=f_title, fill=INK)

        # Inputs & Button (Opaque)
        d.rounded_rectangle([cx0 + 24, cy0 + 180, cx1 - 24, cy0 + 230], radius=8, fill=(255, 255, 255, 255), outline=(200, 200, 215, 255), width=1)
        d.text((cx0 + 40, cy0 + 192), "Name: Rishabh Dev", font=f_sub, fill=INK)
        d.rounded_rectangle([cx0 + 24, cy0 + 242, cx1 - 24, cy0 + 292], radius=8, fill=(255, 255, 255, 255), outline=(200, 200, 215, 255), width=1)
        d.text((cx0 + 40, cy0 + 254), "Action: Auto-Execute DOM", font=f_sub, fill=INK)
        d.rounded_rectangle([cx0 + 24, cy0 + 306, cx1 - 24, cy0 + 356], radius=8, fill=BLUE)
        d.text((cx0 + 360, cy0 + 318), "✓ All on its own", font=f_sub, fill=(255, 255, 255, 255))

    elif t < 22.68:
        # Repo 2: Agent Memory
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 140))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(20, 26, 38, 255), outline=GOLD, width=2)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(12, 16, 24, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(12, 16, 24, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 280, cy0 + 14), "agentmemory.db", font=f_crumb, fill=CREAM)

        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 170, cy0 + 104], radius=6, fill=(48, 44, 38, 255), outline=GOLD, width=1)
        d.text((cx0 + 42, cy0 + 73), "REPO #02", font=f_badge, fill=GOLD)
        d.text((cx0 + 24, cy0 + 115), "Agent Memory", font=f_title, fill=CREAM)

        if t < 19.44:
            d.rounded_rectangle([cx0 + 24, cy0 + 185, cx1 - 24, cy0 + 235], radius=8, fill=(24, 52, 42, 255), outline=EMERALD, width=1)
            d.text((cx0 + 40, cy0 + 198), "✓ PERSISTENT STATE ACTIVE", font=f_sub, fill=EMERALD)
            d.rounded_rectangle([cx0 + 24, cy0 + 250, cx1 - 24, cy0 + 315], radius=8, fill=(12, 16, 24, 255))
            d.text((cx0 + 40, cy0 + 268), "{ context: preserved, start_zero = False }", font=f_sub, fill=GOLD2)
        else:
            d.rounded_rectangle([cx0 + 24, cy0 + 185, cx0 + 420, cy0 + 265], radius=10, fill=(30, 42, 60, 255), outline=BLUE, width=1)
            d.text((cx0 + 45, cy0 + 210), "Task 1 (Debug)", font=f_sub, fill=CREAM)
            d.text((cx0 + 460, cy0 + 205), "→", font=f_title, fill=GOLD2)
            d.rounded_rectangle([cx0 + 530, cy0 + 185, cx1 - 24, cy0 + 265], radius=10, fill=(28, 50, 38, 255), outline=EMERALD, width=1)
            d.text((cx0 + 555, cy0 + 210), "Task 2 (Deploy)", font=f_sub, fill=CREAM)
            d.text((cx0 + 280, cy0 + 295), "Knowledge carried forward 100%", font=f_crumb, fill=GOLD2)

    elif t < 28.64:
        # Repo 3: Scientific Skills
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 140))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(42, 56, 46, 255), outline=EMERALD, width=2)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(28, 38, 30, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(28, 38, 30, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 320, cy0 + 14), "skills_catalog.json", font=f_crumb, fill=CREAM)

        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 170, cy0 + 104], radius=6, fill=(54, 56, 42, 255), outline=GOLD, width=1)
        d.text((cx0 + 42, cy0 + 73), "REPO #03", font=f_badge, fill=GOLD)
        d.text((cx0 + 24, cy0 + 115), "Scientific Agent Skills", font=f_title, fill=CREAM)

        d.text((cx0 + 36, cy0 + 185), "160+ Validated Skills", font=f_title, fill=GOLD2)
        d.rounded_rectangle([cx0 + 24, cy0 + 250, cx0 + 380, cy0 + 300], radius=8, fill=(32, 68, 48, 255), outline=EMERALD, width=1)
        d.text((cx0 + 45, cy0 + 262), "RESEARCH ASSISTANT ✓", font=f_sub, fill=EMERALD)

    elif t < 33.08:
        # Repo 4: Diagram Design
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 120))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(244, 243, 237, 255), outline=GOLD, width=2)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(235, 233, 223, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(235, 233, 223, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 320, cy0 + 14), "claude_diagram.svg", font=f_crumb, fill=INK)

        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 170, cy0 + 104], radius=6, fill=(242, 225, 202, 255), outline=GOLD, width=1)
        d.text((cx0 + 42, cy0 + 73), "REPO #04", font=f_badge, fill=GOLD)
        d.text((cx0 + 24, cy0 + 115), "Diagram Design", font=f_title, fill=INK)

        diag_boxes = [("Plan", cx0 + 24, cy0 + 180), ("Build", cx0 + 500, cy0 + 180),
                      ("Test", cx0 + 24, cy0 + 245), ("Ship", cx0 + 500, cy0 + 245)]
        for name, bx, by in diag_boxes:
            d.rounded_rectangle([bx, by, bx + 450, by + 55], radius=8, fill=(255, 255, 255, 255), outline=(210, 210, 220, 255), width=1)
            d.text((bx + 25, by + 14), f"• {name}", font=f_sub, fill=INK)
        d.rounded_rectangle([cx0 + 24, cy0 + 315, cx0 + 320, cy0 + 355], radius=6, fill=(252, 225, 218, 255), outline=CORAL, width=1)
        d.text((cx0 + 45, cy0 + 322), "Claude Code Native", font=f_crumb, fill=CORAL)

    elif t < 36.84:
        # Repo 5: Cybersecurity Skills
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 140))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(20, 26, 38, 255), outline=BLUE, width=2)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(12, 16, 24, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(12, 16, 24, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 280, cy0 + 14), "anthropic_sec.py", font=f_crumb, fill=CREAM)

        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 170, cy0 + 104], radius=6, fill=(48, 44, 38, 255), outline=GOLD, width=1)
        d.text((cx0 + 42, cy0 + 73), "REPO #05", font=f_badge, fill=GOLD)
        d.text((cx0 + 24, cy0 + 115), "Cybersecurity Skills", font=f_title, fill=CREAM)

        d.rounded_rectangle([cx0 + 24, cy0 + 185, cx1 - 24, cy0 + 245], radius=10, fill=(28, 48, 74, 255), outline=BLUE, width=1)
        d.text((cx0 + 45, cy0 + 202), "[SHIELD] 817 MITRE & NIST Skills Mapped", font=f_sub, fill=BLUE)
        d.text((cx0 + 45, cy0 + 270), "Production Security for Modern Agents", font=f_crumb, fill=CREAM)

    elif t < 40.48:
        # Repo 6: Awesome Harness Engineering
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 140))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(42, 56, 46, 255), outline=GOLD, width=2)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(28, 38, 30, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(28, 38, 30, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 320, cy0 + 14), "orchestration.py", font=f_crumb, fill=CREAM)

        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 170, cy0 + 104], radius=6, fill=(54, 56, 42, 255), outline=GOLD, width=1)
        d.text((cx0 + 42, cy0 + 73), "REPO #06", font=f_badge, fill=GOLD)
        d.text((cx0 + 24, cy0 + 115), "Harness Engineering", font=f_title, fill=CREAM)

        d.rounded_rectangle([cx0 + 24, cy0 + 185, cx1 - 24, cy0 + 245], radius=10, fill=(36, 62, 78, 255), outline=BLUE, width=1)
        d.text((cx0 + 45, cy0 + 202), "[HUB] MULTI-AGENT ORCHESTRATOR", font=f_sub, fill=BLUE)
        d.text((cx0 + 45, cy0 + 270), "Swarm Routing, Evals & Harness Patterns", font=f_crumb, fill=CREAM)

    elif t < 42.52:
        # Repo 7: Open Viking Context
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 140))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(20, 26, 38, 255), outline=CORAL, width=2)
        d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(12, 16, 24, 255))
        d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(12, 16, 24, 255))
        d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
        d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
        d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
        d.text((cx1 - 260, cy0 + 14), "openviking.ai", font=f_crumb, fill=CREAM)

        d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 240, cy0 + 104], radius=6, fill=(52, 32, 36, 255), outline=CORAL, width=1)
        d.text((cx0 + 42, cy0 + 73), "REPO #07 • FINAL", font=f_badge, fill=CORAL)
        d.text((cx0 + 24, cy0 + 115), "Open Viking Context", font=f_title, fill=CREAM)
        d.text((cx0 + 36, cy0 + 185), "Self-evolving Context Database & RAG", font=f_sub, fill=GOLD2)

    else:
        # CTA: Instagram comment box
        d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 140))
        d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(244, 243, 237, 255), outline=GOLD2, width=3)
        d.text((cx0 + 45, cy0 + 35), "ADD A COMMENT", font=f_crumb, fill=(120, 120, 130, 255))
        d.text((cx0 + 45, cy0 + 85), 'Comment "REPOS"', font=f_title, fill=INK)
        d.ellipse([cx1 - 95, cy0 + 65, cx1 - 35, cy0 + 125], fill=GOLD2)
        d.text((cx1 - 75, cy0 + 72), "↑", font=f_title, fill=(255, 255, 255, 255))
        d.text((cx0 + 45, cy0 + 175), "I will DM you the links to all 7 repositories instantly.", font=f_crumb, fill=(90, 95, 105, 255))

    # 4. Spoken Caption over Collar (y = 1580 to 1660)
    cap = get_caption(t)
    if cap:
        cap_w = d.textlength(cap, font=f_cap)
        cap_x = (W - cap_w) // 2
        cap_y = 1585
        # Rich drop shadow
        d.text((cap_x + 2, cap_y + 3), cap, font=f_cap, fill=(0, 0, 0, 245))
        d.text((cap_x + 1, cap_y + 1), cap, font=f_cap, fill=(0, 0, 0, 210))
        d.text((cap_x, cap_y), cap, font=f_cap, fill=CREAM)

    return img.tobytes()

def main():
    print(f"Starting render: {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.1f}s) at 1080x1920...")

    # FFmpeg command
    cmd = [
        "ffmpeg", "-y",
        "-i", RAW_VIDEO,
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", AUDIO_FILE,
        "-filter_complex",
        f"[0:v]scale={W}:{H}:flags=lanczos,"
        "eq=contrast=1.15:saturation=1.05,"
        "colorbalance=rs=0.04:gs=-0.04:bs=0.08[base];"
        "[base][1:v]overlay=0:0[vout]",
        "-map", "[vout]",
        "-map", "2:a",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "320k",
        "-shortest",
        OUTPUT_FILE
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    try:
        for f in range(TOTAL_FRAMES):
            t = f / FPS
            raw_bytes = render_overlay_frame(t)
            proc.stdin.write(raw_bytes)
            if f % 150 == 0:
                print(f"Rendered {f}/{TOTAL_FRAMES} frames ({t:.1f}s)...")
        proc.stdin.close()
    except Exception as e:
        print(f"Error during piping: {e}")
        proc.kill()
        sys.exit(1)

    stderr = proc.stderr.read()
    proc.wait()
    if proc.returncode != 0:
        print(f"FFmpeg failed with code {proc.returncode}:\n{stderr.decode()[-1000:]}")
        sys.exit(proc.returncode)

    print(f"\nRender completed successfully! Output: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
