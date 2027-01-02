#!/usr/bin/env python3
"""Independently verify a Chinese-primer review and optionally its PDF text layer."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

from apply_changes import (
    CONTROL_RE,
    ReviewError,
    anchors,
    apply_changes,
    available_anchors,
    headings,
    internal_link_targets,
    load_changes,
    read_utf8,
    sha256_bytes,
    sha256_text,
)

PROHIBITED_LINE_START_RE = re.compile(r"^[，；：？！》”’】）]")


def canonical(text: str) -> str:
    return re.sub(r"\s+", "", text)


def visible_markdown_line(line: str) -> str:
    value = line.strip()
    value = re.sub(r"^#{1,6}\s+", "", value)
    value = re.sub(r"^>\s?", "", value)
    value = re.sub(r"^[-+*]\s+", "", value)
    value = re.sub(r"^\d+[.)]\s+", "", value)
    value = re.sub(r"!\[([^]]*)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", value)
    value = value.replace("**", "").replace("__", "")
    value = re.sub(r"\{#[^}]+\}\s*$", "", value)
    return value.strip()


def pdf_content_lines(markdown: str) -> list[str]:
    result: list[str] = []
    for raw in markdown.splitlines():
        line = raw.strip()
        if not line or line in {"---", "***", "___"}:
            continue
        if re.fullmatch(r"<a\s+(?:id|name)=[\"'][^\"']+[\"'][^>]*>\s*</a>", line, re.I):
            continue
        if line.startswith("<") and line.endswith(">"):
            continue
        if re.fullmatch(r"[|:\-\s]+", line):
            continue
        visible = visible_markdown_line(line)
        if canonical(visible):
            result.append(line)
    return result


def indirect_id(value: Any) -> int | None:
    return getattr(value, "idnum", None)


def check_pdf(
    pdf_path: Path,
    review: str,
    strip_patterns: list[str],
) -> dict[str, Any]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise ReviewError("检查 PDF 需要 pypdf；请在具备该依赖的环境中运行。") from exc

    reader = PdfReader(str(pdf_path))
    raw_pages = [page.extract_text() or "" for page in reader.pages]
    pages = raw_pages
    for pattern in strip_patterns:
        pages = [re.sub(pattern, "", text, flags=re.MULTILINE) for text in pages]
    pdf_text = "\n".join(pages)
    pdf_canonical = canonical(pdf_text)

    missing_lines = []
    for line in pdf_content_lines(review):
        visible = visible_markdown_line(line)
        if canonical(visible) not in pdf_canonical:
            missing_lines.append(line)

    prohibited_starts = []
    for page_number, text in enumerate(pages, 1):
        for line in text.splitlines():
            if PROHIBITED_LINE_START_RE.match(line.strip()):
                prohibited_starts.append({"page": page_number, "line": line})

    page_references = {
        page.indirect_reference.idnum: index + 1
        for index, page in enumerate(reader.pages)
        if page.indirect_reference is not None
    }
    internal_links = 0
    resolved_links = 0
    unresolved_links = []
    for page_number, page in enumerate(reader.pages, 1):
        for reference in page.get("/Annots", []):
            annotation = reference.get_object()
            if annotation.get("/Subtype") != "/Link":
                continue
            destination = annotation.get("/Dest")
            action = annotation.get("/A")
            if destination is None and action and action.get("/S") == "/GoTo":
                destination = action.get("/D")
            if destination is None:
                continue
            internal_links += 1
            resolved = False
            if isinstance(destination, (list, tuple)) and destination:
                target_id = indirect_id(destination[0])
                resolved = target_id in page_references
            elif isinstance(destination, str):
                resolved = destination in reader.named_destinations
            if resolved:
                resolved_links += 1
            else:
                unresolved_links.append(
                    {"page": page_number, "destination": repr(destination)}
                )

    return {
        "path": str(pdf_path),
        "pages": len(reader.pages),
        "blank_pages": [
            index + 1 for index, text in enumerate(pages) if not canonical(text)
        ],
        "source_content_lines_expected": len(pdf_content_lines(review)),
        "source_content_lines_missing": missing_lines,
        "prohibited_line_starts": prohibited_starts,
        "literal_markdown_markers": any(
            marker in pdf_text for marker in ("**", "__", "<a id=", "<a name=")
        ),
        "internal_links": internal_links,
        "internal_links_resolved": resolved_links,
        "internal_links_unresolved": unresolved_links,
        "pdf_visual_review": "required_manual",
    }


def run(args: argparse.Namespace) -> tuple[dict[str, Any], list[str]]:
    baseline_path = args.baseline.expanduser().resolve()
    review_path = args.review.expanduser().resolve()
    changes_path = args.changes.expanduser().resolve()
    if baseline_path == review_path:
        raise ReviewError("底稿与清稿是同一路径；不得覆盖底稿。")

    baseline_bytes = baseline_path.read_bytes()
    review_bytes = review_path.read_bytes()
    baseline = baseline_bytes.decode("utf-8")
    review = review_bytes.decode("utf-8")
    changes = load_changes(baseline, changes_path)
    expected = apply_changes(baseline, changes)

    errors: list[str] = []
    reconstruction_matches = review == expected
    if not reconstruction_matches:
        mismatch = next(
            (
                index
                for index, (left, right) in enumerate(zip(expected, review))
                if left != right
            ),
            min(len(expected), len(review)),
        )
        errors.append(
            "清稿不能由底稿与台账精确重建；首个字符差异位置为 "
            f"{mismatch}，底稿重建长度 {len(expected)}，清稿长度 {len(review)}。"
        )

    anchor_sequence_intact = anchors(baseline) == anchors(review)
    heading_sequence_intact = headings(baseline) == headings(review)
    if not anchor_sequence_intact:
        errors.append("HTML 锚点或其顺序发生变化。")
    if not heading_sequence_intact:
        errors.append("Markdown 标题或其顺序发生变化。")

    missing_targets = sorted(
        set(internal_link_targets(review)) - available_anchors(review)
    )
    if missing_targets:
        errors.append(f"内部链接缺少目标：{missing_targets}")

    introduced_controls = sorted(
        set(CONTROL_RE.findall(review)) - set(CONTROL_RE.findall(baseline))
    )
    if introduced_controls:
        errors.append(
            "清稿引入了控制字符："
            + ", ".join(f"U+{ord(char):04X}" for char in introduced_controls)
        )

    def suspicious_chars(text: str) -> set[str]:
        return {
            char
            for char in text
            if 0x2E80 <= ord(char) <= 0x2FDF or 0xF900 <= ord(char) <= 0xFAFF
        }

    introduced_suspects = sorted(suspicious_chars(review) - suspicious_chars(baseline))
    if introduced_suspects:
        errors.append(
            "清稿引入了底稿没有的部首或兼容字："
            + ", ".join(f"U+{ord(char):04X} {char}" for char in introduced_suspects)
        )

    qa: dict[str, Any] = {
        "status": "passed",
        "baseline": str(baseline_path),
        "review": str(review_path),
        "changes": str(changes_path),
        "baseline_sha256": sha256_bytes(baseline_bytes),
        "review_sha256": sha256_bytes(review_bytes),
        "review_text_sha256": sha256_text(review),
        "change_count": len(changes),
        "reconstruction_matches": reconstruction_matches,
        "source_anchor_count": len(anchors(baseline)),
        "review_anchor_count": len(anchors(review)),
        "anchor_sequence_intact": anchor_sequence_intact,
        "heading_sequence_intact": heading_sequence_intact,
        "internal_links_checked": len(internal_link_targets(review)),
        "internal_link_targets_missing": missing_targets,
        "introduced_control_characters": [
            f"U+{ord(char):04X}" for char in introduced_controls
        ],
        "introduced_radical_or_compatibility_characters": [
            f"U+{ord(char):04X}" for char in introduced_suspects
        ],
        "editorial_quality": "requires_human_review",
        "fact_check": "not_performed_by_script",
        "pdf_visual_review": "required_manual" if args.pdf else "not_checked",
    }

    if args.pdf:
        qa["pdf"] = check_pdf(
            args.pdf.expanduser().resolve(), review, args.pdf_strip_regex
        )
        pdf = qa["pdf"]
        if pdf["blank_pages"]:
            errors.append(f"PDF 存在无文字层页面，须确认是否为意外空白页：{pdf['blank_pages']}")
        if pdf["source_content_lines_missing"]:
            errors.append(
                f"PDF 缺少 {len(pdf['source_content_lines_missing'])} 个 Markdown 内容行。"
            )
        if pdf["prohibited_line_starts"]:
            errors.append(
                f"PDF 有 {len(pdf['prohibited_line_starts'])} 处行首禁区标点。"
            )
        if pdf["literal_markdown_markers"]:
            errors.append("PDF 文字层出现裸露 Markdown 或锚点标记。")
        if pdf["internal_links_unresolved"]:
            errors.append(
                f"PDF 有 {len(pdf['internal_links_unresolved'])} 个内部链接无法解析。"
            )
    else:
        qa["pdf"] = {"status": "not_checked", "pdf_visual_review": "not_checked"}

    qa["errors"] = errors
    qa["status"] = "failed" if errors else "passed"
    return qa, errors


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="独立复核清洁稿能否由底稿与台账重建，可选检查 PDF 文字层。"
    )
    parser.add_argument("--baseline", required=True, type=Path, help="唯一 Markdown 底稿")
    parser.add_argument("--review", required=True, type=Path, help="生成的清洁稿")
    parser.add_argument("--changes", required=True, type=Path, help="修改台账 JSON")
    parser.add_argument("--pdf", type=Path, help="可选的评审 PDF")
    parser.add_argument("--output", required=True, type=Path, help="QA JSON 输出路径")
    parser.add_argument(
        "--pdf-strip-regex",
        action="append",
        default=[],
        help="校验前从每页 PDF 文字中排除的页眉页脚正则，可重复传入",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        qa, errors = run(args)
        output = args.output.expanduser().resolve()
        protected = {
            args.baseline.expanduser().resolve(),
            args.review.expanduser().resolve(),
            args.changes.expanduser().resolve(),
        }
        if output in protected:
            raise ReviewError("QA 输出不得覆盖底稿、清稿或修改台账。")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(
            (json.dumps(qa, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        )
        print(json.dumps(qa, ensure_ascii=False, indent=2))
        if errors:
            return 1
        return 0
    except (ReviewError, OSError, UnicodeError, json.JSONDecodeError, re.error) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
