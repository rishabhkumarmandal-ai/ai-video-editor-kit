#!/usr/bin/env python3
"""Ultimate production renderer for 7repo.mov -> exports/7repo_final.mp4
Features:
- Full-page GitHub repository screenshots (1 to 7) & motion graphic clips cut in dynamically
- High-energy pacing matching excat-reference.mp4 (alternating between Rishabh & full-page evidence)
- Rishabh in 100% natural uncropped framing (midnight grade)
- Floating UI cards in upper wall space during speaker moments
- 7-segment progress bar & status badges throughout
- Kinetic Playfair Display italic captions word-synced to speech
- Mastered dialogue + quiet tactile SFX bed (ding on repo reveals, click on UI, pop on cuts)
"""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = "/home/rishabh/Downloads/Claude-editor"
BASE_FRAMES_DIR = "/tmp/claude_video_analysis/base_frames"
CLIPS_DIR = "/tmp/claude_video_analysis/ref_clip_frames"
AUDIO_FILE = "/tmp/claude_video_analysis/final_audio.wav"
OUTPUT_FILE = os.path.join(BASE_DIR, "exports/7repo_final.mp4")

FONT_SERIF = os.path.join(BASE_DIR, "kit/fonts/PlayfairDisplay.ttf")
FONT_MONO = os.path.join(BASE_DIR, "kit/fonts/JetBrainsMono.ttf")

W, H = 1080, 1920
FPS = 30
TOTAL_FRAMES = 1371 # 45.7s

f_step = ImageFont.truetype(FONT_MONO, 22)
f_tag = ImageFont.truetype(FONT_MONO, 20)
f_crumb = ImageFont.truetype(FONT_MONO, 22)
f_badge = ImageFont.truetype(FONT_MONO, 22)
f_title = ImageFont.truetype(FONT_SERIF, 40)
f_sub = ImageFont.truetype(FONT_MONO, 22)
f_cap = ImageFont.truetype(FONT_SERIF, 60)

# Colors
GOLD = (232, 154, 60, 255)
GOLD2 = (244, 180, 12, 255)
BLUE = (74, 144, 226, 255)
EMERALD = (47, 174, 91, 255)
CORAL = (231, 111, 81, 255)
CREAM = (244, 243, 237, 255)
INK = (26, 26, 46, 255)

# Segment cuts map: (start_t, end_t, type, clip_dir_or_card)
# type: 'speaker' or 'clip'
TIMELINE = [
    (0.00, 1.20, "speaker", "hook"),
    (1.20, 3.04, "clip", "01_hook_graphic"),
    (3.04, 4.12, "clip", "02_repo1_browseruse"),
    (4.12, 6.50, "clip", "03_repo1_motion"),
    (6.50, 9.88, "speaker", "repo1_workflow"),
    (9.88, 12.72, "clip", "05_repo1_form"),
    (12.72, 13.92, "clip", "06_repo2_agentmemory"),
    (13.92, 17.00, "clip", "07_repo2_motion"),
    (17.00, 22.68, "speaker", "repo2_persistence"),
    (22.68, 24.44, "clip", "10_repo3_scientific"),
    (24.44, 27.00, "clip", "09_repo3_research"),
    (27.00, 28.64, "speaker", "repo3_skills"),
    (28.64, 29.96, "clip", "13_repo4_diagram_design"),
    (29.96, 32.00, "clip", "14_repo4_flowchart"),
    (32.00, 33.08, "speaker", "repo4_diagram"),
    (33.08, 35.32, "clip", "15_repo5_cybersecurity"),
    (35.32, 36.84, "speaker", "repo5_security"),
    (36.84, 38.60, "clip", "18_repo6_harness"),
    (38.60, 40.48, "clip", "17_repo6_orchestration"),
    (40.48, 42.52, "clip", "19_repo7_openviking"),
    (42.52, 45.70, "speaker", "cta")
]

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

# Preload clip files list
clip_files = {}
for entry in TIMELINE:
    if entry[2] == "clip":
        cname = entry[3]
        if cname not in clip_files:
            cdir = os.path.join(CLIPS_DIR, cname)
            files = sorted([os.path.join(cdir, f) for f in os.listdir(cdir) if f.endswith(".jpg")])
            clip_files[cname] = files

def get_base_frame(f_idx, t):
    match = None
    for s, e, stype, param in TIMELINE:
        if s <= t < e:
            match = (s, e, stype, param)
            break
    if not match:
        match = TIMELINE[-1]

    s, e, stype, param = match

    if stype == "clip":
        cname = param
        files = clip_files.get(cname, [])
        if files:
            local_frame = int((t - s) * FPS)
            c_idx = min(local_frame, len(files) - 1)
            im = Image.open(files[c_idx]).convert("RGBA")
            if im.size != (W, H):
                im = im.resize((W, H), Image.Resampling.LANCZOS)
            return im, False

    bf_name = f"{f_idx+1:05d}.jpg"
    bf_path = os.path.join(BASE_FRAMES_DIR, bf_name)
    if os.path.exists(bf_path):
        im = Image.open(bf_path).convert("RGBA")
    else:
        im = Image.new("RGBA", (W, H), (12, 14, 18, 255))
    return im, True

def render_frame(f_idx):
    t = f_idx / FPS
    base_im, is_speaker = get_base_frame(f_idx, t)
    d = ImageDraw.Draw(base_im)

    # If speaker, mask bottom CapCut watermark
    if is_speaker:
        for y in range(1680, 1920):
            alpha = int(255 * ((y - 1680) / 240.0)**1.1)
            d.line([(0, y), (W, y)], fill=(12, 14, 18, alpha))
        d.rounded_rectangle([0, 1740, 260, 1920], radius=16, fill=(12, 14, 18, 255))

    # Top Progress Header (100% Opaque, visible across both speaker & clips)
    d.rounded_rectangle([36, 26, W - 36, 105], radius=18, fill=(14, 18, 26, 255), outline=(48, 60, 84, 255), width=2)

    # Step label & segments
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

    # If speaker, render the top wall card above hair (y = 125 to 495)
    cx0, cy0, cx1, cy1 = 36, 125, W - 36, 495
    if is_speaker:
        if t < 1.20:
            # Hook Floating Pill
            d.rounded_rectangle([cx0 + 100, cy0 + 80, cx1 - 100, cy0 + 220], radius=45, fill=(244, 243, 237, 255), outline=GOLD2, width=3)
            d.text((cx0 + 210, cy0 + 105), "[AI] 7 AGENT REPOS", font=f_title, fill=INK)
            d.text((cx0 + 310, cy0 + 165), "SAVE THESE RIGHT NOW", font=f_sub, fill=(100, 100, 115, 255))

        elif 6.50 <= t < 9.88:
            # Repo 1 Workflow (Browser Use)
            d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 120))
            d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(244, 243, 237, 255), outline=GOLD, width=2)
            d.rounded_rectangle([cx0, cy0, cx1, cy0 + 52], radius=24, fill=(235, 233, 223, 255))
            d.rectangle([cx0, cy0 + 30, cx1, cy0 + 52], fill=(235, 233, 223, 255))
            d.ellipse([cx0 + 24, cy0 + 18, cx0 + 40, cy0 + 34], fill=(255, 95, 86, 255))
            d.ellipse([cx0 + 48, cy0 + 18, cx0 + 64, cy0 + 34], fill=(255, 189, 46, 255))
            d.ellipse([cx0 + 72, cy0 + 18, cx0 + 88, cy0 + 34], fill=(39, 201, 63, 255))
            d.text((cx1 - 280, cy0 + 14), "browser-use.py", font=f_crumb, fill=INK)

            d.rounded_rectangle([cx0 + 24, cy0 + 68, cx0 + 170, cy0 + 104], radius=6, fill=(242, 225, 202, 255), outline=GOLD, width=1)
            d.text((cx0 + 42, cy0 + 73), "REPO #01", font=f_badge, fill=GOLD)
            d.text((cx0 + 24, cy0 + 115), "Browser-Use Workflow", font=f_title, fill=INK)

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

        elif 17.00 <= t < 22.68:
            # Repo 2 Persistence (Agent Memory)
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
            d.text((cx0 + 24, cy0 + 115), "Agent Memory Persistence", font=f_title, fill=CREAM)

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

        elif 27.00 <= t < 28.64:
            # Repo 3 Skills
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

        elif 32.00 <= t < 33.08:
            # Repo 4 Diagram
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

        elif 35.32 <= t < 36.84:
            # Repo 5 Security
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

        elif t >= 42.52:
            # CTA: Instagram Comment Box
            d.rounded_rectangle([cx0, cy0 + 8, cx1, cy1 + 8], radius=24, fill=(0, 0, 0, 140))
            d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=24, fill=(244, 243, 237, 255), outline=GOLD2, width=3)
            d.text((cx0 + 45, cy0 + 35), "ADD A COMMENT", font=f_crumb, fill=(120, 120, 130, 255))
            d.text((cx0 + 45, cy0 + 85), 'Comment "REPOS"', font=f_title, fill=INK)
            d.ellipse([cx1 - 95, cy0 + 65, cx1 - 35, cy0 + 125], fill=GOLD2)
            d.text((cx1 - 75, cy0 + 72), "↑", font=f_title, fill=(255, 255, 255, 255))
            d.text((cx0 + 45, cy0 + 175), "I will DM you the links to all 7 repositories instantly.", font=f_crumb, fill=(90, 95, 105, 255))

    # Spoken Kinetic Caption
    cap = get_caption(t)
    if cap:
        cap_w = d.textlength(cap, font=f_cap)
        cap_x = (W - cap_w) // 2
        if is_speaker:
            # Speaker frames: caption floats over the collar zone with drop shadow
            cap_y = 1585
            d.text((cap_x + 3, cap_y + 4), cap, font=f_cap, fill=(0, 0, 0, 255))
            d.text((cap_x + 1, cap_y + 2), cap, font=f_cap, fill=(0, 0, 0, 240))
            d.text((cap_x, cap_y), cap, font=f_cap, fill=CREAM)
        else:
            # Clip frames: branded dark glass pill fully masks the old
            # burned-in red/white subtitles from the reference footage
            # (which sit at y=1340..1520 in excat-reference.mp4)
            d.rounded_rectangle(
                [70, 1320, 1010, 1540],
                radius=24,
                fill=(13, 17, 23, 255),
                outline=GOLD,
                width=2,
            )
            cap_y = 1400
            d.text((cap_x + 3, cap_y + 4), cap, font=f_cap, fill=(0, 0, 0, 255))
            d.text((cap_x, cap_y), cap, font=f_cap, fill=CREAM)

    return base_im.tobytes()

def main():
    print(f"Starting ultimate dynamic render: {TOTAL_FRAMES} frames ({TOTAL_FRAMES/FPS:.1f}s) at 1080x1920...")

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", AUDIO_FILE,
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
            raw_bytes = render_frame(f)
            proc.stdin.write(raw_bytes)
            if f % 150 == 0:
                print(f"Rendered {f}/{TOTAL_FRAMES} frames ({f/FPS:.1f}s)...")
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
