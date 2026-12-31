"""用仓库外的原始分卷复原验收 PDF。仅使用 Python 3 标准库。"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXPECTED = "4b87d17edfa8aa282c433d54b9c91e73a4531f544b2a2950286f3f7ae6c12b4d"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parts-dir", required=True, type=Path, help="本地存放原始分卷的目录")
    args = parser.parse_args()
    data = json.loads((HERE / "edition.json").read_text(encoding="utf-8"))
    info = data["original"]
    items = data["external_parts"]
    chunks = []
    for name in info["parts"]:
        source = args.parts_dir / Path(name).name
        block = source.read_bytes()
        if len(block) != items[name]["bytes"] or hashlib.sha256(block).hexdigest() != items[name]["sha256"]:
            sys.exit("分段校验失败，未输出文件　" + name)
        chunks.append(block)
    content = b"".join(chunks)
    if len(content) != info["bytes"] or hashlib.sha256(content).hexdigest() != EXPECTED or info["sha256"] != EXPECTED:
        sys.exit("原件校验失败，未输出文件。")
    dest = args.parts_dir / "开源通识读本_全书准定稿_v1.1.pdf"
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
