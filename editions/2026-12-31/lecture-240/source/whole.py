from backmatter import *
from layouts import *
from resources import make_routes, routes
import time
from printrefs import add_refs,draw_refs
from lens import make_lens,displaylens
start=time.time()
FOLIOS=json.loads(Path('deep/pagination.json').read_text())
S.makepages()
pg=S.pg
loc={int(i):v for i,v in REF.items()if i.isdigit()}
notes={}
from essays import insert,frontguide,renderextra,putrecord,record
custom={8:'开源简史　开源五十年',9:'开源简史　三位开拓者',18:'数说开源　项目影响力',19:'开源简史　开源鸿蒙'}
queue=[];sources=defaultdict(list)
def new(hd,back,open=False):
 row=Leaf(str(len(pg)),hd,str(back),open);pg.append(row)
 return row
def create_seq(a,c):
 pr,z,ap,lds,sh=choose(a,c,fixed=FOLIOS[str(a)])
 lec=prev(a,lect);chap=prev(a,ch);pp=[]
 for n,(rows,top) in enumerate(ap):
  num=len(pg)
  h=clean(U[chap][0]) if num%2==0 else clean(U[lec][0])
  p=new(h,chap)
  if n==0 and a==lec:
   p.own(a,clean(U[a][0]),3)
  else:p.continuation=clean(U[lec][0]).split('　')[0]
  pp.append(p)
  for row in rows:
   k=int(row.source.split('/')[0])
   if num not in sources[row.source]:sources[row.source].append(num)
   if k not in loc:loc[k]=num
   if row.kind=='graphic' and k in policy:loc[k]=num
   if row.note:
    name=row.note[1];notes[k,name]=num
    tar=str(167+parts.index(prev(k,parts)))
    # The sidebar and the index link both ways.
    if not hasattr(p,'indexkey'):p.indexkey=tar
  print('flow',num,round(z,2),round(lds[n],2),rows[0].source,rows[-1].source,[e.note[1] for e in rows if e.note])
 queue.append((a,ap,pp))
def createitem(k):
 loc[k]=len(pg)
 h=clean(U[k][0])
 if k in ch:bk=prev(k,parts);lv=2
 elif k in parts:bk='toc';lv=1
 elif k in end:bk=prev(k,ch);lv=3
 elif k==159:bk='toc';lv=1;h='结语　'+h
 elif k in custom:
  bk=3;lv=4;h=custom[k]
 elif k in feat:
  bk=prev(k,parts) if k in (57,104) else prev(k,ch)
  lv=2 if k in (57,104) else 4
  h=topic(k)[0]+'　'+topic(k)[2]
 elif k>=160:
  bk='toc' if k in [160,167] else 160 if k<167 else 167;lv=2
  h='　'.join(h.split('　')[2:])
 if k in (160,167):
  p=new('附录　参考文献' if k==160 else '索引　概念与学理',bk)
  p.own(k,'附录　参考文献' if k==160 else '索引　概念与学理',1)
  p.own('sub'+str(k),h,2,33)
 else:
  p=new(h if k<160 else '参考文献' if k<167 else '概念与学理',bk,k in parts+ch+end+[159])
  p.own(k,h,lv)
 queue.append((k,p))
order=list(range(4,170));order[order.index(131):order.index(134)]=[132,133,131]
for k in order:
 if k==160:add_refs(new,REF,queue)
 if 160<=k<167:continue
 if k==159:make_lens(new,REF,queue)
 if k in [51,114,156]:putrecord({51:3,114:7,156:9}[k],new,REF,queue)
 if k in end:insert(end.index(k)+1,new,REF,queue)
 if k in body:
  if k in dict(seg):create_seq(k,dict(seg)[k])
 else:createitem(k)
make_routes(new,REF,queue,notes)
for k,v in loc.items():
 REF[str(k)]=v
 pg[v].own('loc'+str(k))
 if str(k) not in dest:pg[v].own(k)

for n,p in enumerate(pg[1:],1):p.own('n'+str(n))
print('pagemap',len(pg)-1,len(loc),len(notes),time.time()-start)
Path('logs/map.json').write_text(json.dumps(dict(loc=loc,ref=REF,notes=[[k,s,p]for (k,s),p in notes.items()],sources=sources),ensure_ascii=False,indent=1))
S.jacket();S.forreaders();S.contents();section(pg[10],1);S.ai();S.chapter()
S.prose();S.timeline();S.people();S.numbers();S.harmony()
frontguide(pg,REF)
for job in queue:
 k=job[0]
 if k=="routes":routes(*job[1:]);continue
 if k=="printrefs":draw_refs(*job[1:]);continue
 if k=="lens":displaylens(*job[1:]);continue
 if k=="read":record(*job[1:]);continue
 if isinstance(k,str):
  renderextra(*job);continue
 if k in custom:continue
 if len(job)==3:
  a,ap,pp=job
  if a in lect:lectitle(pp[0],*U[a][:2])
  paintflow(pp,ap,{'level':4,**g},19.3,21.6)
  continue
 p=job[1]
 if k in parts:section(p,k)
 elif k in ch:opening(p,k)
 elif k in end+[159]:lastpage(p,k)
 elif k in feat:plate(p,k)
 else:indexpage(p,k,notes,loc)
print('timing',time.time()-start,grlinks)
Path('logs/test.json').write_text(json.dumps(dict(alerts=alerts,stats=stats,issues=issues),ensure_ascii=False,indent=1))
bookfinish(sys.argv[1] if len(sys.argv)>1 else 'book.pdf',title='开源通识读本　专家终审稿')
