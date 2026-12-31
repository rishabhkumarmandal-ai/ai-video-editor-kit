#!/usr/bin/env python3
"""Build self-contained motion-broll HTML clips with ai-video-editor-kit branding.

Wraps .agents/skills/motion-broll/engine/ and injects kit/motion-broll/brand-theme.css
plus embedded Inter, Instrument Serif, and JetBrains Mono fonts from kit/fonts/.

Usage:
  python3 kit/motion-broll/build_branded.py <out_dir> <clip1.html> [clip2.html ...]
"""
import base64
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent
ENGINE = REPO / ".agents" / "skills" / "motion-broll" / "engine"
FONTS = REPO / "kit" / "fonts"

CURSOR = (
    '<svg id="cursor" viewBox="0 0 40 56">'
    '<path d="M3 3 L3 41 L12.5 32 L19 47 L25.5 44.2 L19.2 29.8 L32 29.8 Z" '
    'fill="#1A1A24" stroke="#FBF8EE" stroke-width="2.6" stroke-linejoin="round"/>'
    "</svg>"
)


def b64(path: pathlib.Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("ascii")


def load_brand_css() -> str:
    css = (HERE / "brand-theme.css").read_text(encoding="utf-8")
    replacements = {
        "__INTER_400__": FONTS / "inter-400-normal.woff2",
        "__INTER_500__": FONTS / "inter-500-normal.woff2",
        "__INTER_600__": FONTS / "inter-600-normal.woff2",
        "__INTER_700__": FONTS / "inter-700-normal.woff2",
        "__INTER_800__": FONTS / "inter-800-normal.woff2",
        "__ISERIF_REG__": FONTS / "InstrumentSerif-400-normal.woff2",
        "__ISERIF_ITAL__": FONTS / "InstrumentSerif-400-italic.woff2",
        "__JBMONO__": FONTS / "JetBrainsMono.ttf",
    }
    for token, font_path in replacements.items():
        if font_path.exists():
            css = css.replace(token, b64(font_path))
    return css


def build(src: pathlib.Path, dst: pathlib.Path, base_css: str, brand_css: str, motion_js: str) -> None:
    frag = src.read_text(encoding="utf-8")
    m = re.search(r"<title>(.*?)</title>", frag)
    title = m.group(1) if m else src.stem
    css = "".join(re.findall(r"<style>(.*?)</style>", frag, re.S))

    def slot(name: str) -> str:
        sm = re.search(rf'<div data-slot="{name}">(.*?)</div><!--/{name}-->', frag, re.S)
        return sm.group(1) if sm else ""

    js = "".join(re.findall(r"<script>(.*?)</script>", frag, re.S))
    html = (
        f'<!doctype html><html><head><meta charset="utf-8"><title>{title}</title>'
        f"<style>{base_css}\n{brand_css}\n{css}</style></head><body>\n"
        f'<div id="wrap"><div id="stage"><div id="world">{slot("world")}'
        f'<div id="shape">{slot("shape")}</div>{slot("over")}</div>{CURSOR}</div></div>\n'
        f"<script>{motion_js}</script><script>{js}</script></body></html>"
    )
    dst.write_text(html, encoding="utf-8")


def main() -> None:
    if len(sys.argv) < 3:
        print("Usage: python3 kit/motion-broll/build_branded.py <out_dir> <clip1.html> [...]", file=sys.stderr)
        sys.exit(2)
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    base_css = (
        (ENGINE / "base.css")
        .read_text(encoding="utf-8")
        .replace("__GEIST__", b64(ENGINE / "fonts" / "Geist-Variable.woff2"))
        .replace("__GEISTMONO__", b64(ENGINE / "fonts" / "GeistMono-Medium.woff2"))
    )
    brand_css = load_brand_css()
    motion_js = (ENGINE / "motion.js").read_text(encoding="utf-8")
    for src_arg in sys.argv[2:]:
        src = pathlib.Path(src_arg)
        dst = out / f"{src.stem}.html"
        build(src, dst, base_css, brand_css, motion_js)
        print("built", dst)


if __name__ == "__main__":
    main()
