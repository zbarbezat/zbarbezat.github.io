"""Trace body / pickguard / headstock outlines from the reference photo -> jm_outline.json
(coordinates are in the 1118-wide display space: original / 1.03)."""
import json, subprocess
from collections import deque

SRC = "/Users/zak/src/site-redesign/photos/jm_nobg.jpg"
OUT = "/Users/zak/src/site-redesign/blender/jm_outline.json"
W, H = 1118, 2576
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", SRC, "-vf", f"scale={W}:{H}",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout


def px(x, y):
    i = (y * W + x) * 3
    return raw[i], raw[i + 1], raw[i + 2]


def fill_holes(m):
    seen = set()
    q = deque([(0, 0)])
    seen.add((0, 0))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in seen and (nx, ny) not in m:
                seen.add((nx, ny))
                q.append((nx, ny))
    return {(x, y) for y in range(H) for x in range(W) if (x, y) not in seen}


def largest(m):
    left, best = set(m), set()
    while left:
        s = left.pop()
        comp, q = {s}, [s]
        while q:
            x, y = q.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in left:
                    left.remove(n)
                    comp.add(n)
                    q.append(n)
        if len(comp) > len(best):
            best = comp
    return best


def grow(m, r):
    for _ in range(r):
        m = m | {(x + dx, y + dy) for x, y in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    return m


def shrink(m, r):
    for _ in range(r):
        m = {(x, y) for x, y in m if (x + 1, y) in m and (x - 1, y) in m and (x, y + 1) in m and (x, y - 1) in m}
    return m


def contour(m):
    start = min(m, key=lambda p: (p[1], p[0]))
    nb = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    path, cur, d = [start], start, 6
    for _ in range(200000):
        for k in range(8):
            nd = (d + 6 + k) % 8
            n = (cur[0] + nb[nd][0], cur[1] + nb[nd][1])
            if n in m:
                cur, d = n, nd
                break
        if cur == start:
            break
        path.append(cur)
    return path


def smooth(path, window=9, step=9):
    n = len(path)
    out = []
    for i in range(0, n, step):
        seg = [path[(i + k) % n] for k in range(-window, window + 1)]
        out.append([round(sum(p[0] for p in seg) / len(seg), 2), round(sum(p[1] for p in seg) / len(seg), 2)])
    return out


def red(x, y):
    r, g, b = px(x, y)
    return r > 70 and r - g > 55 and r - b > 40


def backdrop(x, y):                       # white paper and its grey drop shadow
    r, g, b = px(x, y)
    return max(r, g, b) - min(r, g, b) < 30 and min(r, g, b) > 70


seen = {(0, 0)}
q = deque([(0, 0)])
while q:
    x, y = q.popleft()
    for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= n[0] < W and 0 <= n[1] < H and n not in seen and backdrop(*n):
            seen.add(n)
            q.append(n)
body = {(x, y) for y in range(1290, 2475) for x in range(120, 1010) if (x, y) not in seen}
body = fill_holes(largest(shrink(grow(body, 2), 2)))
solid = set(body)
body = {(x, y) for x, y in body if not (486 <= x <= 606 and y < 1592)}   # the neck pocket
body = largest(body)

head = {(x, y) for y in range(90, 527) for x in range(400, 720) if red(x, y)}
head = fill_holes(shrink(grow(largest(head), 5), 5))


def cream(x, y):
    r, g, b = px(x, y)
    return r > 205 and g > 180 and b > 135 and r - g < 45


inner = shrink(solid, 12)
pg = {(x, y) for x, y in inner if y < 2230 and cream(x, y)}
pg = largest(shrink(grow(pg, 6), 6))
pg = fill_holes(pg)

json.dump({"body": smooth(contour(body)), "head": smooth(contour(head), 4, 5), "guard": smooth(contour(pg), 6, 8)},
          open(OUT, "w"))
print(len(body), len(head), len(pg))
