#!/usr/bin/env python3
"""Annotate, combine and verify evidence screenshots without losing any original information.

Policy: sqa-evidence-integrity §5. The annotated copy is built from the saved original, never from a second capture:
- the original is pasted at 1:1 on a larger canvas; the label sits in blank space beside it;
- outlines, arrows and number markers are painted only on empty pixels of the screenshot, so they pass
  behind text, icons and lines instead of covering them (on a photo or map, bars in the blank edges show the place);
- `verify` compares both files pixel by pixel and rejects a copy that is blurred, masked, covered, cropped or resized.

Usage (Python 3.9+, Pillow 10.1+):
  evidence_image.py annotate ORIGINAL --mark X,Y,W,H[,rect|circle|highlight] [--mark ...] --label TEXT [--scale DPR] [--out FILE]
  evidence_image.py verify ORIGINAL ANNOTATED [--origin X,Y]
  evidence_image.py combine OUT PANEL PANEL... --caption TEXT (one per panel) --title TEXT [--layout row|column]
  evidence_image.py verify-combined COMBINED PANEL PANEL...

Exit code 0 = accepted, 1 = REJECTED (the reasons are printed), 2 = wrong input.
"""
import argparse
import hashlib
import json
import os
import re
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, PngImagePlugin

RED, AMBER, INK, PAPER = (225, 29, 72), (250, 204, 21), (17, 24, 39), (243, 244, 246)
SHAPES = ("rect", "circle", "highlight")
DETAIL = 2          # a pixel is content when its 3x3 neighbourhood varies by more than this (almost invisible text counts too)
META = "qa-evidence"
FONTS = ("Arial Unicode.ttf", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "Arial.ttf", "arial.ttf",
         "DejaVuSans.ttf", "NotoSans-Regular.ttf", "LiberationSans-Regular.ttf", "segoeui.ttf")


# ------------------------------------------------------------------ shared helpers
def load(path):
    with Image.open(path) as im:
        if im.format != "PNG":
            raise ValueError(f"{path}: not a PNG file")
        im.load()
        return im.convert("RGB"), dict(im.info)


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def save_new(img, path, info, meta):
    """Lossless PNG with the original's colour profile. Never overwrites."""
    if os.path.exists(path):
        raise ValueError(f"{path} exists: take the next Sequence (sqa-evidence-naming)")
    png = PngImagePlugin.PngInfo()
    png.add_text(META, json.dumps(meta))
    keep = {k: info[k] for k in ("icc_profile", "dpi") if info.get(k)}
    img.save(path, "PNG", pnginfo=png, **keep)


def content_mask(img):
    """255 where the screenshot holds information (text, icons, lines, images), 0 where it is empty."""
    spread = ImageChops.difference(img.filter(ImageFilter.MaxFilter(3)), img.filter(ImageFilter.MinFilter(3)))
    r, g, b = spread.split()
    return ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v > DETAIL else 0)


def count(mask, box):
    """Number of set pixels of a 0/255 mask inside a box."""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    return mask.crop((x0, y0, x1, y1)).histogram()[255] if x1 > x0 and y1 > y0 else 0


def pick_font(size, text):
    """The first font that has every character of the text."""
    def complete(font):
        blank = bytes(font.getmask("\U0010ffff"))
        return all(ch.isspace() or bytes(font.getmask(ch)) != blank for ch in set(text))
    fonts = []
    for name in FONTS:
        try:
            fonts.append(ImageFont.truetype(name, size))
        except OSError:
            continue
        if complete(fonts[-1]):
            return fonts[-1]
    return fonts[0] if fonts else ImageFont.load_default(size)


def wrap(text, font, width):
    lines = []
    for part in text.split("\n"):
        line = ""
        for word in part.split(" "):
            trial = f"{line} {word}" if line else word
            if font.getlength(trial) <= width:
                line = trial
                continue
            if line:
                lines.append(line)
            while font.getlength(word) > width:                       # a single long token, e.g. a URL
                cut = next(n for n in range(len(word) - 1, 0, -1) if n == 1 or font.getlength(word[:n]) <= width)
                lines.append(word[:cut])
                word = word[cut:]
            line = word
        lines.append(line)
    return lines


# ------------------------------------------------------------------ annotate
def pair_name(original):
    folder, name = os.path.split(original)
    new = re.sub(r"_(Actual|Retest)_(\d{2,}\.png)$",
                 lambda m: ("_Annotated_" if m.group(1) == "Actual" else "_RetestAnnotated_") + m.group(2), name)
    if new == name:
        raise ValueError(f"{name}: not an Actual or Retest file, so give the output name with --out")
    return os.path.join(folder, new)


def annotate(original, marks, label, out=None, scale=1.0):
    """marks: [(x, y, w, h, shape)] in CSS pixels of the screenshot (multiplied by scale = device pixel ratio).
    All marks belong to ONE defect. Returns (output path, numbers of the marks shown by edge bars because a photo or
    map left no empty space for their outline)."""
    if not marks:
        raise ValueError("at least one mark is needed")
    if not (label or "").strip():
        raise ValueError("a label is needed: actual vs expected, page and component")
    out = out or pair_name(original)
    if os.path.abspath(out) == os.path.abspath(original):
        raise ValueError("the original is never edited: write to a separate file")
    img, info = load(original)
    W, H = img.size
    s = max(1.0, scale, min(W, H) / 900)                               # stroke and font scale
    px = lambda v: int(round(v * s))
    stroke, edge, gutter, pad = px(3), px(28), px(56), px(12)

    boxes = []
    for x, y, w, h, shape in marks:
        if shape not in SHAPES:
            raise ValueError(f"unknown shape {shape!r}")
        x, y, w, h = x * scale, y * scale, w * scale, h * scale
        if w <= 0 or h <= 0 or x + w <= 0 or y + h <= 0 or x >= W or y >= H:
            raise ValueError(f"mark {x:.0f},{y:.0f},{w:.0f},{h:.0f} is outside the {W}x{H} screenshot (check scroll offset and --scale)")
        boxes.append((max(0, x), max(0, y), min(W, x + w), min(H, y + h), shape))

    # canvas: the original at 1:1, blank edges all round, and a label panel on the side nearer to the marks
    font = pick_font(px(16), label)
    panel = px(340)
    lines = wrap(label.strip(), font, panel - 2 * pad)
    line_h = px(22)
    lab_w = int(max(font.getlength(t) for t in lines)) + 2 * pad
    lab_h = line_h * len(lines) + 2 * pad
    right = sum((b[0] + b[2]) / 2 for b in boxes) / len(boxes) >= W / 2
    ox, oy = (edge if right else pad + panel + gutter), edge
    canvas = Image.new("RGB", (W + edge + gutter + panel + pad, max(H, lab_h) + 2 * edge), PAPER)
    canvas.paste(img, (ox, oy))
    content = Image.new("L", canvas.size, 0)
    content.paste(content_mask(img), (ox, oy))
    free = ImageChops.invert(content)

    def paint(colour, draw_fn, area):
        """Paint only on empty pixels, or not at all when less than half of the drawing would be visible. Returns whether it painted."""
        x0, y0, x1, y1 = (int(v) for v in area)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(canvas.width, x1), min(canvas.height, y1)
        ink = Image.new("L", (x1 - x0, y1 - y0), 0)
        draw_fn(ImageDraw.Draw(ink), x0, y0)
        allowed = ImageChops.multiply(ink, free.crop((x0, y0, x1, y1)))
        visible = allowed.histogram()[255] >= 0.5 * ink.histogram()[255]
        if visible:
            canvas.paste(colour, (x0, y0), allowed)
        return visible

    # 1. outlines: around the element, each side moved to the emptiest position nearby (inside its padding when that is emptier)
    rects, edge_marks = [], []
    lo, hi = px(4), px(16)
    for x0, y0, x1, y1, shape in boxes:
        x0, y0, x1, y1 = x0 + ox, y0 + oy, x1 + ox, y1 + oy
        halo = px(4) if shape == "highlight" else 0
        thick = stroke + halo
        if shape == "circle":
            def ring(o):
                a, b = (x1 - x0) / 2 * 1.3 + o, (y1 - y0) / 2 * 1.3 + o
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                return cx - a, cy - b, cx + a, cy + b

            def hits(o):
                r = ring(o)
                m = Image.new("L", (int(r[2] - r[0]) + 1, int(r[3] - r[1]) + 1), 0)
                ImageDraw.Draw(m).ellipse((0, 0, m.width - 1, m.height - 1), outline=255, width=stroke)
                at = (int(r[0]), int(r[1]))
                return ImageChops.multiply(m, content.crop((*at, at[0] + m.width, at[1] + m.height))).histogram()[255]
            r = ring(min(range(lo, hi + 1), key=lambda o: (hits(o), o)))
        else:
            tight = -min(px(9), int(min(x1 - x0, y1 - y0) / 3))
            side = lambda strip: min(range(tight, hi + 1), key=lambda o: (count(content, strip(o)), o < lo, abs(o - lo)))
            r = (x0 - side(lambda o: (x0 - o - thick, y0, x0 - o, y1)), y0 - side(lambda o: (x0, y0 - o - thick, x1, y0 - o)),
                 x1 + side(lambda o: (x1 + o, y0, x1 + o + thick, y1)), y1 + side(lambda o: (x0, y1 + o, x1, y1 + o + thick)))
        r = (r[0] - stroke, r[1] - stroke, r[2] + stroke, r[3] + stroke)     # outer edge of the outline
        rects.append((r[0] - halo, r[1] - halo, r[2] + halo, r[3] + halo))

        def outline(d, dx, dy, grow=0, width=stroke, kind=shape):
            box = (r[0] - grow - dx, r[1] - grow - dy, r[2] + grow - dx - 1, r[3] + grow - dy - 1)
            d.ellipse(box, outline=255, width=width) if kind == "circle" else d.rectangle(box, outline=255, width=width)
        area = tuple(v + e for v, e in zip(rects[-1], (-2, -2, 2, 2)))
        shown = paint(RED, outline, area)
        if shown and halo:                                             # highlight = a second, amber outline; never a fill
            paint(AMBER, lambda d, dx, dy: outline(d, dx, dy, halo, halo), area)
        if not shown:                                                  # photo, map, busy chart: show its columns and rows in the blank edges
            edge_marks.append(len(rects))
            bars, t = ImageDraw.Draw(canvas), px(6)
            for y in (oy - px(8) - t, oy + H + px(8)):
                bars.rectangle((x0, y, x1, y + t), fill=RED)
            for x in (ox - px(8) - t, ox + W + px(8)):
                bars.rectangle((x, y0, x + t, y1), fill=RED)

    # 2. arrows: from the panel side to each mark, on the emptiest route, never through a mark
    marked = Image.new("L", canvas.size, 0)
    for r in rects:
        ImageDraw.Draw(marked).rectangle(tuple(int(v) for v in r), fill=255)
    free = ImageChops.multiply(free, ImageChops.invert(marked))
    blocked = ImageChops.lighter(content, marked)
    x_in = ox + W + edge if right else ox - edge                       # where arrows enter, in blank space
    head, half, starts = px(13), px(6), []
    for n, r in enumerate(rects, 1):
        if n in edge_marks:                                            # its arrow stops at the bar beside the screenshot
            y = int((r[1] + r[3]) / 2)
            starts.append(y)
            ImageDraw.Draw(canvas).line([(x_in, y), (ox + W + px(8) if right else ox - px(8), y)], fill=RED, width=stroke)
            continue
        near = r[2] if right else r[0]
        best = None
        top, bottom = int(r[1]) + half, int(r[3]) - half
        rows = [(y, None) for y in range(top, max(top + 1, bottom), max(1, (bottom - top) // 60))]
        for y in [*range(int(r[1]) - px(90), int(r[1]) - 2 * head, 2), *range(int(r[3]) + 2 * head, int(r[3]) + px(90), 2)]:
            if stroke < y < canvas.height - stroke:
                rows += [(y, c) for c in ((r[0] + r[2]) / 2, r[0] + half + 2, r[2] - half - 2)]
        for y, c in rows:
            stop = near if c is None else c
            strip = (min(stop, x_in), y - stroke, max(stop, x_in), y + stroke)
            cost = count(blocked, strip) + abs(x_in - stop) * 0.02
            if c is None:
                tip = (near, y - half, near + head, y + half) if right else (near - head, y - half, near, y + half)
                cost += 2 * count(blocked, tip) + 0.05 * abs(y - (top + bottom) / 2)
            else:
                v = (c - half, y, c + half, r[1] - 1) if y < r[1] else (c - half, r[3] + 1, c + half, y)
                cost += count(blocked, v) + 25
            if any(abs(y - other) < px(26) for other in starts):       # keep the entry points apart
                cost += 400
            if best is None or cost < best[0]:
                best = (cost, y, c)
        _, y, c = best
        starts.append(y)
        d = 1 if right else -1
        if c is None:
            path = [(x_in, y), (near + d * head, y)]
            tri = [(near + d, y), (near + d * head, y - half), (near + d * head, y + half)]
        else:
            t, u = (r[1] - 1, -1) if y < r[1] else (r[3] + 1, 1)
            path = [(x_in, y), (c, y), (c, t + u * head)]
            tri = [(c, t), (c - half, t + u * head), (c + half, t + u * head)]

        def arrow(dr, dx, dy):
            dr.line([(a - dx, b - dy) for a, b in path], fill=255, width=stroke, joint="curve")
            dr.polygon([(a - dx, b - dy) for a, b in tri], fill=255)
        xs, ys = zip(*(path + tri))
        paint(RED, arrow, (min(xs) - stroke, min(ys) - stroke, max(xs) + stroke + 1, max(ys) + stroke + 1))

    # 3. label in the blank panel, joined to the arrows by a line in the gutter
    draw = ImageDraw.Draw(canvas)
    ly = int(min(max(sum(starts) / len(starts) - lab_h / 2, edge), canvas.height - edge - lab_h))
    lx = ox + W + gutter if right else pad + panel - lab_w
    bus = x_in + (px(14) if right else -px(14))
    joint = min(max(sum(starts) / len(starts), ly + pad), ly + lab_h - pad)
    draw.line([(bus, min(starts + [joint])), (bus, max(starts + [joint]))], fill=RED, width=stroke)
    draw.line([(bus, joint), (lx if right else lx + lab_w, joint)], fill=RED, width=stroke)
    for y in starts:
        draw.line([(x_in, y), (bus, y)], fill=RED, width=stroke)
    draw.rounded_rectangle((lx, ly, lx + lab_w, ly + lab_h), radius=px(5), fill=RED)
    for i, text in enumerate(lines):
        draw.text((lx + pad, ly + pad + i * line_h), text, font=font, fill="white")

    # 4. numbers when there are several marks: always at the arrow's entry, and beside the mark where the screenshot is empty
    if len(rects) > 1:
        rad, small = px(11), pick_font(px(14), "0123456789")

        def badge(cx, cy, n):
            draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=RED, outline="white", width=max(1, px(1)))
            draw.text((cx, cy), str(n), font=small, fill="white", anchor="mm")
        taken = blocked.copy()
        ink = ImageChops.difference(canvas.crop((ox, oy, ox + W, oy + H)), img).convert("L").point(lambda v: 255 if v else 0)
        taken.paste(255, (ox, oy), ink)
        for n, (r, y) in enumerate(zip(rects, starts), 1):
            badge(bus, y, n)
            g = rad + px(3)
            spots = [(r[0] + rad, r[1] - g), (r[2] - rad, r[1] - g), (r[0] + rad, r[3] + g), (r[2] - rad, r[3] + g),
                     (r[0] - g, r[1] + rad), (r[2] + g, r[1] + rad), (r[0] - g, r[3] - rad), (r[2] + g, r[3] - rad)]
            for cx, cy in spots:
                box = (cx - rad - 2, cy - rad - 2, cx + rad + 3, cy + rad + 3)
                if box[0] >= 0 and box[1] >= 0 and box[2] <= canvas.width and box[3] <= canvas.height and not count(taken, box):
                    badge(cx, cy, n)
                    taken.paste(255, tuple(int(v) for v in box))
                    break

    save_new(canvas, out, info, {"origin": [ox, oy], "size": [W, H], "original_sha256": sha256(original)})
    return out, edge_marks


# ------------------------------------------------------------------ verify
def verify(original, annotated, origin=None):
    """Reasons to reject the annotated copy. An empty list = every piece of original information is preserved."""
    img, _ = load(original)
    ann, info = load(annotated)
    meta = json.loads(info.get(META, "{}"))
    if meta.get("original_sha256") and meta["original_sha256"] != sha256(original):
        return ["the original file was modified after it was annotated, or this is not its original"]
    ox, oy = origin or meta.get("origin") or (0, 0)
    W, H = img.size
    if ox < 0 or oy < 0 or ox + W > ann.width or oy + H > ann.height:
        return [f"cropped or resized: the {W}x{H} original does not fit in the {ann.width}x{ann.height} copy at {ox},{oy}"]
    r, g, b = ImageChops.difference(img, ann.crop((ox, oy, ox + W, oy + H))).split()
    changed = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v else 0)
    problems = []
    lost = ImageChops.multiply(changed, content_mask(img))
    if lost.getbbox():
        x0, y0, x1, y1 = lost.getbbox()
        problems.append(f"original content was covered, blurred, masked or altered: {lost.histogram()[255]} pixels, "
                        f"inside x {x0}-{x1}, y {y0}-{y1} of the original")
    if changed.histogram()[255] > 0.25 * W * H:
        problems.append("more than 25% of the screenshot was repainted: use outlines, not fills or overlays")
    if not changed.getbbox() and ann.size == img.size:
        problems.append("no annotation found: the copy is identical to the original")
    return problems


def verify_combined(combined, panels):
    """Reasons to reject the combined image: every panel must be inside it complete, at 1:1 and unaltered."""
    big, _ = load(combined)
    data, stride, problems = big.tobytes(), big.width * 3, []
    for path in panels:
        im, _ = load(path)
        rows = [im.crop((0, y, im.width, y + 1)).tobytes() for y in range(im.height)]
        key = max(range(im.height), key=lambda y: len(set(rows[y][i:i + 3] for i in range(0, len(rows[y]), 3))))   # most distinctive row

        def found():
            for y in range(big.height - im.height + 1):
                line, at = data[(y + key) * stride:(y + key + 1) * stride], -1
                while True:
                    at = line.find(rows[key], at + 1)
                    if at < 0:
                        break
                    if at % 3 == 0 and all(data[(y + i) * stride + at:(y + i) * stride + at + len(row)] == row for i, row in enumerate(rows)):
                        return True
            return False
        if not found():
            problems.append(f"{os.path.basename(path)}: not in the combined image complete, at 1:1 and unaltered")
    return problems


# ------------------------------------------------------------------ combine
def combine(panels, out, captions, title, layout="row"):
    """Several annotated panels of ONE issue in one image: a title line, one caption per panel, every panel at 1:1."""
    if len({os.path.basename(f).split("_")[0] for f in [*panels, out]}) != 1:
        raise ValueError("all panels and the output must belong to the same issue")
    if len(panels) < 2 or len(captions) != len(panels) or not all(c.strip() for c in captions) or not (title or "").strip():
        raise ValueError("at least two panels, one caption per panel and a title are needed")
    loaded = [load(p) for p in panels]
    imgs = [im for im, _ in loaded]
    s = max(1.0, max(min(im.size) for im in imgs) / 900)
    px = lambda v: int(round(v * s))
    pad, gap = px(16), px(24)
    font, big = pick_font(px(16), "".join(captions)), pick_font(px(18), title)
    caps = [wrap(c, font, im.width) for c, im in zip(captions, imgs)]
    row = layout == "row"
    cap_h = [px(22) * (max(map(len, caps)) if row else len(c)) + px(8) for c in caps]
    width = sum(im.width for im in imgs) + gap * (len(imgs) - 1) if row else max(im.width for im in imgs)
    head = wrap(title, big, width)
    y0 = pad + px(26) * len(head) + px(8)
    height = max(h + im.height for h, im in zip(cap_h, imgs)) if row else sum(h + im.height for h, im in zip(cap_h, imgs)) + gap * (len(imgs) - 1)
    canvas = Image.new("RGB", (width + 2 * pad, y0 + height + pad), "white")
    draw = ImageDraw.Draw(canvas)
    for i, text in enumerate(head):
        draw.text((pad, pad + i * px(26)), text, font=big, fill=INK)
    x, y = pad, y0
    for im, lines, h in zip(imgs, caps, cap_h):
        for i, text in enumerate(lines):
            draw.text((x, y + i * px(22)), text, font=font, fill=RED)
        draw.rectangle((x - 1, y + h - 1, x + im.width, y + h + im.height), outline=(153, 153, 153))
        canvas.paste(im, (x, y + h))
        x, y = (x + im.width + gap, y) if row else (x, y + h + im.height + gap)
    save_new(canvas, out, loaded[0][1], {"panels": [os.path.basename(p) for p in panels]})
    return out


# ------------------------------------------------------------------ command line
def parse_mark(text):
    parts = text.split(",")
    if len(parts) not in (4, 5):
        raise argparse.ArgumentTypeError("a mark is X,Y,W,H or X,Y,W,H,shape")
    return (*map(float, parts[:4]), parts[4].strip() if len(parts) == 5 else "rect")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Evidence screenshots: annotate, combine, verify (sqa-evidence-integrity §5)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("annotate")
    a.add_argument("original")
    a.add_argument("--mark", type=parse_mark, action="append", required=True)
    a.add_argument("--label", required=True)
    a.add_argument("--scale", type=float, default=1.0, help="device pixel ratio, when the marks are CSS pixels")
    a.add_argument("--out", help="default: the original's name with Annotated / RetestAnnotated")
    v = sub.add_parser("verify")
    v.add_argument("original")
    v.add_argument("annotated")
    v.add_argument("--origin", type=lambda t: tuple(map(int, t.split(","))), help="where the original sits in a copy made with another tool")
    c = sub.add_parser("combine")
    c.add_argument("out")
    c.add_argument("panels", nargs="+")
    c.add_argument("--caption", action="append", required=True)
    c.add_argument("--title", required=True)
    c.add_argument("--layout", choices=("row", "column"), default="row")
    w = sub.add_parser("verify-combined")
    w.add_argument("combined")
    w.add_argument("panels", nargs="+")
    o = ap.parse_args(argv)
    try:
        if o.cmd == "annotate":
            path, edge_marks = annotate(o.original, o.mark, o.label, o.out, o.scale)
            problems = verify(o.original, path)
            if edge_marks and not problems:
                print(f"NOTE: mark {', '.join(map(str, edge_marks))} lies on a photo, map or chart without empty space. Red bars in the blank "
                      "edges show its columns and rows; name the exact element in the label.")
        elif o.cmd == "combine":
            path = combine(o.panels, o.out, o.caption, o.title, o.layout)
            problems = verify_combined(path, o.panels)
        elif o.cmd == "verify":
            path, problems = o.annotated, verify(o.original, o.annotated, o.origin)
        else:
            path, problems = o.combined, verify_combined(o.combined, o.panels)
    except (ValueError, OSError) as e:
        print(f"ERROR: {e}")
        return 2
    if problems:
        if o.cmd in ("annotate", "combine"):
            os.remove(path)                                            # made by this call and defective: never left behind as evidence
        print(f"REJECTED {path}", *(f"- {p}" for p in problems), sep="\n")
        return 1
    print(f"ACCEPTED {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
