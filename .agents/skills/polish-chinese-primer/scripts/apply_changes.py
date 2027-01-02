#!/usr/bin/env python3
"""Apply an auditable Chinese-primer change ledger without touching the baseline."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

KIND_LABELS = {
    "carryover": "章前承接",
    "prose": "正文精修",
    "navigation": "索引导航",
    "format": "格式修复",
}
ANCHOR_RE = re.compile(
    r"<a\s+(?:id|name)=[\"']([^\"']+)[\"'][^>]*>\s*</a>", re.IGNORECASE
)
HEADING_RE = re.compile(r"^#{1,6}[ \t]+.+$", re.MULTILINE)
INTERNAL_LINK_RE = re.compile(r"\]\(#([^\s)]+)(?:\s+[\"'][^)]*[\"'])?\)")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")
REQUIRED_FIELDS = {"id", "kind", "chapter", "page", "before", "after", "reason"}


class ReviewError(RuntimeError):
    """A review contract cannot be fulfilled safely."""


def read_utf8(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def anchors(text: str) -> list[str]:
    return ANCHOR_RE.findall(text)


def headings(text: str) -> list[str]:
    return HEADING_RE.findall(text)


def load_changes(source: str, path: Path) -> list[dict[str, Any]]:
    raw = json.loads(read_utf8(path))
    if not isinstance(raw, list):
        raise ReviewError("changes.json 顶层必须是数组。")

    changes: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for index, item in enumerate(raw, 1):
        if not isinstance(item, dict):
            raise ReviewError(f"第 {index} 项不是 JSON 对象。")
        missing = REQUIRED_FIELDS - set(item)
        if missing:
            raise ReviewError(f"第 {index} 项缺少字段：{sorted(missing)}")
        if set(item) - REQUIRED_FIELDS:
            raise ReviewError(
                f"第 {index} 项含未定义字段：{sorted(set(item) - REQUIRED_FIELDS)}"
            )
        change_id = item["id"]
        if not isinstance(change_id, str) or not change_id.strip():
            raise ReviewError(f"第 {index} 项 id 必须是非空字符串。")
        if change_id in seen_ids:
            raise ReviewError(f"修改编号重复：{change_id}")
        seen_ids.add(change_id)
        if item["kind"] not in KIND_LABELS:
            raise ReviewError(
                f"{change_id}：kind 必须是 {sorted(KIND_LABELS)} 之一。"
            )
        for field in ("chapter", "before", "after", "reason"):
            if not isinstance(item[field], str):
                raise ReviewError(f"{change_id}：{field} 必须是字符串。")
        if not item["chapter"].strip() or not item["reason"].strip():
            raise ReviewError(f"{change_id}：chapter 和 reason 不得为空。")
        if not isinstance(item["page"], (str, int)) or isinstance(item["page"], bool):
            raise ReviewError(f"{change_id}：page 必须是字符串或整数。")
        if not str(item["page"]).strip():
            raise ReviewError(f"{change_id}：page 不得为空。")
        if not item["before"]:
            raise ReviewError(f"{change_id}：before 不得为空。")
        if item["before"] == item["after"]:
            raise ReviewError(f"{change_id}：before 与 after 相同，是无效修改。")
        count = source.count(item["before"])
        if count != 1:
            raise ReviewError(
                f"{change_id}：原文应在底稿中恰好命中一次，实际为 {count} 次。"
            )
        changes.append(item)
    return changes


def apply_changes_with_positions(
    source: str, changes: list[dict[str, Any]]
) -> tuple[str, dict[str, tuple[int, int]]]:
    """Apply edits and retain each edit's final span for contextual review."""
    text = source
    positions: dict[str, tuple[int, int]] = {}
    for item in changes:
        before = item["before"]
        after = item["after"]
        count = text.count(before)
        if count != 1:
            raise ReviewError(
                f"{item['id']}：应用前序修改后，目标命中 {count} 次；请消除重叠修改。"
            )
        position = text.index(before)
        before_end = position + len(before)
        delta = len(after) - len(before)
        for previous_id, (start, end) in list(positions.items()):
            if end <= position:
                continue
            if start >= before_end:
                positions[previous_id] = (start + delta, end + delta)
                continue
            raise ReviewError(
                f"{item['id']} 与 {previous_id} 的修改范围重叠；请合并为一项。"
            )
        positions[item["id"]] = (position, position + len(after))
        text = text[:position] + after + text[before_end:]
    return text, positions


def apply_changes(source: str, changes: list[dict[str, Any]]) -> str:
    return apply_changes_with_positions(source, changes)[0]


def internal_link_targets(text: str) -> list[str]:
    from urllib.parse import unquote

    return [unquote(target) for target in INTERNAL_LINK_RE.findall(text)]


def github_slug(heading: str) -> str:
    """Cover common Markdown heading links without pretending to parse all Markdown."""
    value = re.sub(r"<[^>]+>", "", heading)
    value = re.sub(r"^#{1,6}[ \t]+", "", value).strip().lower()
    value = re.sub(r"\{#[^}]+\}\s*$", "", value).strip()
    value = re.sub(r"!\[([^]]*)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", value)
    value = re.sub(r"[\*_`~]", "", value)
    value = "".join(
        char for char in value if char.isalnum() or char in " _-"
    )
    return value.replace(" ", "-")


def available_anchors(text: str) -> set[str]:
    result = set(anchors(text))
    for heading in headings(text):
        result.add(github_slug(heading))
        explicit = re.search(r"\{#([^}\s]+)\}\s*$", heading)
        if explicit:
            result.add(explicit.group(1))
    return result


def block_spans(text: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    cursor = 0
    for match in re.finditer(r"\n[ \t]*\n+", text):
        spans.append((cursor, match.start()))
        cursor = match.end()
    spans.append((cursor, len(text)))
    return spans


def changed_context_at(text: str, position: int, end_position: int, radius: int = 2) -> str:
    spans = block_spans(text)
    start_index = next(
        (i for i, (start, end) in enumerate(spans) if start <= position <= end),
        len(spans) - 1,
    )
    end_index = next(
        (
            i
            for i, (start, end) in enumerate(spans)
            if start < end_position <= end
        ),
        start_index,
    )
    context_start = spans[max(0, start_index - radius)][0]
    context_end = spans[min(len(spans) - 1, end_index + radius)][1]
    return text[context_start:context_end]


def build_change_report(
    source_path: Path, source_hash: str, changes: list[dict[str, Any]]
) -> str:
    counts = Counter(item["kind"] for item in changes)
    lines = [
        "# 中文通识稿精修｜逐项修改对照",
        "",
        f"底稿：`{source_path}`",
        "",
        f"底稿 SHA-256：`{source_hash}`",
        "",
        f"共 {len(changes)} 项。"
        + "　".join(
            f"{label} {counts[kind]} 项" for kind, label in KIND_LABELS.items()
        ),
        "",
        "修改数量不代表工作质量；零修改章节表示经复核后保留原文。",
        "",
    ]
    for item in changes:
        lines.extend(
            [
                f"## {item['id']}｜{item['chapter']}｜原第 {item['page']} 页｜{KIND_LABELS[item['kind']]}",
                "",
                "**原文**",
                "",
                item["before"],
                "",
                "**改文**",
                "",
                item["after"] if item["after"] else "（删除上述原文）",
                "",
                f"**理由**：{item['reason']}",
                "",
                "评审意见：□ 保留　□ 撤回　□ 再改　　备注：________________",
                "",
                "---",
                "",
            ]
        )
    return "\n".join(lines)


def build_context_report(
    source: str, changes: list[dict[str, Any]]
) -> str:
    review, positions = apply_changes_with_positions(source, changes)
    lines = [
        "# 改段上下文复核",
        "",
        "每项列出最终清稿中的目标段及其前后各至多两个文本块。块边界按空行识别。",
        "",
    ]
    for item in changes:
        start, end = positions[item["id"]]
        lines.extend(
            [
                f"## {item['id']}｜{item['chapter']}｜原第 {item['page']} 页",
                "",
                changed_context_at(review, start, end),
                "",
                "---",
                "",
            ]
        )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    source_path = args.source.expanduser().resolve()
    changes_path = args.changes.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()
    source_bytes = source_path.read_bytes()
    source_hash = sha256_bytes(source_bytes)
    if args.expected_sha256 and source_hash != args.expected_sha256.lower():
        raise ReviewError(
            "底稿 SHA-256 不符："
            f"预期 {args.expected_sha256.lower()}，实际 {source_hash}。"
        )
    source = source_bytes.decode("utf-8")
    changes = load_changes(source, changes_path)
    review = apply_changes(source, changes)

    if anchors(source) != anchors(review):
        raise ReviewError("修改改变了 HTML 锚点或其顺序；请改用专门的结构修订流程。")
    if headings(source) != headings(review):
        raise ReviewError("修改改变了 Markdown 标题或其顺序；本轮不予自动应用。")
    missing_targets = sorted(
        set(internal_link_targets(review)) - available_anchors(review)
    )
    if missing_targets:
        raise ReviewError(f"内部链接缺少目标：{missing_targets}")
    introduced_controls = sorted(
        set(CONTROL_RE.findall(review)) - set(CONTROL_RE.findall(source))
    )
    if introduced_controls:
        codes = [f"U+{ord(char):04X}" for char in introduced_controls]
        raise ReviewError(f"修改引入了控制字符：{codes}")

    output_paths = {
        "review.md": output_dir / "review.md",
        "changes.md": output_dir / "changes.md",
        "context-review.md": output_dir / "context-review.md",
        "applied-changes.json": output_dir / "applied-changes.json",
        "qa.json": output_dir / "qa.json",
    }
    protected = {source_path, changes_path}
    collisions = [
        str(path) for path in output_paths.values() if path.resolve() in protected
    ]
    if collisions:
        raise ReviewError(f"输出会覆盖底稿或修改台账：{collisions}")

    counts = Counter(item["kind"] for item in changes)
    qa = {
        "status": "passed",
        "baseline": str(source_path),
        "source_sha256": source_hash,
        "review_sha256": sha256_text(review),
        "source_unchanged_by_script": True,
        "change_count": len(changes),
        "kind_counts": {kind: counts[kind] for kind in KIND_LABELS},
        "source_anchor_count": len(anchors(source)),
        "review_anchor_count": len(anchors(review)),
        "anchor_sequence_intact": anchors(source) == anchors(review),
        "heading_sequence_intact": headings(source) == headings(review),
        "internal_links_checked": len(internal_link_targets(review)),
        "internal_link_targets_missing": missing_targets,
        "introduced_control_characters": introduced_controls,
        "baseline_control_characters_remaining": sorted(
            {f"U+{ord(char):04X}" for char in CONTROL_RE.findall(review)}
        ),
        "editorial_quality": "requires_human_review",
        "fact_check": "not_performed_by_script",
        "pdf_visual_review": "not_checked",
    }

    output_dir.mkdir(parents=True, exist_ok=True)
    output_paths["review.md"].write_bytes(review.encode("utf-8"))
    output_paths["changes.md"].write_bytes(
        build_change_report(source_path, source_hash, changes).encode("utf-8")
    )
    output_paths["context-review.md"].write_bytes(
        build_context_report(source, changes).encode("utf-8")
    )
    output_paths["applied-changes.json"].write_bytes(
        (json.dumps(changes, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    output_paths["qa.json"].write_bytes(
        (json.dumps(qa, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    )
    return qa


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="按唯一命中的修改台账生成独立清洁稿、逐项对照和 QA。"
    )
    parser.add_argument("--source", required=True, type=Path, help="唯一 Markdown 底稿")
    parser.add_argument("--changes", required=True, type=Path, help="修改台账 JSON")
    parser.add_argument("--output-dir", required=True, type=Path, help="新的输出目录")
    parser.add_argument("--expected-sha256", help="底稿文件字节的预期 SHA-256")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    try:
        qa = run(parse_args(argv))
    except (ReviewError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    print(json.dumps(qa, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
