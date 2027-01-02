#!/usr/bin/env python3
"""Locate COSP sidebar headings and nearby full terms in running text. Requires PyMuPDF."""
import argparse
import re
import sys
import fitz


def fold(text):
    return ''.join(text.split())


def blocks(page, body_font, min_pt, pad):
    spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", [])
             for s in ln["spans"] if fold(s["text"])]
    boxes = [d["rect"] for d in page.get_drawings()
             if d.get("fill") and d["rect"].height > 50 and d["rect"].width > 104]
    labels = [s for s in spans if fold(s["text"]) in ("学理", "概念")
              and 8 <= s["size"] <= 10 and s['font'].endswith('H')]
    for lab in labels:
        x, y = lab["origin"]
        r = min((b for b in boxes if b.contains((x, y))),
                key=lambda b: b.get_area(), default=None)
        kind = fold(lab["text"])
        if r is None:
            yield "缺框", kind, "请核对标签"
            continue
        title = [s for s in spans if r.contains(s['origin']) and s['origin'][0] > x
                 and abs(s['origin'][1] - y) <= 3 and s['font'] == lab['font']]
        term = fold(''.join(s['text'] for s in sorted(title, key=lambda s: s['origin'][0])))
        if not term:
            yield "缺题", kind, "请核对词头"
            continue
        if r.width > page.rect.width * 0.45:
            yield "横栏", kind, term
            continue
        nearby = [s for s in spans if s['font'].endswith(body_font)
                  and min_pt <= s['size'] <= min_pt + 0.8
                  and r.y0 - pad <= s['origin'][1] <= r.y1 + pad
                  and not any(b.contains(s['origin']) for b in boxes)]
        nearby.sort(key=lambda s: (round(s["origin"][1], 1), s["origin"][0]))
        text = fold(''.join(s['text'] for s in nearby))
        yield ("相邻" if term in text else "缺原词"), kind, term


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pdf')
    ap.add_argument('--pages', help='PDF 序位，如 2-6 或 3')
    ap.add_argument('--expect', type=int, help='工作单预计窄栏数，重复计，横栏另查')
    ap.add_argument('--min-body-pt', type=float, default=12.16)
    ap.add_argument('--body-font', default='CospS', help='正文字体名的后缀')
    ap.add_argument('--pad', type=float, default=13, help='上下各宽限多少点')
    args = ap.parse_args()
    with fitz.open(args.pdf) as doc:
        sel = args.pages or f'1-{len(doc)}'
        if not re.fullmatch(r'[0-9]+(-[0-9]+)?', sel):
            ap.error('页序格式应为 2-6 或 3')
        first, _, last = sel.partition('-')
        if not 1 <= int(first) <= int(last or first) <= len(doc):
            ap.error('PDF 序位超出范围')
        terms, manual, issues = [], 0, 0
        for i in range(int(first)-1, int(last or first)):
            page = doc[i]
            for status, kind, term in blocks(page, args.body_font, args.min_body_pt, args.pad):
                print(f'PDF {i+1}\t印页 {page.get_label() or "?"}\t{kind}\t{term}\t{status}')
                if status == "横栏":
                    manual += 1
                else:
                    terms.append(term)
                    issues += status != "相邻"
        print(f'窄栏 {len(terms)} 处，词头 {len(set(terms))} 个，异常 {issues} 处。横栏 {manual} 处另查。')
        if args.expect is not None and args.expect != len(terms):
            print(f'数量不符，预计 {args.expect} 处窄栏。', file=sys.stderr)
            return 1
        if args.expect is None and not terms:
            print('未识别出窄栏，请查字体、版式和文字层。', file=sys.stderr)
            return 1
        return int(issues > 0)


if __name__ == '__main__':
    sys.exit(main())
