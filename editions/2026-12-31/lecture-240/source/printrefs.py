"""Typeset the nine thematic sections. IDs are stable, not print sequence numbers."""
import json
from pathlib import Path
from backmatter import M, accent, navy, ink, muted, wrap, wide, uri

bibliography=json.loads(Path('deep/bibliography.json').read_text(encoding='utf-8'))
BOOK=[(topic['title'],[(group['title'],[entry['id'] for entry in group['entries']])
       for group in topic['groups']]) for topic in bibliography]
def records():
    result={entry['id']:(entry['title'],entry['urls'])
            for topic in bibliography for group in topic['groups'] for entry in group['entries']}
    assert len(result)==sum(len(keys) for _,groups in BOOK for _,keys in groups)==198
    return result

def add_refs(new,REF,queue):
    n=0
    for i,(title,sects) in enumerate(BOOK):
        p=new('参考文献','',True)
        if not i:
            p.own('160','参考文献',1)
            REF['160']=int(p.folio)
            assert REF['160']==226
        p.own('printrefs'+str(i+1),title,2,48)
        queue.append(('printrefs',p,i,n))
        n+=sum(len(g)for _,g in sects)

# Break the longest entries at natural bibliographic divisions. Keep a
# standard number and its year together. Left alignment avoids stretched
# Roman text and excessive intercharacter spacing in a hanging indent.
BREAKS={
 8:'2026，',9:'国办发',82:'(Interoperable',55:'and What',53:'Apache HTTP',37:'Harvard',40:'Linux Foundation Research',
 42:'成为开放',64:'位列全球',76:'电力开源',81:'RVA23',56:'Survey 2025',
 92:'T/CESA',93:'T/CESA',95:'Assessment',99:'华东师范大学',100:'Two Decades',
 '16.1':'to MyRocks',60:'Advancing',58:'以内源',62:'Agentic AI',63:'Four New',
 'lens3.0':'Anthropic', 33:'第 84—85 页', 34:'第 24、', '9.0':'2024 年 11 月','2.0':'Spark:', 's1':'中国科协第十次',38:'Linux Foundation Research',
}
def linesof(k,t,z,w):
    if k in BREAKS and wide(t,z)>w+5:
        a=t.find(BREAKS[k])
        if a>0:
            return linesof(None,t[:a].rstrip(),z,w)+linesof(None,t[a:],z,w)
    return [(s,min(sp,0)) for s,_,sp in wrap(t,z,w)]

def draw_refs(p,i,n):
    a=records()
    x=p.x
    title,sects=BOOK[i]
    tx=x+27
    w=M-27
    lead=15.2
    for z in (10,9.95,9.9,9.8,9.7,9.6):
        lines={k:linesof(k,a[k][0],z,w)for _,keys in sects for k in keys}
        nb=len(lines)
        nl=sum(len(r)for r in lines.values())
        y=101
        gap=(671-y-22*len(sects)-8*(len(sects)-1)-lead*(nl-1))/(nb-1)
        if gap>=3.35:break
    assert gap>=2.85,(i,nl,gap)
    gap=min(8.5,gap)
    p.draw(x,72,'参考文献',14.5,'Hei',accent)
    p.draw(x+77,72,title,16.7,'Bold',navy)
    for j,(sub,keys) in enumerate(sects):
        if j:y+=8
        p.draw(x,y,sub,10.95,'Hei',navy)
        p.rule(x,y+6,p.xr)
        y+=22
        for k in keys:
            n+=1
            start=y
            p.draw(x+17,y,str(n),9.1,'Light',muted,'r')
            for s,sp in lines[k]:
                p.draw(tx,y,s,z,'Song',ink,sp=sp)
                y+=lead
            urls=list(dict.fromkeys(a[k][1]))
            end=y-lead+3
            if urls:
                # Related datasets and alternate scans share the same record.
                # In multi-source items the principal source stays on the title.
                if len(urls)>1:
                    uri(p,(x-1,start-z,tx-2,start+3),urls[0])
                if k==33 and len(lines[k])==2 and len(urls)==4:
                    # Title -> full report; exact figures -> dataset and chapter.
                    s,sp=lines[k][1]
                    cut=s.index('，完整版')+1
                    split=tx+wide(s[:cut],z)+sp*cut
                    uri(p,(tx,start-z,p.xr,start+3),urls[3])
                    uri(p,(tx,start+lead-z,split,end),urls[2])
                    uri(p,(split,start+lead-z,p.xr,end),urls[1])
                else:
                    total=max(len(urls)-1,1)
                    for h,u in enumerate(reversed(urls[-total:])):
                        uri(p,(tx+h*w/total,start-z,tx+(h+1)*w/total,end),u)
            y+=gap
    print('printrefs',p.folio,nb,nl,z,round(gap,2),round(y-gap-lead,1))
