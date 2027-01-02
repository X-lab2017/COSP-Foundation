"""Read-only spot checks for a Chinese book's PDF link destinations."""
import argparse
import json
import sys
from pathlib import Path
import fitz


def compact(t):
    return ''.join(t.split())


def inspect(book, row, labels):
    page = book[labels[str(row['from'])]]
    if 'point' in row:
        point = fitz.Point(*row['point'])
    else:
        boxes = page.search_for(row['label'])
        if len(boxes) != 1:
            raise ValueError(f'查到 {len(boxes)} 处，请指定 point')
        point = (boxes[0].tl + boxes[0].br) / 2
    hits = [a for a in page.get_links() if a['from'].contains(point)]
    if len(hits) != 1 or hits[0]['kind'] != fitz.LINK_GOTO:
        raise ValueError(f'点击命中 {len(hits)} 处，须有唯一内链')
    ix = hits[0]['page']
    if ix < 0 or ix >= len(book):
        raise ValueError('无效目标页')
    dest = book[ix]
    if ix != labels[str(row['to'])]:
        raise ValueError(f"期望 {row['to']}，跳到 {dest.get_label()}")
    title = compact(row['title'])
    if not title or title not in compact(dest.get_text()):
        raise ValueError('落点文字不符')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pdf')
    ap.add_argument('targets')
    args = ap.parse_args()
    text = sys.stdin.read() if args.targets == '-' else Path(args.targets).read_text(encoding='utf-8')
    rows = json.loads(text)
    if not isinstance(rows, list) or not rows:
        ap.error('目标表须为非空数组')
    failures = 0
    with fitz.open(args.pdf) as book:
        labels = {p.get_label(): p.number for p in book}
        if len(labels) != len(book) or '' in labels:
            ap.error('请先核实页签均已设置且唯一')
        for i, row in enumerate(rows, 1):
            try:
                inspect(book, row, labels)
            except (KeyError, ValueError, TypeError, IndexError) as error:
                print(f'第 {i} 项未通过，{error}')
                failures += 1
    print(f'共 {len(rows)} 项，未通过 {failures} 项')
    return int(bool(failures))


if __name__ == '__main__':
    sys.exit(main())
