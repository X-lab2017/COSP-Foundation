"""校验讲读版原件并在指定目录内无损还原。只需 Python 标准库。"""
import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def checked(data, item):
    if len(data) != item["bytes"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("文件长度或 SHA-256 不符，请重新取得 " + item["path"])
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="核对分卷和解包后的两份原件，不写出文件")
    parser.add_argument("--all", action="store_true", help="另核对清单内所有随附文件")
    parser.add_argument("--output", type=Path, default=ROOT / "restored", help="原件输出目录")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "edition.json").read_text(encoding="utf-8"))
    assets = {item["path"]: item for item in manifest["files"]}
    parts = manifest["archive"]["parts"]
    if args.all:
        for name, item in assets.items():
            if name not in parts:
                checked((ROOT / name).read_bytes(), item)
        print("随附文件通过校验。")
    package = b"".join(checked((ROOT / name).read_bytes(), assets[name]) for name in parts)
    wanted = {item["path"]: item for item in manifest["archive"]["originals"]}
    with tarfile.open(fileobj=io.BytesIO(package), mode="r:xz") as archive:
        if sorted(archive.getnames()) != sorted(wanted):
            raise SystemExit("分卷内容与原件清单不符。")
        data = {}
        for name, item in wanted.items():
            member = archive.getmember(name)
            if Path(name).name != name or not member.isfile() or member.size != item["bytes"]:
                raise SystemExit("原件条目不符。")
            data[name] = checked(archive.extractfile(member).read(), item)
            print(item["sha256"], name)
    if args.check:
        return
    dest = args.output
    dest.mkdir(exist_ok=True, parents=True)
    for name, item in wanted.items():
        target = dest / name
        if target.exists():
            checked(target.read_bytes(), item)
            print("已存在相同文件", target)
            continue
        with target.open("xb") as out:
            out.write(data[name])
        print("已还原", target)


if __name__ == "__main__":
    main()
