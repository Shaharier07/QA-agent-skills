#!/usr/bin/env python3
"""Tests of the evidence image tool (evidence-rules §5). Needs Pillow. Run from the repository root:
    python3 scripts/test_evidence_image.py
It draws its own sample screens in a temporary folder; it never touches an application or SQA-Evidence/.
"""
import importlib.util
import os
import pathlib
import random
import tempfile
import unittest

from PIL import Image, ImageChops, ImageDraw, ImageFilter

TOOL = pathlib.Path(__file__).resolve().parent.parent / ".claude/skills/qa-screenshot-annotation/scripts/evidence_image.py"
spec = importlib.util.spec_from_file_location("evidence_image", TOOL)
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)
LABEL = "Total 1,234.50 ≠ expected 1,243.50 | /orders/42 › Summary"


def screen(path, size=(900, 600), bg=(255, 255, 255), fg=(17, 24, 39), noise=False):
    """A dense sample screen: a table with names, emails, phones, amounts, plus almost invisible text."""
    im = Image.new("RGB", size, bg)
    if noise:
        rnd = random.Random(1)
        im.putdata([tuple(rnd.randrange(256) for _ in range(3)) for _ in range(size[0] * size[1])])
    d, f = ImageDraw.Draw(im), ev.pick_font(14, "Az09@")
    for r in range(12):
        y = 40 + r * 34
        d.line([(20, y - 9), (size[0] - 20, y - 9)], fill=(209, 213, 219))
        for x, t in ((30, f"Rahim Uddin {r}"), (220, f"rahim{r}@example.test"), (430, f"+880 1700-00000{r}"), (620, f"TXN-88{r}31"), (760, f"{123.45 * (r + 1):.2f}")):
            d.text((x, y), t, font=f, fill=fg)
    faint = tuple(c - 4 if c > 127 else c + 4 for c in bg)
    d.text((30, 470), "Order note: call before delivery", font=f, fill=faint)
    im.save(path)
    return path


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.orig = screen(self.path("BUG-001_Order_Total_Actual_01.png"))

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, name):
        return os.path.join(self.dir, name)

    def tampered(self, change):
        """An annotated copy that was changed afterwards, saved with its metadata intact."""
        out, _ = ev.annotate(self.orig, [(758, 142, 50, 18, "rect")], LABEL)
        im, info = ev.load(out)
        im = change(im, info) or im
        bad = self.path("BUG-001_Order_Total_Annotated_09.png")
        ev.save_new(im, bad, info, ev.json.loads(info[ev.META]))
        return ev.verify(self.orig, bad)


class Annotate(Base):
    def check(self, original, marks, **kw):
        before = ev.sha256(original)
        out, edge_marks = ev.annotate(original, marks, LABEL, **kw)
        self.assertEqual(ev.verify(original, out), [])
        self.assertEqual(ev.sha256(original), before, "the original changed")
        return out, edge_marks

    def test_every_shape_preserves_all_content(self):
        for i, shape in enumerate(ev.SHAPES):
            _, edge_marks = self.check(self.orig, [(758, 142, 50, 18, shape)], out=self.path(f"BUG-001_Order_Total_Annotated_1{i}.png"))
            self.assertEqual(edge_marks, [], f"{shape}: outline not visible")

    def test_default_names_pair_with_the_original(self):
        self.assertTrue(self.check(self.orig, [(758, 142, 50, 18, "rect")])[0].endswith("BUG-001_Order_Total_Annotated_01.png"))
        retest = screen(self.path("BUG-001_Order_Total_Retest_02.png"))
        self.assertTrue(self.check(retest, [(758, 142, 50, 18, "rect")])[0].endswith("BUG-001_Order_Total_RetestAnnotated_02.png"))

    def test_original_is_embedded_pixel_exact_outside_the_marks(self):
        out, _ = self.check(self.orig, [(758, 142, 50, 18, "rect")])
        a, info = ev.load(out)
        o, _ = ev.load(self.orig)
        ox, oy = ev.json.loads(info[ev.META])["origin"]
        changed = ImageChops.difference(o, a.crop((ox, oy, ox + o.width, oy + o.height))).convert("L").point(lambda v: 255 if v else 0)
        self.assertEqual(ImageChops.multiply(changed, ev.content_mask(o)).getbbox(), None)
        self.assertLess(changed.histogram()[255], 0.02 * o.width * o.height)

    def test_label_is_outside_the_screenshot(self):
        out, _ = self.check(self.orig, [(758, 142, 50, 18, "rect")])
        a, info = ev.load(out)
        ox, oy = ev.json.loads(info[ev.META])["origin"]
        inside = a.crop((ox, oy, ox + 900, oy + 600))
        solid = Image.new("RGB", (40, 20), ev.RED).tobytes()
        self.assertFalse(any(inside.crop((x, y, x + 40, y + 20)).tobytes() == solid for x in range(0, 860, 10) for y in range(0, 580, 5)))

    def test_many_marks_edges_and_dark_theme(self):
        self.check(self.orig, [(28, 38, 95, 18, "rect"), (758, 142, 50, 18, "circle"), (218, 412, 150, 18, "highlight")])
        self.check(self.orig, [(0, 0, 900, 30, "rect")], out=self.path("BUG-001_Order_Total_Annotated_02.png"))
        self.check(self.orig, [(860, 560, 40, 40, "rect")], out=self.path("BUG-001_Order_Total_Annotated_03.png"))
        self.check(self.orig, [(28, 468, 220, 18, "rect")], out=self.path("BUG-001_Order_Total_Annotated_04.png"))
        dark = screen(self.path("BUG-002_Order_TotalDark_Actual_01.png"), bg=(17, 24, 39), fg=(229, 231, 235))
        self.check(dark, [(758, 142, 50, 18, "highlight")])

    def test_mobile_scale_and_short_screens(self):
        mobile = screen(self.path("BUG-003_Order_TotalMobile390_Actual_01.png"), size=(1170, 2532))
        self.check(mobile, [(253, 47, 17, 6, "rect")], scale=3)
        self.check(screen(self.path("BUG-004_Order_Bar_Actual_01.png"), size=(600, 60)), [(28, 38, 95, 18, "rect")])

    def test_photo_content_is_never_painted_over(self):
        photo = screen(self.path("BUG-005_Shop_Banner_Actual_01.png"), size=(400, 300), noise=True)
        out, edge_marks = self.check(photo, [(100, 100, 80, 40, "rect")])
        self.assertEqual(edge_marks, [1])
        a, info = ev.load(out)
        ox, oy = ev.json.loads(info[ev.META])["origin"]
        self.assertEqual(ImageChops.difference(a.crop((ox, oy, ox + 400, oy + 300)), ev.load(photo)[0]).getbbox(), None, "the photo was touched")
        self.assertEqual(a.getpixel((ox + 140, oy - 10)), ev.RED, "no column bar above the photo")
        self.assertEqual(a.getpixel((ox - 10, oy + 120)), ev.RED, "no row bar beside the photo")

    def test_a_rejected_copy_is_not_left_behind(self):
        out = self.path("BUG-001_Order_Total_Annotated_01.png")
        real, ev.verify = ev.verify, lambda *a: ["defect"]
        try:
            self.assertEqual(ev.main(["annotate", self.orig, "--mark", "758,142,50,18", "--label", LABEL]), 1)
        finally:
            ev.verify = real
        self.assertFalse(os.path.exists(out))

    def test_refusals(self):
        with self.assertRaises(ValueError):
            ev.annotate(self.orig, [(5000, 10, 50, 20, "rect")], LABEL)
        with self.assertRaises(ValueError):
            ev.annotate(self.orig, [(10, 10, 50, 20, "rect")], " ")
        with self.assertRaises(ValueError):
            ev.annotate(self.orig, [(10, 10, 50, 20, "rect")], LABEL, out=self.orig)
        ev.annotate(self.orig, [(10, 10, 50, 20, "rect")], LABEL)
        with self.assertRaises(ValueError):                              # never overwrites
            ev.annotate(self.orig, [(10, 10, 50, 20, "rect")], LABEL)


class Reject(Base):
    """Each of these must be rejected: zero tolerance."""
    area = (218, 100, 380, 200)                                          # emails, in the original's coordinates

    def box(self, info):
        ox, oy = ev.json.loads(info[ev.META])["origin"]
        return tuple(v + o for v, o in zip(self.area, (ox, oy, ox, oy)))

    def test_blur(self):
        self.assertTrue(self.tampered(lambda im, i: im.paste(im.crop(self.box(i)).filter(ImageFilter.GaussianBlur(1)), self.box(i)[:2])))

    def test_pixelation(self):
        def f(im, i):
            part = im.crop(self.box(i))
            im.paste(part.resize((part.width // 8, part.height // 8)).resize(part.size, Image.NEAREST), self.box(i)[:2])
        self.assertTrue(self.tampered(f))

    def test_black_and_white_boxes(self):
        for colour in ("black", "white"):
            with self.subTest(colour):
                self.assertTrue(self.tampered(lambda im, i: im.paste(colour, self.box(i))))
                for n in ("01", "09"):
                    os.remove(self.path(f"BUG-001_Order_Total_Annotated_{n}.png"))

    def test_translucent_overlay(self):
        def f(im, i):
            part = im.crop(self.box(i))
            im.paste(Image.blend(part, Image.new("RGB", part.size, ev.AMBER), 0.28), self.box(i)[:2])
        self.assertTrue(self.tampered(f))

    def test_values_replaced_by_asterisks(self):
        def f(im, i):
            x, y = self.box(i)[:2]
            im.paste("white", (x, y + 4, x + 160, y + 26))
            ImageDraw.Draw(im).text((x + 2, y + 6), "****@****", fill="black")
        self.assertTrue(self.tampered(f))

    def test_label_over_content(self):
        self.assertTrue(self.tampered(lambda im, i: ImageDraw.Draw(im).rectangle(self.box(i), fill=ev.RED)))

    def test_almost_invisible_text_covered(self):
        self.area = (28, 466, 250, 490)
        self.assertTrue(self.tampered(lambda im, i: im.paste("white", self.box(i))))

    def test_one_changed_character(self):
        self.area = (760, 40, 770, 56)
        self.assertTrue(self.tampered(lambda im, i: im.paste("white", self.box(i))))

    def test_cropped_and_resized(self):
        self.assertTrue(self.tampered(lambda im, i: im.crop((0, 0, im.width, 400))))
        for n in ("01", "09"):
            os.remove(self.path(f"BUG-001_Order_Total_Annotated_{n}.png"))
        self.assertTrue(self.tampered(lambda im, i: im.resize((im.width * 9 // 10, im.height * 9 // 10))))

    def test_original_modified_afterwards(self):
        out, _ = ev.annotate(self.orig, [(758, 142, 50, 18, "rect")], LABEL)
        im, _ = ev.load(self.orig)
        im.paste("black", self.area)
        im.save(self.orig)
        self.assertTrue(ev.verify(self.orig, out))

    def test_copy_without_annotation_and_other_tools(self):
        im, _ = ev.load(self.orig)
        other = self.path("other.png")
        im.save(other)
        self.assertTrue(ev.verify(self.orig, other))                     # nothing marked
        big = Image.new("RGB", (1100, 600), "white")                     # made with another tool: original at 0,0, label beside it
        big.paste(im, (0, 0))
        ImageDraw.Draw(big).text((920, 100), "Total wrong", fill="red")
        big.save(other)
        self.assertEqual(ev.verify(self.orig, other, (0, 0)), [])
        ImageDraw.Draw(big).rectangle((750, 135, 830, 165), fill="red")
        big.save(other)
        self.assertTrue(ev.verify(self.orig, other, (0, 0)))


class Combine(Base):
    def panels(self):
        a, _ = ev.annotate(self.orig, [(758, 142, 50, 18, "rect")], LABEL)
        second = screen(self.path("BUG-001_Order_TotalMobile390_Actual_01.png"), size=(780, 900))
        b, _ = ev.annotate(second, [(28, 38, 95, 18, "circle")], LABEL)
        return [a, b]

    def test_panels_stay_complete_and_1_to_1(self):
        panels = self.panels()
        for n, layout in enumerate(("row", "column"), 1):
            out = ev.combine(panels, self.path(f"BUG-001_Order_Total_Combined_0{n}.png"), ["Expected · Admin", "Actual · Vendor"], "TC_014 · BUG-001", layout)
            self.assertEqual(ev.verify_combined(out, panels), [])

    def test_altered_or_resized_panels_are_rejected(self):
        panels = self.panels()
        out = ev.combine(panels, self.path("BUG-001_Order_Total_Combined_01.png"), ["a", "b"], "t")
        im, _ = ev.load(out)
        half = self.path("half.png")
        im.resize((im.width // 2, im.height // 2)).save(half)
        self.assertEqual(len(ev.verify_combined(half, panels)), 2)
        im.paste("black", (300, 200, 340, 210))
        im.save(half)
        self.assertEqual(len(ev.verify_combined(half, panels)), 1)

    def test_one_issue_per_image(self):
        panels = self.panels()
        other = screen(self.path("BUG-002_Order_Total_Annotated_01.png"))
        with self.assertRaises(ValueError):
            ev.combine([panels[0], other], self.path("BUG-001_Order_Total_Combined_01.png"), ["a", "b"], "t")
        with self.assertRaises(ValueError):
            ev.combine(panels, self.path("BUG-001_Order_Total_Combined_01.png"), ["a"], "t")


if __name__ == "__main__":
    unittest.main()
