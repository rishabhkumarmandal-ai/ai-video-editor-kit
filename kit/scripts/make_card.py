#!/usr/bin/env python3
"""Reusable card / caption / pill generator for the reference-1 system.

Writes transparent overlay PNGs (default 720x1280, use --W/--H for 1080x1920)
plus a manifest.json of [file, start, end] layers you feed straight into the
ffmpeg overlay chain. No numpy - PIL only.

Examples
  python3 make_card.py --kind card --surface cream --crumb "Documents > AI" \
      --title "raw_footage" --subtitle "3 clips" --step "STEP 01 / 06" \
      --pill "g 6 STEPS" --name c00 --start 0 --end 4.24
  python3 make_card.py --kind caption --text "proof." --name cap0 --start 1 --end 2.4

Output lands in ./out/ as <name>.png + manifest.json (append-safe).
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

# ---- brand palette (references/BRAND_SHEET.md) ----
SURFACES = {
    "cream":  {"bg": (244,243,237,255), "ink": (26,26,46,255)},
    "forest": {"bg": (42,56,46,255),    "ink": (244,243,237,255)},
}
GOLD=(232,154,60,255); GOLD2=(244,180,12,255); BLUE=(74,144,226,255)
EMERALD=(47,174,91,255); CORAL=(231,111,81,255); NAVY=(17,20,26,235)
PILLC = {"g": GOLD2, "b": BLUE, "e": EMERALD, "c": CORAL}

FONTDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")

def F(*names_and_size):
    """last arg = size; earlier args are candidate font filenames."""
    size = names_and_size[-1]
    for n in names_and_size[:-1]:
        p = os.path.join(FONTDIR, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, int(size))
    return ImageFont.load_default()

def rrect(d, x,y,w,h,r,fill,outline=None,ow=0,shadow=True):
    if shadow:
        d.rounded_rectangle([x,y+8,x+w,y+h+8],radius=r,fill=(0,0,0,80))
    if outline is None:
        d.rounded_rectangle([x,y,x+w,y+h],radius=r,fill=fill)
    else:
        d.rounded_rectangle([x,y,x+w,y+h],radius=r,fill=fill,outline=outline,width=ow)

def ctext(d,cx,y,t,fnt,color):
    bb=d.textbbox((0,0),t,font=fnt)
    d.text((cx-(bb[2]-bb[0])//2,y),t,font=fnt,fill=color)

def parse_pill(spec):
    parts = spec.split(maxsplit=1)
    tag = parts[0].strip().lower()
    label = parts[1] if len(parts)>1 else ""
    return label, PILLC.get(tag, GOLD2)

def make_card(a):
    img=Image.new("RGBA",(a.W,a.H),(0,0,0,0)); d=ImageDraw.Draw(img)
    s=SURFACES[a.surface]; ink=s["ink"]; border = GOLD if a.surface=="cream" else GOLD2
    x,y = int(a.W*0.06), int(a.H*0.06)
    w,h = int(a.W*0.88), int(a.H*0.30)
    rrect(d,x,y,w,h,20,s["bg"],outline=border,ow=3)
    # header: traffic lights + crumb
    hy=y+14
    for i,c in enumerate([(255,95,86,255),(255,189,46,255),(39,201,63,255)]):
        d.ellipse([x+14+i*20,hy, x+14+i*20+12,hy+12],fill=c)
    cf=F("JetBrainsMono.ttf",15)
    d.text((x+w-14-d.textbbox((0,0),a.crumb,font=cf)[2], hy+1), a.crumb, font=cf,
           fill=(ink[0],ink[1],ink[2],160))
    # title + subtitle
    ctext(d, x+w//2, y+h//2-30, a.title, F("PlayfairDisplay.ttf","dm-serif-display-400-italic.woff2", int(a.W*0.062)), ink)
    if a.subtitle:
        ctext(d, x+w//2, y+h//2+26, a.subtitle, F("JetBrainsMono.ttf", int(a.W*0.026)), (ink[0],ink[1],ink[2],170))
    # step pill (top-left, above card)
    if a.step:
        sf=F("JetBrainsMono.ttf", int(a.W*0.024))
        bw=d.textbbox((0,0),a.step,font=sf)[2]+36
        rrect(d,x+14,y-52,bw,38,19,NAVY,outline=GOLD,ow=2,shadow=False)
        d.text((x+14+18, y-44), a.step, font=sf, fill=GOLD2)
    # status pill (top-right, above card)
    if a.pill:
        label,clr = parse_pill(a.pill)
        sf=F("JetBrainsMono.ttf", int(a.W*0.024))
        lw=d.textbbox((0,0),label,font=sf)[2]
        pw=lw+36
        rrect(d, x+w-pw-14, y-52, pw, 38, 19, NAVY, outline=clr, ow=2, shadow=False)
        d.text((x+w-pw-14+18, y-44), label, font=sf, fill=clr)
    return img

def make_caption(a):
    img=Image.new("RGBA",(a.W,a.H),(0,0,0,0)); d=ImageDraw.Draw(img)
    fnt=F("PlayfairDisplay.ttf","InstrumentSerif-400-italic.woff2", int(a.W*0.065))
    bb=d.textbbox((0,0),a.text,font=fnt); tw=bb[2]-bb[0]
    y=int(a.H*0.86); x=(a.W-tw)//2
    rrect(d, x-26, y-18, tw+52, 58, 14, (14,14,30,180), outline=BLUE, ow=2, shadow=False)
    d.text((x,y), a.text, font=fnt, fill=(244,243,237,255))
    return img

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--kind",choices=["card","caption"],default="card")
    ap.add_argument("--surface",default="cream")
    ap.add_argument("--crumb",default="Documents")
    ap.add_argument("--title",default="")
    ap.add_argument("--subtitle",default="")
    ap.add_argument("--step",default="")
    ap.add_argument("--pill",default="")
    ap.add_argument("--text",default="")
    ap.add_argument("--name",default="c")
    ap.add_argument("--start",type=float,default=0.0)
    ap.add_argument("--end",type=float,default=4.0)
    ap.add_argument("--W",type=int,default=720)
    ap.add_argument("--H",type=int,default=1280)
    ap.add_argument("--out",default="out")
    a=ap.parse_args()
    os.makedirs(a.out,exist_ok=True)
    img = make_card(a) if a.kind=="card" else make_caption(a)
    p=os.path.join(a.out,a.name+".png"); img.save(p)
    m=os.path.join(a.out,"manifest.json")
    layers=json.load(open(m)) if os.path.exists(m) else []
    layers.append([os.path.basename(p),a.start,a.end])
    json.dump(layers,open(m,"w"),indent=1)
    print("wrote",p,"("+str(a.start)+"-"+str(a.end)+"s)")

if __name__=="__main__":
    main()
