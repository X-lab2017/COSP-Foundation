"""转录 240 页讲读版专家终审原开本。使用 Python 3.11 和 PyMuPDF 1.26.6。
运行 python extract.py 打印本.pdf [full.md]。本工具只读给定 PDF 的文字和链接。
"""
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path
import argparse
import re

import fitz


@dataclass
class Span:
    text: str
    x: float
    y: float
    size: float
    bold: bool
    serif: bool
    color: int


def spans(page, folio):
    data = page.get_text('dict', flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)
    items = [Span(s['text'].replace('\xa0', ' ').strip(), *s['origin'], s['size'],
                  s['font'].endswith('Bold'), 'Serif' in s['font'], s['color'])
             for b in data['blocks'] for line in b['lines'] for s in line['spans']
             if s['text'].strip()]
    if folio > 0:
        footer = [s.text for s in items if s.y > 700]
        assert footer[-1] == str(folio) and len(footer) <= 2
        if len(footer) == 2:
            assert re.fullmatch(r'第.+讲', footer[0])
        items = [s for s in items if s.y <= 700]
    return items


def rows(items):
    result = []
    for s in items:
        if not result or abs(s.y - result[-1][0].y) > .9:
            result.append([])
        result[-1].append(s)
    return result


def join(a, b):
    # 换行时排版程序丢弃了行头空格。英文单词、数字和相邻标点另行处理。
    if (a and b and re.search(r"[A-Za-z0-9%.,:?!)]$", a)
            and re.match(r"[A-Za-z0-9(]", b)):
        return a + " " + b
    return a + b


def texts(row):
    return [s.text for s in row]


def table(records):
    sep = '| ' + ' | '.join('---' for _ in records[0]) + ' |'
    lines = ['| ' + ' | '.join(row) + ' |' for row in records]
    return '\n'.join([lines[0], sep, *lines[1:]])


def pg(s):
    return f'[{s}](#p{s.split("—")[0]})'


def ref_pages(s):
    return '、'.join(pg(q) for q in s.split('、'))


def index(items):
    output = []
    for row in rows(items):
        t = texts(row)
        if len(t) == 2 and not t[1].isdigit():
            output.append('### ' + '　'.join(t))
        elif len(t) == 2:
            output.append(f'**{t[0]}**　{pg(t[1])}')
        else:
            assert len(t) == 3 and t[0] in ('概念', '学理')
            output.append(f'- {t[0]}　{t[1]}　{ref_pages(t[2])}')
    return output


def bibliography(items, page):
    output = []
    urls = [v for v in page.get_links() if 'uri' in v]
    for row in rows(items):
        t = texts(row)
        if t[0] == '参考文献':
            output.append('### ' + '　'.join(t))
        elif t[0].isdigit() and not row[0].serif:
            assert len(row) == 2
            x, y = row[1].x + 1, row[1].y
            matches = [v['uri'] for v in urls if (x,y) in v['from']]
            assert len(matches) <= 1
            numbers = [v['uri'] for v in urls if v['from'].x1 < x and v['from'].y0 <= y <= v['from'].y1]
            assert len(numbers)<=1
            address = numbers or matches
            num = f'[{t[0]}](<{address[0]}>)' if address else t[0]
            title = t[1]
            if numbers and numbers!=matches:
                title = f'[{title}](<{matches[0]}>)'
            output.append(f'**{num}**　{title}')
        elif row[0].bold:
            output.append('#### ' + '　'.join(t))
        else:
            line = ' '.join(t)
            if line.startswith('第 84—85 页图 4-10c'):
                links = sorted([v for v in urls if v['from'].y0 <= row[0].y <= v['from'].y1],
                               key=lambda v:v['from'].x0)
                left, right = line.split('，')
                line = f"[{left}](<{links[0]['uri']}>)，[{right}](<{links[1]['uri']}>)"
            output[-1] = join(output[-1], line)
    assert set(re.findall(r'\]\(<([^>]+)>\)', '\n'.join(output)))=={v['uri'] for v in urls}
    return output


def sidebars(items):
    body, notes = [], []
    j = 0
    while j < len(items):
        s = items[j]
        if s.text not in ('概念', '学理') or s.color not in (0x466e91,0xa55935):
            body.append(s)
            j += 1
            continue
        name = items[j+1].text
        j += 2
        desc = ''
        while j < len(items) and abs(items[j].size-9.65) < .01 and abs(items[j].x-s.x) < .5:
            desc = join(desc,items[j].text)
            j += 1
        assert desc, name
        notes.append((s.y, f'> **{s.text}　{name}**\n>\n> {desc}'))
    return body, notes


def chart144(items):
    # 两层图版在 PDF 中先后绘制。先按图表读取合计，再按领域还原项目清单。
    def subset(left, right):
        return [s for s in items if left <= s.y < right]
    bars = subset(160, 250)
    assert len(bars) == 26
    summary = [bars[i+1].text + bars[i+2].text + ' ' + bars[i].text for i in range(0,24,3)]
    summary.append(bars[25].text+' '+bars[24].text)
    out = ['　'.join(summary), '　'.join(texts(subset(250,270)))]
    labels = [s for s in subset(270,540) if s.x < 115]
    names = [replace(s) for s in subset(270,540) if s.x >= 115 and not s.text.isdigit() and s.text != '量子计算']
    groups = [labels[i:i+3] for i in range(0,len(labels),3)]
    marks = [s for s in subset(270,540) if s.x >= 115 and s.text.isdigit() and s.size < 5]
    for s in marks:
        name = max((t for t in names if t.x < s.x and 9 < t.y - s.y < 15),key=lambda t:t.x)
        name.text += ' '+s.text
    for g in sorted(groups,key=lambda g:g[0].y):
        count = int(g[2].text)
        line = '　'.join(texts(names[:count]))
        out.append('**'+g[0].text+g[1].text+'　'+g[2].text+'**　'+line)
        names = names[count:]
    # 量子计算同安全与可信软件在同一横排。
    last = [s for s in subset(525,528) if s.x >= 345]
    assert len(names) == int(last[1].text)
    out.append('**'+'　'.join(texts(last))+'**　'+'　'.join(texts(names)))
    return out


def chart162(items):
    pairs = items[7:]
    out = ['　'.join(texts(items[:7]))]
    for i in range(0,len(pairs),2):
        name, desc = pairs[i:i+2]
        if name.x < 120:
            out.append('**'+name.text+'　'+desc.text+'**')
        else:
            out.append('- '+name.text+'　'+desc.text)
    return out


def render(items, n):
    out = []
    # 少数图版的题注和修订文字在正文之后单独绘制，按实际纵坐标插回。
    late_rows = {76:4,77:1,82:2,118:1,119:1,134:4,190:1,191:2,206:2,212:1}.get(n,0)
    if late_rows:
        items, additions = items[:-late_rows], items[-late_rows:]
        for item in additions:
            offset = next((i for i,s in enumerate(items) if s.y > item.y),len(items))
            items.insert(offset,item)
    rr = rows(items)
    k = 0
    prev = None
    margin = 56.126 if n % 2 else 48.983
    while k < len(rr):
        row = rr[k]
        k += 1
        t = texts(row)
        s = row[0]
        whole = '　'.join(t)
        last, prev = prev, None
        if n in (6,7) and len(t) > 1:
            title = '　'.join(t[:-1])
            label = title if title.startswith('第') and '讲' in t[0] else '**'+title+'**'
            out.append(f'- {label}　{pg(t[-1])}')
        elif n == 9 and len(t) == 3:
            out.append(f'- {t[0]}　{t[1]}　{pg(t[-1])}')
        elif n in (9,238) and len(t) == 6:
            out.append('　'.join(t[i]+' '+pg(t[i+1]) for i in (0,2,4)))
        elif re.fullmatch('第.+章',t[0]) and n in (10,81,143):
            desc, target = rr[k:k+2]
            out.append(f'**{whole}**　{pg(target[0].text)}\n\n{desc[0].text}')
            k += 2
        elif len(t) >= 2 and t[-1].isdigit() and (t[0]=='本章结论' or re.fullmatch('第.+讲',t[0])):
            out.append('- '+'　'.join(t[:-1])+'　'+pg(t[-1]))
        elif n == 18 and len(t) == 3 and t[0].isdigit():
            out.append('**'+t[0]+'　'+t[1]+'**　'+join(t[2],rr[k][0].text))
            k += 1
        elif n in (30,79,165,183,190,193,215) and t[0] in (
                '排名','观察对象','参与者','仓库名称','工作由谁承担','城市','传送办法','届次','高校'):
            rec = [t]
            while k < len(rr) and 0 < rr[k][0].y-rr[k-1][0].y < 36:
                fields = texts(rr[k])
                if t[0]=='高校' and len(fields)==5:
                    fields = [fields[0]+' '+fields[1], *fields[2:]]
                if len(fields)!=len(t):
                    break
                rec.append(fields)
                k += 1
            out.append(table(rec))
        elif n==225 and s.size>12 and 390<s.y<405:
            out.append('> **'+whole+rr[k][0].text+'**')
            k += 1
        elif n == 176 and len(t)==2 and 400<s.y<580:
            out.append('**'+t[0]+'**　'+join(t[1],rr[k][0].text))
            k += 1
        elif s.bold and s.size>=12 and re.match(r'^(约 )?[0-9]',whole):
            out.append('**'+whole+'**')
        elif s.bold and s.size >= 14:
            out.append('### '+whole)
        elif s.bold and (not s.serif or s.size >= 12) and s.size >= 11.99:
            out.append('#### '+whole)
        elif all(z.serif for z in row) and max(z.size for z in row) >= 8.2 and (
                len(t) == 1 or (n==47 and s.y>=535) or (n in (56,191,194,218) and abs(row[1].size-s.size)<.1)):
            line = ''.join(t)
            near = [margin,margin+131] if n%2==0 else [margin]
            indent = any(abs(s.x-x-2*s.size) < .6 for x in near)
            if last and 0 < s.y-last.y < 2.02*s.size and (abs(s.size-last.size) < .12 or (n in (76,119) and abs(s.size-last.size) < .4)) and not (indent and n!=77) and (
                    any(abs(s.x-x)<.6 for x in near) or
                    abs(last.x-s.x-2*s.size)<.85 or abs(s.x-last.x)<.5):
                out[-1] = join(out[-1],line)
            else:
                out.append(line)
            prev = s
        elif s.bold and s.size >= 10.3 and len(t) == 1:
            out.append('**'+whole+'**')
        else:
            out.append(whole)
    return out


def render_page(page, n, all_items):
    if n == -1:
        title, english, sub, stage, date = texts(all_items)
        return [f'# {title}',english, f'**{sub}**',stage+'　'+date]
    if n == 0:
        return ['> '+'  \n> '.join(texts(all_items))]
    if 226 <= n <= 234:
        return bibliography(all_items, page)
    if 235 <= n <= 237:
        return index(all_items)
    if n in (144,162):
        end = 545 if n==144 else 530
        lo = [s for s in all_items if s.y < 160]
        chart = [s for s in all_items if 160 <= s.y < end]
        hi = sorted([s for s in all_items if s.y>=end],key=lambda s:s.y)
        return render(lo,n)+(chart144 if n==144 else chart162)(chart)+render(hi,n)
    body, notes = sidebars(all_items)
    blocks = []
    for y, note in notes:
        split = next(i for i,s in enumerate(body) if s.y>=y-7.1)
        # 先读完边栏锚定的本段，再在段后列出注释。
        margin = 56.126 if n%2 else 48.983
        split += 1
        while split < len(body) and body[split].serif and (
                abs(body[split].x-margin)<1 or abs(body[split].x-margin-131)<1):
            split += 1
        blocks += render(body[:split],n)
        blocks.append(note)
        body = body[split:]
    return blocks+render(body,n)


def check(blocks, items, n):
    # 比较每页非空白字符及其次数，不以顺序相同为前提。图例与边栏按阅读顺序移位。
    normalized = lambda s: Counter(re.sub(r'\s+', '', s))
    raw = normalized(''.join(texts(items)))
    clean = re.sub(r'\[([^\]]+)\]\((?:#p\d+|<[^>]+>)\)',r'\1','\n'.join(blocks))
    clean = re.sub(r'^#{1,4} |^> ?|^- |^\|[ |\-]+\|$|\*\*|\|', '',clean,flags=re.M)
    result = normalized(clean)
    assert result==raw, (n,raw-result,result-raw)
    return len(list(raw.elements()))


def extract(file):
    doc = fitz.open(file)
    assert len(doc)==240 and abs(doc[0].rect.width-524.409)<.1
    chunks = []
    count = 0
    for n,page in enumerate(doc,-1):
        items = spans(page,n)
        blocks = render_page(page,n,items)
        count += check(blocks,items,n)
        name = {-1:'cover',0:'title'}.get(n,f'p{n}')
        prefix = f'<a id="{name}"></a>\n\n'
        if n > 0:
            prefix += f'**第 {n} 页**\n\n'
        if n == -1:
            blocks.append('按专家终审打印本的印刷页码转录，边栏随所在段落列出。图表仅收录可提取的文字，图形、图例位置及统计关系请对照 PDF 原页。')
            blocks.append('[前言](#p1)　[目录](#p6)　[九章对读](#p9)　[第一篇](#p10)　[第二篇](#p81)　[第三篇](#p143)　[再论开源](#p219)　[结语](#p225)　[参考文献](#p226)　[概念与学理](#p235)　[循题查阅](#p238)')
        body = '\n\n'.join(blocks)
        body = re.sub('(?m)^([+] )',r'\\\1',body)
        chunks.append(prefix+body)
    content = '\n\n---\n\n'.join(chunks)+'\n'
    notes = len(re.findall(r'^> \*\*(?:概念|学理)　',content,re.M))
    refs = re.findall(r'^\*\*\[?(\d+)\]?(?:\(<[^>]+>\))?\*\*　',content[content.index('<a id="p226"'):],re.M)
    assert notes==113 and list(map(int,refs))==list(range(1,199)), (notes,refs)
    anchors = re.findall(r'<a id="(.*?)">',content)
    for kind,total in [('篇',3),('章',9),('讲',27)]:
        assert len(re.findall(r'^### 第[一二三四五六七八九十]+'+kind+'　',content,re.M)) == total
    assert anchors==['cover','title']+[f'p{i}' for i in range(1,239)]
    targets = re.findall(r'\]\(#(p\d+)\)',content)
    assert set(targets) <= set(anchors)
    print(f'页锚点 {len(anchors)}，边栏 {notes}，文献 {len(refs)}，内部跳转 {len(targets)}')
    print(f'逐页核对非空白字符及次数通过，共 {count} 个，不含页脚和 Markdown 格式')
    return content


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf',type=Path)
    parser.add_argument('md',type=Path,nargs='?',default=Path('full.md'))
    opts = parser.parse_args()
    opts.md.write_text(extract(opts.pdf),encoding='utf-8')
