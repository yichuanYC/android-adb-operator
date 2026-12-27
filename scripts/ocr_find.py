#!/usr/bin/env python3
"""ocr_find.py — 截图 OCR，按关键字找文字块并输出中心坐标。

用法:
    ocr_find.py <png> <关键字> [最小置信度，默认 40]

输出:
    命中 '文字' conf=97 tap=720,1559 box=(x0,y0)-(x1,y1)

依赖:
    tesseract（含 chi_sim 语言包）：apt-get install tesseract-ocr tesseract-ocr-chi-sim
"""
import csv
import io
import os
import subprocess
import sys


def ocr_items(png):
    try:
        pr = subprocess.run(
            ["tesseract", png, "stdout", "-l", "chi_sim+eng", "--psm", "6", "tsv"],
            capture_output=True, text=True,
        )
    except FileNotFoundError:
        print("tesseract not found: apt-get install tesseract-ocr tesseract-ocr-chi-sim",
              file=sys.stderr)
        return None
    if pr.returncode != 0:
        print("tesseract failed: " + (pr.stderr or "").strip()[:400], file=sys.stderr)
        return None

    rows = list(csv.DictReader(io.StringIO(pr.stdout), delimiter="\t"))
    items = []
    for r in rows:
        txt = (r.get("text") or "").strip()
        if not txt:
            continue
        try:
            conf = float(r["conf"])
        except Exception:
            continue
        if conf < 0:
            continue
        try:
            x, y, w, h = (int(r[k]) for k in ("left", "top", "width", "height"))
        except Exception:
            continue
        items.append(dict(
            text=txt, conf=conf, x=x, y=y, w=w, h=h,
            key=(r["block_num"], r["par_num"], r["line_num"]),
        ))
    return items


def word_clusters(items, gap=40):
    """同一行内按字间距切成词块，避免把整行合并成一个框。"""
    lines = {}
    for it in items:
        lines.setdefault(it["key"], []).append(it)
    clusters = []
    for its in lines.values():
        its.sort(key=lambda v: v["x"])
        cur = None
        for it in its:
            if cur and it["x"] - cur["x1"] <= gap:
                cur["text"] += it["text"]
                cur["conf"] = max(cur["conf"], it["conf"])
                cur["x1"] = max(cur["x1"], it["x"] + it["w"])
                cur["y0"] = min(cur["y0"], it["y"])
                cur["y1"] = max(cur["y1"], it["y"] + it["h"])
            else:
                if cur:
                    clusters.append(cur)
                cur = dict(
                    text=it["text"], conf=it["conf"],
                    x0=it["x"], y0=it["y"],
                    x1=it["x"] + it["w"], y1=it["y"] + it["h"],
                )
        if cur:
            clusters.append(cur)
    return clusters


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    png, kw = sys.argv[1], sys.argv[2]
    if not os.path.isfile(png):
        print("no such file:", png, file=sys.stderr)
        return 2
    minconf = float(sys.argv[3]) if len(sys.argv) > 3 else 40.0

    items = ocr_items(png)
    if items is None:
        return 2

    hits = []
    for g in word_clusters(items):
        if g["conf"] < minconf:
            continue
        # 反向包含只接受 >=2 字的文本，避免单字误命中（如底部导航的“我”）。
        if kw in g["text"] or (len(g["text"]) >= 2 and g["text"] in kw):
            hits.append(g)

    if not hits:
        print("NOT FOUND:", kw)
        return 1

    for g in sorted(hits, key=lambda v: -v["conf"]):
        cx = (g["x0"] + g["x1"]) // 2
        cy = (g["y0"] + g["y1"]) // 2
        print(
            f"命中 {g['text']!r} conf={g['conf']:.0f} tap={cx},{cy} "
            f"box=({g['x0']},{g['y0']})-({g['x1']},{g['y1']})"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
