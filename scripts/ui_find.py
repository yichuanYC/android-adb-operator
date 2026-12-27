#!/usr/bin/env python3
"""ui_find.py — 在 uiautomator dump 的 XML 里按文字找节点，输出中心坐标。

用法:
    python3 ui_find.py <ui.xml> <关键字>

输出:
    cx,cy | text=... | desc=... | bounds=... | clickable=...
"""
import sys
import re
import xml.etree.ElementTree as ET


def center(bounds):
    m = re.findall(r"-?\d+", bounds or "")
    if len(m) == 4:
        x0, y0, x1, y1 = map(int, m)
        return (x0 + x1) // 2, (y0 + y1) // 2
    return None


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    path, kw = sys.argv[1], sys.argv[2]
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as e:
        print(f"cannot read {path}: {e}", file=sys.stderr)
        return 2
    n = 0
    for node in root.iter("node"):
        text = (node.get("text") or "").strip()
        desc = (node.get("content-desc") or "").strip()
        if kw in text or kw in desc:
            c = center(node.get("bounds"))
            if c:
                n += 1
                print(
                    f"{c[0]},{c[1]} | text={text!r} | desc={desc!r} "
                    f"| bounds={node.get('bounds')} | clickable={node.get('clickable')}"
                )
    if n == 0:
        print("NOT FOUND:", kw)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
