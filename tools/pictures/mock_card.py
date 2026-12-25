#!/usr/bin/env python3
"""Static PNG mock of the word card back with a 画面记忆 picture (no Swift change).

usage: python3 tools/pictures/mock_card.py PICTURE.png OUT.png --fonts DIR
Mimics WordCardView (Theme colours, 390 pt wide at 3x): word, IPA, morpheme blocks,
picture, one-line text chain, meaning, derivation, mnemonic card.
"""
import argparse
import pathlib

from PIL import Image, ImageDraw, ImageFont

S = 3
W = 390 * S
BG = (0xF6, 0xF3, 0xEE)
INK = (0x1D, 0x2A, 0x44)
SUB = (0x7A, 0x81, 0x95)
CHIP = (0xEE, 0xF2, 0xF9)
PREFIX = (0x4A, 0x7C, 0xF0)
ROOT = (0xFF, 0x8A, 0x3D)
VERM = (232, 90, 60)
LINE = (0xE3, 0xE6, 0xEE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("picture")
    ap.add_argument("out")
    ap.add_argument("--fonts", default="/workspace/work/toefl-app/fonts")
    a = ap.parse_args()
    fd = pathlib.Path(a.fonts)
    reg = lambda pt: ImageFont.truetype(str(fd / "NotoSansSC.otf"), int(pt * S))
    bold = lambda pt: ImageFont.truetype(str(fd / "NotoSansSC-Bold.otf"), int(pt * S))

    H = 770 * S
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    def center(y, text, font, fill):
        w = d.textlength(text, font=font)
        d.text(((W - w) / 2, y), text, font=font, fill=fill)

    # status / nav hint
    d.text((20 * S, 18 * S), "‹  学习 · 12 / 30", font=reg(14), fill=SUB)
    # card
    card = (14 * S, 52 * S, W - 14 * S, H - 16 * S)
    d.rounded_rectangle(card, radius=24 * S, fill=(255, 255, 255), outline=LINE, width=S)
    y = 70 * S
    center(y, "aspect", bold(38), INK)
    y += 54 * S
    center(y, "US /ˈæˌspɛkt/   ·   UK /ˈæˌspekt/", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13 * S), SUB)
    y += 32 * S
    # morpheme blocks
    blocks = [("a", "朝向", PREFIX), ("spect", "看", ROOT)]
    bw = [max(d.textlength(t, font=bold(20)), d.textlength(m, font=reg(12))) + 28 * S for t, m, _ in blocks]
    total = sum(bw) + 26 * S
    x = (W - total) / 2
    for i, ((t, m, col), w) in enumerate(zip(blocks, bw)):
        d.rounded_rectangle((x, y, x + w, y + 58 * S), radius=12 * S, fill=tuple(int(c * 0.14 + 255 * 0.86) for c in col), outline=col, width=2 * S)
        tw = d.textlength(t, font=bold(20)); mw = d.textlength(m, font=reg(12))
        d.text((x + (w - tw) / 2, y + 6 * S), t, font=bold(20), fill=col)
        d.text((x + (w - mw) / 2, y + 34 * S), m, font=reg(12), fill=INK)
        x += w
        if i == 0:
            d.text((x + 8 * S, y + 14 * S), "+", font=bold(20), fill=SUB)
            x += 26 * S
    y += 76 * S
    # picture
    side = 250 * S
    pic = Image.open(a.picture).convert("RGB").resize((side, side), Image.LANCZOS)
    mask = Image.new("L", (side, side), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, side, side), radius=18 * S, fill=255)
    px = (W - side) // 2
    im.paste(pic, (px, y), mask)
    d.rounded_rectangle((px, y, px + side, y + side), radius=18 * S, outline=LINE, width=S)
    d.text((px + side - 66 * S, y + side - 22 * S), "画面记忆", font=reg(10), fill=SUB)
    y += side + 14 * S
    # one-line chain
    center(y, "朝一个方向看 → 只看到一面 → 方面", bold(15), VERM)
    y += 34 * S
    center(y, "n. 方面；外观", bold(18), INK)
    y += 34 * S
    t1, t2 = "朝某处看到的一面 → 方面", "   同根 51 词 ›"
    w1, w2 = d.textlength(t1, font=reg(15)), d.textlength(t2, font=reg(13))
    x0 = (W - w1 - w2) / 2
    d.text((x0, y), t1, font=reg(15), fill=INK)
    d.text((x0 + w1, y + 2 * S), t2, font=reg(13), fill=SUB)
    y += 36 * S
    # mnemonic card (partially visible)
    box = (34 * S, y, W - 34 * S, y + 86 * S)
    d.rounded_rectangle(box, radius=16 * S, fill=CHIP)
    d.text((box[0] + 14 * S, y + 12 * S), "助记", font=bold(12), fill=VERM)
    d.text((box[0] + 14 * S, y + 36 * S), "朝着（a）一个方向看（spect），", font=reg(14), fill=INK)
    d.text((box[0] + 14 * S, y + 58 * S), "只看到一个“面”。", font=reg(14), fill=INK)
    im.save(a.out, optimize=True)
    print("->", a.out, im.size)


if __name__ == "__main__":
    main()
