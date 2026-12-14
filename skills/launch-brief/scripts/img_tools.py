from collections import deque
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter


def save(im, path, q=86):
    im.save(path, "WEBP", quality=q, method=6)
    print(path, im.size)


def knock(im, lum_t=232, sat_t=14):
    a = np.asarray(im.convert("RGB")).astype(int)
    h, w, _ = a.shape
    ok = (a.mean(2) > lum_t) & ((a.max(2) - a.min(2)) < sat_t)
    seen = np.zeros((h, w), bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if ok[y, x] and not seen[y, x]:
                seen[y, x] = 1
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if ok[y, x] and not seen[y, x]:
                seen[y, x] = 1
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and ok[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = 1
                q.append((ny, nx))
    out = Image.fromarray(np.dstack([a.astype(np.uint8), np.where(seen, 0, 255).astype(np.uint8)]), "RGBA")
    out.putalpha(out.getchannel("A").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)))
    return out


def rrmask(im, box, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, r, fill=255)
    out = im.convert("RGBA")
    out.putalpha(m.filter(ImageFilter.GaussianBlur(1)))
    return out.crop(out.getchannel("A").getbbox())


def fade_bottom(im, frac=.18):
    a = np.asarray(im.convert("RGBA")).copy()
    h = a.shape[0]
    n = int(h * frac)
    for i in range(n):
        a[h - n + i, :, 3] = (a[h - n + i, :, 3] * (1 - (i + 1) / n)).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def unline(im, vert_xmax=None, min_len=8):
    a = np.asarray(im.convert("RGB"))
    g = a.astype(int).mean(2)
    m = np.zeros(g.shape, np.uint8)
    for d in (2, 3):
        up, dn = np.roll(g, d, 0), np.roll(g, -d, 0)
        m |= ((np.abs(up - dn) < 16) & (np.abs((up + dn) / 2 - g) > 26)).astype(np.uint8)
        if vert_xmax:
            lf, rt = np.roll(g, d, 1), np.roll(g, -d, 1)
            vt = (np.abs(lf - rt) < 16) & (np.abs((lf + rt) / 2 - g) > 26)
            vt[:, vert_xmax:] = False
            m |= vt.astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros_like(m)
    for i in range(1, n):
        _, _, ww, hh, _ = st[i]
        if max(ww, hh) >= min_len and min(ww, hh) <= 4:
            keep[lab == i] = 255
    keep = cv2.dilate(keep, np.ones((3, 3), np.uint8))
    return Image.fromarray(cv2.inpaint(a, keep, 3, cv2.INPAINT_TELEA))


def inpaint_segments(im, segments, width=2):
    a = np.asarray(im.convert("RGBA")).copy()
    rgb = np.ascontiguousarray(a[:, :, :3])
    m = np.zeros(rgb.shape[:2], np.uint8)
    for p, q in segments:
        cv2.line(m, p, q, 255, width)
    a[:, :, :3] = cv2.inpaint(rgb, m, 3, cv2.INPAINT_TELEA)
    return Image.fromarray(a, "RGBA")


def fill_edge(im, px=2):
    im = im.convert("RGB")
    p = im.load()
    for y in range(im.height):
        for x in range(im.width - px, im.width):
            p[x, y] = p[im.width - px - 2, y]
    return im


def thumb(im, path, h=200):
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox())
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
    save(im, path, 90)
    return im
