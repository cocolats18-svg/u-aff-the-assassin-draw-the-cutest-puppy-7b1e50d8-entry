#!/usr/bin/env python3
"""Draw the Cutest Puppy -- original programmatic illustration.

Pure Python 3.13 standard library only. A small rasterizer draws a cute
golden puppy (big head, floppy ears, huge round eyes, tiny paws) in a warm
sunny garden, then encodes the frame as a PNG with zlib/struct.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x0, x1, y, c):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        r, g, b = c
        for x in range(x0, x1 + 1):
            self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b
            i += 3

    def fill_rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            self.hline(x0, x1, y, c)

    def fill_circle(self, cx, cy, r, c):
        self.fill_ellipse(cx, cy, r, r, c)

    def fill_ellipse(self, cx, cy, rx, ry, c):
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            self.hline(int(cx - dx), int(cx + dx), y, c)

    def fill_poly(self, pts, c):
        # Scanline polygon fill.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(xs[k]), int(xs[k + 1]), y, c)

    def vgrad(self, y0, y1, top, bot):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            t = (y - y0) / max(1, y1 - y0)
            c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
            self.hline(0, self.w - 1, y, c)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---- palette ----
SKY_TOP = (255, 226, 178)
SKY_BOT = (255, 244, 214)
SUN = (255, 214, 110)
SUN_CORE = (255, 232, 150)
HILL = (168, 214, 150)
HILL2 = (146, 200, 132)
GRASS = (124, 190, 110)
GRASS_D = (104, 172, 94)
FUR = (242, 193, 130)
FUR_D = (228, 168, 102)
FUR_L = (250, 214, 164)
EAR = (176, 118, 66)
EAR_D = (150, 96, 52)
CREAM = (255, 240, 216)
OUTLINE = (122, 78, 40)
EYE = (58, 38, 26)
NOSE = (74, 44, 38)
TONGUE = (244, 130, 150)
TONGUE_D = (228, 104, 128)
BLUSH = (244, 150, 130)
BOW = (232, 84, 110)
WHITE = (255, 255, 255)


def draw():
    cv = Canvas(W, H)
    # sky
    cv.vgrad(0, 700, SKY_TOP, SKY_BOT)
    # sun with soft halo
    for r, c in ((190, (255, 226, 160)), (150, (255, 220, 140)),
                 (115, SUN), (88, SUN_CORE)):
        cv.fill_circle(150, 140, r, c)
    # soft clouds
    for cx, cy, s in ((700, 130, 90), (820, 170, 70), (880, 110, 60),
                      (300, 90, 60), (210, 130, 45)):
        cv.fill_ellipse(cx, cy, s, int(s * 0.45), (255, 252, 244))
    # distant hills
    cv.fill_ellipse(180, 760, 420, 130, HILL)
    cv.fill_ellipse(880, 780, 460, 150, HILL2)
    # grass
    cv.fill_rect(0, 700, W - 1, H - 1, GRASS)
    for y in range(700, H):
        t = (y - 700) / 324.0
        cv.hline(0, W - 1, y, lerp(GRASS, GRASS_D, t))
    # grass tufts
    for gx, gy, s in ((90, 880, 26), (180, 950, 30), (920, 900, 28),
                      (860, 980, 32), (60, 990, 30), (980, 960, 26),
                      (330, 990, 24), (700, 990, 26)):
        cv.fill_poly([(gx - s, gy), (gx - s // 2, gy - s), (gx, gy - s // 3),
                      (gx + s // 2, gy - s), (gx + s, gy)], GRASS_D)
    # flowers
    for fx, fy, pet in ((120, 780, (255, 150, 170)), (880, 800, (255, 255, 255)),
                        (60, 830, (255, 210, 90)), (950, 850, (255, 150, 170)),
                        (760, 760, (255, 210, 90)), (250, 770, (255, 255, 255))):
        for ang in range(5):
            a = ang * 2 * math.pi / 5 - math.pi / 2
            cv.fill_circle(int(fx + 11 * math.cos(a)),
                           int(fy + 11 * math.sin(a)), 8, pet)
        cv.fill_circle(fx, fy, 7, (255, 200, 60))

    # ---- puppy ----
    cx = 512
    # soft shadow under puppy
    cv.fill_ellipse(cx, 950, 260, 42, (90, 140, 80))
    # tail peeking out on the left, wagging
    cv.fill_poly([(330, 850), (290, 800), (262, 818), (292, 872),
                  (322, 884)], FUR_D)
    cv.fill_circle(272, 812, 26, FUR_L)
    # waving paw on the right, with toe beans
    cv.fill_poly([(700, 830), (760, 780), (800, 800), (770, 860),
                  (720, 880)], FUR_D)
    cv.fill_circle(795, 795, 34, FUR_L)
    for k in (-1, 0, 1):
        cv.fill_circle(795 + k * 15, 772, 6, FUR_D)
    # body
    cv.fill_ellipse(cx, 880, 210, 120, FUR)
    cv.fill_ellipse(cx, 905, 150, 78, CREAM)  # belly patch
    # back paws
    cv.fill_ellipse(cx - 150, 940, 62, 34, FUR)
    cv.fill_ellipse(cx + 150, 940, 62, 34, FUR)
    # front legs + paws
    cv.fill_ellipse(cx - 95, 900, 52, 66, FUR)
    cv.fill_ellipse(cx + 95, 900, 52, 66, FUR)
    for px in (cx - 95, cx + 95):
        cv.fill_ellipse(px, 952, 58, 30, CREAM)
        for k in (-1, 0, 1):
            cv.fill_circle(px + k * 24, 962, 7, FUR_D)
    # floppy ears (behind head)
    cv.fill_ellipse(cx - 215, 560, 78, 150, OUTLINE)
    cv.fill_ellipse(cx + 215, 560, 78, 150, OUTLINE)
    cv.fill_ellipse(cx - 212, 562, 66, 136, EAR)
    cv.fill_ellipse(cx + 212, 562, 66, 136, EAR)
    cv.fill_ellipse(cx - 205, 600, 40, 90, EAR_D)
    cv.fill_ellipse(cx + 205, 600, 40, 90, EAR_D)
    # head
    cv.fill_ellipse(cx, 560, 235, 215, OUTLINE)
    cv.fill_ellipse(cx, 558, 222, 202, FUR)
    # forehead tuft: soft three-lobed swirl hugging the top of the head
    cv.fill_circle(cx - 22, 372, 26, FUR_L)
    cv.fill_circle(cx + 4, 362, 28, FUR_L)
    cv.fill_circle(cx + 30, 374, 24, FUR_L)
    # muzzle
    cv.fill_ellipse(cx, 640, 128, 92, CREAM)
    cv.fill_ellipse(cx, 622, 96, 60, CREAM)
    # cheeks / blush
    cv.fill_ellipse(cx - 165, 640, 42, 26, BLUSH)
    cv.fill_ellipse(cx + 165, 640, 42, 26, BLUSH)
    # eyes: huge and round, with little lashes
    for ex in (cx - 105, cx + 105):
        side = -1 if ex < cx else 1
        for k, (dx, dy) in enumerate(((-26, -46), (-38, -34), (-44, -18))):
            cv.fill_poly([(ex + side * dx, 520 + dy),
                          (ex + side * (dx + 16), 520 + dy - 8),
                          (ex + side * (dx + 4), 520 + dy + 8)], OUTLINE)
        cv.fill_ellipse(ex, 520, 62, 70, OUTLINE)
        cv.fill_ellipse(ex, 520, 54, 62, WHITE)
        cv.fill_ellipse(ex, 528, 40, 46, EYE)
        cv.fill_circle(ex - 14, 508, 14, WHITE)
        cv.fill_circle(ex + 16, 542, 7, WHITE)
    # nose
    cv.fill_poly([(cx - 42, 600), (cx + 42, 600), (cx + 30, 636),
                  (cx, 648), (cx - 30, 636)], NOSE)
    cv.fill_ellipse(cx - 16, 610, 10, 6, (150, 110, 105))
    # mouth + tongue
    cv.fill_poly([(cx, 648), (cx - 6, 668), (cx - 34, 676), (cx - 52, 662),
                  (cx - 34, 686), (cx, 692), (cx + 34, 686), (cx + 52, 662),
                  (cx + 34, 676), (cx + 6, 668)], OUTLINE)
    cv.fill_ellipse(cx, 716, 34, 40, TONGUE_D)
    cv.fill_ellipse(cx, 710, 28, 32, TONGUE)
    cv.fill_ellipse(cx, 700, 12, 8, (250, 170, 185))
    # little red bow pinned on the left ear
    bx, by = cx - 252, 452
    cv.fill_poly([(bx, by), (bx - 52, by - 26), (bx - 52, by + 26)], BOW)
    cv.fill_poly([(bx, by), (bx + 52, by - 26), (bx + 52, by + 26)], BOW)
    cv.fill_circle(bx, by, 16, (210, 60, 88))
    # floating hearts
    for hx, hy, s in ((830, 330, 26), (180, 300, 20), (880, 470, 16)):
        cv.fill_circle(hx - s // 2, hy - s // 4, s // 2, (244, 120, 140))
        cv.fill_circle(hx + s // 2, hy - s // 4, s // 2, (244, 120, 140))
        cv.fill_poly([(hx - s, hy), (hx + s, hy), (hx, hy + s)],
                     (244, 120, 140))
    return cv


def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    cv = draw()
    write_png(cv, os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
