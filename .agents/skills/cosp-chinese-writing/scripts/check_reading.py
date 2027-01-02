"""Check page boundaries, protected wording, and selected explanation order."""
import argparse, json, re
from pathlib import Path
TAG = re.compile(r"""<a\s+id=["']p([0-9]+|[ivxlcdm]+)["']\s*></a>""")

def pages(s):
    parts = TAG.split(s)
    keys = parts[1::2]
    if not keys or len(keys) != len(set(keys)):
        raise ValueError("缺少页标或有重复页标")
    return {"": parts[0], **dict(zip(keys,parts[2::2]))}

def audit(base, final, cfg):
    a,b = pages(base),pages(final)
    if list(a) != list(b):
        raise ValueError("页标或页序不一致")
    allowed = {str(n) for n in cfg["editable"]}
    if not allowed <= set(a)-{""}:
        raise ValueError("可改页不在底稿内")
    if set(cfg)-{"editable","keep","before"}:
        raise ValueError("请检查配置项名称")
    issues = []
    changed = [n for n in a if a[n]!=b[n]]
    for n in changed:
        if n not in allowed:
            issues.append("范围外改动 " + (n or "卷首"))
    keep=cfg.get("keep",[])
    seq = {}
    for item in keep:
        n,t=str(item["page"]),item["text"]
        if not t.strip() or n not in a or not a[n].count(t):
            issues.append(f"原页 {n} 未找到指定文字 {t[:20]}")
            continue
        if a[n].count(t)!=b[n].count(t):
            issues.append(f"第 {n} 页保留文字变化 {t[:20]}")
        seq.setdefault(n,set()).add(t)
    def order(s,ts):
        found=sorted((m.start(),t) for t in ts for m in re.finditer(re.escape(t), s))
        return [t for _,t in found]
    for n,ts in seq.items():
        if order(a[n],ts)!=order(b[n],ts):
            issues.append(f"第 {n} 页指定片段的顺序或数量变化")
    checks=cfg.get("before",[])
    for x in checks:
        f,t=x["first"],x["then"]
        if not f.strip() or not t.strip() or not 0 <= final.find(f) < final.find(t):
            issues.append(f"请复查先后次序或文字缺失 {f[:15]} / {t[:15]}")
    if issues:
        raise ValueError("\n".join(issues))
    return f"共 {len(a)-1} 页，改动 {len(changed)} 页，核过 {len(keep)} 个保留片段和 {len(checks)} 组顺序。"

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ["old","new","config"]:
        parser.add_argument(field)
    args=parser.parse_args()
    def read(p):
        return Path(p).read_text(encoding="utf-8-sig")
    try:
        print(audit(read(args.old),read(args.new),json.loads(read(args.config))))
    except (KeyError,ValueError,TypeError,OSError) as e:
        parser.exit(1,f"未通过核验 {e}\n")
