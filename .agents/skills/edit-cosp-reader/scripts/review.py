"""Apply independent, uniquely located sentence edits to an immutable UTF-8 source."""
from pathlib import Path
from hashlib import sha256
import sys, re, json, collections

def anchors(s):
    return list(re.finditer(r'<a\s+id=["\x27]p([^"\x27]+)["\x27]\s*>\s*</a>',s))
def digest(s):
    return sha256(s.encode('utf-8')).hexdigest()
def apply(src,changes):
    if not isinstance(changes,list): raise ValueError('changes must be an array')
    aa=anchors(src)
    ranges={a[1]:(a.end(),aa[i+1].start() if i+1<len(aa) else len(src)) for i,a in enumerate(aa)}
    if len(ranges)!=len(aa):raise ValueError('duplicate page anchor')
    if not aa:ranges={"all":(0,len(src))}
    ids=set()
    edits=[];warnings=[];stats=collections.Counter()
    patterns={'numbers':r'[0-9]+(?:[.,][0-9]+)*[%％]?', 'quotes':r'“[^”]+”|《[^》]+》','names':r'[A-Za-z][A-Za-z0-9.\-]*','links':r'\]\([^)]*\)','strength':r'可能|未必|应当|必须|必然|一定|据称|只有|才有|有望|仅限|取决于'}
    for e in changes:
        for k in ['id','page','before','after','reason']:
            if not isinstance(e.get(k),str) or not e[k].strip():raise ValueError(k+' missing')
        uid,p,a,b=e['id'],e['page'],e['before'],e['after']
        if uid in ids or a==b:raise ValueError('duplicate ID or empty edit '+uid)
        ids.add(uid)
        kind=e.get('kind','prose')
        if kind not in ['prose','title','format','guide']:raise ValueError(kind)
        stats[kind]+=1
        lo,hi=ranges[p];i=src.find(a,lo,hi)
        if i<0 or src.find(a,i+1,hi)!=-1:raise ValueError('not unique: '+uid+' '+a[:25])
        edits.append((i,i+len(a),e))
        for k,pat in patterns.items():
            left,right=(re.findall(pat,s) for s in (a,b))
            if sorted(left)!=sorted(right):warnings.append(dict(id=uid,check=k,before=left,after=right))
    ed=sorted(edits,key=lambda z:z[0]);pos=0;parts=[];log=['# 讲读润色对照','']
    for i,j,e in ed:
        if i<pos:raise ValueError('overlapping edit '+e['id'])
        parts.extend([src[pos:i],e['after']]);pos=j
        log.extend(['## '+e['id']+'　底稿 '+e['page']+'　'+e.get('kind','prose'),'','原文　'+e['before'],'','改文　'+e['after'],'','理由　'+e['reason'],''])
    out=''.join(parts)+src[pos:]
    if [a[0] for a in aa]!=[a[0] for a in anchors(out)]:raise ValueError('page anchors changed')
    if re.findall(r'^#+ ',src,re.M)!=re.findall(r'^#+ ',out,re.M):raise ValueError('heading hierarchy changed')
    return out,'\n'.join(log),dict(source=digest(src),clean=digest(out),edits=len(ed),counts=dict(stats),source_pages=len(aa),warning=warnings)
def main():
    if len(sys.argv)!=4:raise SystemExit('Usage: review.py source.md edits.json new-directory')
    f,c,folder=map(Path,sys.argv[1:])
    o,l,q=apply(f.read_bytes().decode('utf-8'),json.loads(c.read_text(encoding='utf-8')))
    folder.mkdir(parents=True,exist_ok=False)
    for file,data in [('clean.md',o),('changes.md',l),('qa.json',json.dumps(q,ensure_ascii=False,indent=2))]:
        (folder/file).write_bytes(data.encode('utf-8'))
    print('Edits:',q['edits'],'Flags for manual review:',len(q['warning']))
if __name__=='__main__':main()
