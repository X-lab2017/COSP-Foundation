"""Verify that a COSP light-edit log reconstructs the supplied clean text."""
import argparse
import difflib
import json
import re
from pathlib import Path


def read(path):
    return Path(path).read_text(encoding="utf-8-sig")


def verify(old, new, changes):
    if not isinstance(changes, list):
        raise ValueError("变更表应为数组")
    labels = list(re.finditer(r'<a\s+id=["\x27]p([0-9]+|[ivxlcdm]+)["\x27]\s*></a>', old))
    spans = []
    for i, c in enumerate(changes, 1):
        if not isinstance(c, dict) or not all(isinstance(c.get(k), str) and c[k].strip()
                                              for k in ("src", "dst", "reason")):
            raise ValueError(f"第 {i} 处缺完整原段、改段或理由")
        a, b = c["src"], c["dst"]
        if not c.get("page") or a == b or old.count(a) != 1:
            raise ValueError(f"第 {i} 处缺页码、无变化，或原段无法唯一定位")
        start = old.index(a)
        end = start + len(a)
        if labels:
            here = [m for m in labels if m.end() <= start]
            if (not here or here[-1][1] != str(c["page"])
                    or any(start <= m.start() < end for m in labels)):
                raise ValueError(f"第 {i} 处页码不符或改动跨页")
        spans.append((start, end, b))
    pos, output = 0, []
    for start, end, replacement in sorted(spans):
        if start < pos:
            raise ValueError("不同条目改动范围重叠")
        output.extend([old[pos:start], replacement])
        pos = end
    expected = "".join(output) + old[pos:]
    if expected != new:
        diff = difflib.unified_diff(expected.splitlines(True), new.splitlines(True),
                                    "记录还原稿", "清稿", n=1)
        raise ValueError("有未列明的改动或改文不符\n" + "".join(diff)[:1200])
    return len(spans)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("source", "clean", "changes"):
        parser.add_argument(field)
    args = parser.parse_args()
    try:
        count = verify(read(args.source), read(args.clean), json.loads(read(args.changes)))
    except (OSError, ValueError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(f"已还原清稿的全部 {count} 处改动。请另核事实、语义和印样。")
