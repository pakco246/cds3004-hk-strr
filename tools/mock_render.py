"""Approximate renderer for the generated PPTX, used to eyeball layout.

PowerPoint scripting is unavailable in this environment, so this script reads
the *actual* slide geometry from the .pptx and repaints it with Pillow. It is
not pixel-perfect, but it reveals overflow, collisions and off-slide content.

    python tools/mock_render.py
"""
from __future__ import annotations

import io
import pathlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parents[1]
import sys
DECK = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "slides" / "CDS3004_GroupProject_Presentation.pptx"
PREVIEW = pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else ROOT / "slides" / "preview"
OUTDIR = PREVIEW
DPI = 110
FONT_PATHS = {
    False: "/System/Library/Fonts/Supplemental/Arial.ttf",
    True: "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
}


def px(emu) -> int:
    return int(emu / 914400 * DPI)


def get_font(size_pt: float, bold: bool) -> ImageFont.FreeTypeFont:
    # 1 pt at DPI d => d/72 px
    return ImageFont.truetype(FONT_PATHS[bold], max(int(size_pt * DPI / 72), 6))


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def render_slide(slide, idx: int) -> Path:
    prs = slide.part.package.presentation_part.presentation
    W, H = px(prs.slide_width), px(prs.slide_height)
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)

    for shape in slide.shapes:
        x, y, w, h = px(shape.left), px(shape.top), px(shape.width), px(shape.height)
        if shape.shape_type == 13 or shape.__class__.__name__ == "Picture":  # picture
            try:
                pic = Image.open(io.BytesIO(shape.image.blob))
                img.paste(pic.resize((max(w, 1), max(h, 1))), (x, y))
            except Exception:
                draw.rectangle([x, y, x + w, y + h], outline="#cccccc")
            continue

        fill = None
        try:
            if shape.fill.type is not None and shape.fill.type == 1:
                rgb = shape.fill.fore_color.rgb
                fill = f"#{rgb}"
        except Exception:
            fill = None
        if fill:
            draw.rectangle([x, y, x + w, y + h], fill=fill)

        if not shape.has_text_frame or not shape.text_frame.text.strip():
            continue

        tf = shape.text_frame
        anchor = tf.vertical_anchor
        total_lines = []
        for para in tf.paragraphs:
            if not para.runs:
                continue
            run = para.runs[0]
            size = run.font.size.pt if run.font.size else 18
            bold = bool(run.font.bold)
            color = "#000000"
            try:
                color = f"#{run.font.color.rgb}"
            except Exception:
                pass
            font = get_font(size, bold)
            prefix = run.text
            # include remaining runs' text (rare in our deck)
            for r2 in para.runs[1:]:
                prefix += r2.text
            lines = wrap(draw, prefix, font, w - 4)
            total_lines.append((lines, font, color, para.alignment, size))

        rendered_h = sum(len(l) * f.size * 1.25 for l, f, _, _, _ in total_lines)
        ty = y + 2
        if anchor is not None and str(anchor).startswith("MIDDLE"):
            ty = y + (h - rendered_h) / 2
        for lines, font, color, align, size in total_lines:
            for line in lines:
                tw = draw.textlength(line, font=font)
                tx = x + 2
                if align == PP_ALIGN.CENTER:
                    tx = x + (w - tw) / 2
                elif align == PP_ALIGN.RIGHT:
                    tx = x + w - tw - 2
                draw.text((tx, ty), line, font=font, fill=color)
                ty += size * DPI / 72 * 1.22

        # flag vertical overflow
        if ty > y + h + 6:
            draw.line([x, y + h, x + w, y + h], fill="#ff00ff", width=2)

    OUTDIR.mkdir(parents=True, exist_ok=True)
    path = OUTDIR / f"slide_{idx:02d}.png"
    img.save(path)
    return path


def main() -> None:
    prs = Presentation(DECK)
    for i, slide in enumerate(prs.slides, start=1):
        render_slide(slide, i)
    print(f"rendered {len(prs.slides.__iter__.__self__._sldIdLst)} slides -> {OUTDIR}")


if __name__ == "__main__":
    main()
