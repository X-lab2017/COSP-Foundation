"""离线重排 240 页讲读版，并核对书签、链接和版面。"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import fitz

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
LOGS = HERE / "logs"
BASE = HERE.parents[2] / "2026-12-30" / "full-v1.4"
BASE_NAME = "开源通识读本_全书精修合订评审稿.pdf"
BASE_SHA = "1fc03832e481dfb6e11a386eb0524d7818f0798f6db749810503458dd9fdd0aa"
EDITIONS = ("开源通识读本_专家终审打印本.pdf", "开源通识读本_专家终审_A4双面打印.pdf")


def plate_source(explicit, temp):
    source = explicit.resolve() if explicit else BASE / BASE_NAME
    if not source.exists() and not explicit:
        manifest = BASE / "edition.json"
        if not manifest.is_file():
            raise SystemExit("找不到同仓 v1.4 归档，请用 --base-pdf 指定母本原件。")
        meta = json.loads(manifest.read_text(encoding="utf-8"))
        source = temp / BASE_NAME
        with source.open("wb") as out:
            for i in range(1, 5):
                name = f"original/COSP-20261230-v1.4.pdf.{i:03d}"
                part = (BASE / name).read_bytes()
                if hashlib.sha256(part).hexdigest() != meta["files"][name]["sha256"]:
                    raise SystemExit(f"v1.4 分卷校验失败，请重新获取 {name}")
                out.write(part)
    if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != BASE_SHA:
        raise SystemExit(f"请确认使用 v1.4 原件，预期 SHA-256 为 {BASE_SHA}")
    return source


def destinations(rows):
    return [{k: v for k, v in row.items() if k not in ("id", "xref")} for row in rows]


def compare(pdf, reference):
    with fitz.open(reference) as ref:
        if (ref.get_page_labels() != pdf.get_page_labels() or ref.get_toc() != pdf.get_toc()
                or destinations(row[3] for row in ref.get_toc(False)) !=
                destinations(row[3] for row in pdf.get_toc(False))):
            raise SystemExit(f"{reference.name} 页签或书签有差异")
        for n, (a, b) in enumerate(zip(ref, pdf, strict=True), 1):
            if (a.rect != b.rect or a.get_text() != b.get_text()
                    or destinations(a.get_links()) != destinations(b.get_links())
                    or a.get_pixmap(dpi=96).digest != b.get_pixmap(dpi=96).digest):
                raise SystemExit(f"{reference.name} 第 {n} 个 PDF 页与原件有差异")
        print("与原件逐页比对通过（文字、链接、96 dpi 像素）")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-pdf", type=Path, default=os.environ.get("COSP_BASE_PDF"),
                        help="指定 v1.4 原件，默认从同仓分卷临时恢复")
    parser.add_argument("--compare", type=Path, help="两份讲读版原件所在目录，用于逐页比对")
    args = parser.parse_args()
    if args.compare and args.compare.resolve() == BUILD:
        parser.error("比对原件请放在 build 之外")
    BUILD.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=BUILD) as work:
        temp = Path(work)
        base = plate_source(args.base_pdf, temp)
        env = dict(os.environ, COSP_BASE_PDF=str(base), PYTHONUTF8="1")
        if env.get("COSP_FONTS"):
            env["COSP_FONTS"] = str(Path(env["COSP_FONTS"]).resolve())
        with (LOGS / "compile.log").open("w", encoding="utf-8") as log:
            for script in ("whole.py", "editions.py"):
                subprocess.run([sys.executable, "-u", script, str(temp / "press.pdf")],
                               cwd=HERE, env=env, check=True, stdout=log)
    report = json.loads((LOGS / "final.json").read_text(encoding="utf-8"))
    if report["alerts"] or report["issues"]:
        raise SystemExit("排版检查发现异常，请查看 logs/final.json")
    for name in EDITIONS:
        with fitz.open(BUILD / name) as pdf:
            count = Counter(a["kind"] for page in pdf for a in page.get_links())
            if (len(pdf), len(pdf.get_toc()), count) != (240, 217, {fitz.LINK_GOTO: 619, fitz.LINK_URI: 271}):
                raise SystemExit(f"{name} 页数、书签或链接数量不符")
            print(f"已核验 build/{name}（240 页，217 条书签，619 条内链，271 条外链）")
            if args.compare:
                compare(pdf, args.compare / name)


if __name__ == "__main__":
    main()
