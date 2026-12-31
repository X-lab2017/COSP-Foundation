"""核对原始分段，复原本版交付 PDF。只使用 Python 3 标准库。"""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def checked_bytes(path, record):
    data = path.read_bytes()
    check(len(data) == record["bytes"] and
          hashlib.sha256(data).hexdigest() == record["sha256"],
          f"文件校验失败　{path.name}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="核验整版文件，不写出 PDF")
    parser.add_argument("--parts-dir", type=Path, help="本地存放原始分卷的目录。仅核验仓内文件时可省略")
    args = parser.parse_args()
    edition = json.loads((HERE / "edition.json").read_text(encoding="utf-8"))
    source = edition["original"]
    records = edition["files"]
    if args.check:
        for name, record in records.items():
            checked_bytes(HERE / name, record)
        with ZipFile(HERE / edition["review_package"]) as archive:
            check(archive.testzip() is None, "离线对照包损坏")
            for name, entry in edition["archive_copies"].items():
                check((HERE / name).read_bytes() == archive.read(entry), f"与对照包内容不符　{name}")
        print(f"核验通过　{len(records)} 个归档文件，含离线对照包")
        if not args.parts_dir:
            return
    if not args.parts_dir:
        parser.error("复原时须用 --parts-dir 指定仓库外的分卷目录")
    pdf = b"".join(checked_bytes(args.parts_dir / Path(name).name, edition["external_parts"][name])
                   for name in source["parts"])
    check(len(pdf) == source["bytes"] and hashlib.sha256(pdf).hexdigest() == source["sha256"],
          "交付原件整体校验失败")
    if args.check:
        print("仓外原件通过校验。")
        return
    target = args.parts_dir / source["filename"]
    if target.exists():
        checked_bytes(target, source)
        print(f"已有相同的交付原件　{target}")
        return
    with target.open("xb") as f:
        f.write(pdf)
    checked_bytes(target, source)
    print(f"交付原件已复原并通过校验　{target}")


if __name__ == "__main__":
    main()
