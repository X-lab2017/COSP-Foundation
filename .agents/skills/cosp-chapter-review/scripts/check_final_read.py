"""Check the audit record and final file identity, never editorial quality."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

def check(log, path):
    def require(ok, why):
        if not ok:
            raise ValueError(why)

    def required(obj, fields):
        require(isinstance(obj, dict), "记录应为对象")
        for field in fields.split():
            require(isinstance(obj.get(field), str) and obj[field].strip(), "缺字段 " + field)

    required(log, "chapter sha256 reader mode retelling keep final_read layout_check")
    require(log["mode"] == "independent", "尚待独立审读")
    require(path.stat().st_size > 0, "空文件")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == log["sha256"], "交付件与记录不符")
    pages = log.get("pages")
    require(isinstance(pages, list) and pages and all(type(p) is int and p > 0 for p in pages), "页序不完整")
    require(all(b == a + 1 for a, b in zip(pages, pages[1:])), "页序不连续")
    read = log.get("read_pages")
    require(read == pages and all(type(x) is int for x in read), "复读页序与交付范围不符")
    if path.suffix.lower() == ".pdf":
        import fitz
        with fitz.open(path) as doc:
            require(pages[-1] <= len(doc), "页序超出文件")
    issues = log.get("issues")
    require(isinstance(issues, list), "缺问题清单")
    for item in issues:
        required(item, "quote risk decision reason recheck")
        require(type(item.get("page")) is int and item["page"] in pages, "问题定位错误")
        require(item["decision"] in ("fix", "keep"), "存在待核项或无效处置")
    return len(pages), len(issues)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("record", type=Path)
    ap.add_argument("file", type=Path)
    args = ap.parse_args()
    try:
        pages, issues = check(json.loads(args.record.read_text(encoding="utf-8-sig")), args.file)
    except (ValueError, OSError, ImportError, RuntimeError) as error:
        sys.exit(str(error))
    print(f"记录与文件相符，{pages} 页，{issues} 项。未代替内容审读。")
