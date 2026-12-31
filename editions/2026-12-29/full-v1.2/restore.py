"""在本目录复原全书评审稿 PDF。仅使用 Python 3 标准库。"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = "dac077779a7510fa95c7318e5cced4125f69f7eb3fe414fbd39ff72e133fe33f"


def main():
    data = json.loads((HERE / "edition.json").read_text(encoding="utf-8"))
    info = data["original"]
    items = {item["path"]: item for item in data["files"]}
    chunks = []
    for name in info["parts"]:
        source = HERE / name
        block = source.read_bytes()
        if len(block) != items[name]["bytes"] or hashlib.sha256(block).hexdigest() != items[name]["sha256"]:
            sys.exit("分段校验失败，未输出文件　" + name)
        chunks.append(block)
    content = b"".join(chunks)
    if len(content) != info["bytes"] or hashlib.sha256(content).hexdigest() != EXPECTED or info["sha256"] != EXPECTED:
        sys.exit("原件校验失败，未输出文件。")
    dest = HERE / "开源通识读本_全书评审稿.pdf"
    if dest.exists():
        if dest.read_bytes() != content:
            sys.exit("同名文件内容不同，已保留原文件。")
    else:
        with dest.open("xb") as out:
            out.write(content)
    if hashlib.sha256(dest.read_bytes()).hexdigest() != EXPECTED:
        sys.exit("输出文件校验失败。")
    print("校验通过", dest.name, EXPECTED)


if __name__ == "__main__":
    main()
