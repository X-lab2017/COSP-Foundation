from boot import *
import itertools
policy={36:[8,9,12,15],42:[9,10,12,14],62:[8,10,13,16],81:[5,7,11,14,17],101:[4,6,8,11,13,15,17]}
g={}
tags={}
def makepolicy(k):
 t=U[k];a=policy[k]+[len(t)]
 head=''.join(t[a[0]:a[1]])[4:].strip()
 tx=[''.join(t[i:j]) for i,j in zip(a[1:],a[2:])]
 z=10.43;ld=15.75
 h=40+ld*sum(len(wrap(s,z,M-24,'Song',2*z)) for s in tx)+3*(len(tx)-1)
 def draw(p,y):
  x=p.x
  p.band(x,y,M,h,warm);p.rule(x,y,x+M,accent,1.1)
  p.draw(x+12,y+20,'政策对读',10.6,'Hei',accent,sp=.38)
  p.fit(x+73,y+20,head,11.35,M-85,'Hei',navy)
  paras(p,x+12,y+42,tx,M-24,z,ld,3)
 return draw,h
def trip(p,y):
 t=U[28];x=p.x
 p.rule(x,y,p.xr,navy,.75)
 for j in range(3):
  if j%2==0:p.band(x,y+.5,M,29,blue)
  for a,w,i in [(9,75,0),(99,124,1),(237,177,2)]:p.fit(x+a,y+18.7,t[5+3*j+i],10.65,w,'Song' if i else 'Hei',ink if i else navy)
  y+=30;p.rule(x,y,p.xr,hair if j<2 else navy)
def dates(p,y):
 x=p.x;t=U[61]
 p.draw(x,y+11,t[2],11.9,'Hei',navy);p.rule(x,y+21,p.xr)
 for j in range(3):
  yy=y+39+j*26
  p.draw(x,yy,t[3+3*j],9.7,'Bold',accent);p.draw(x+88,yy,t[4+3*j],10.4,'Hei',navy)
  p.fit(x+175,yy,t[5+3*j],10.35,M-175,'Song')
 p.rule(x,y+101,p.xr);p.draw(x,y+118,t[12],9,'Light',muted)
def survey(p,y):
 t=U[153];x=p.x
 p.draw(x,y+12,t[5],11.5,'Hei',navy);p.draw(p.xr,y+12,t[6],9.65,'Light',muted,'r')
 a=x
 for j,q in enumerate([46,22,32]):
  w=M*q/100
  p.band(a,y+26,w,25,[navy,'516c85','984b35'][j])
  p.draw(a+w/2,y+42,t[7+j],9.75,'Hei',paper,'c')
  a+=w
specs={14:(9,14,S.policy,190),16:(6,16,S.orbit,125),28:(5,14,trip,90),61:(2,13,dates,122),153:(5,11,survey,61)}
for k in policy:specs[k]=(policy[k][0],len(U[k]),*makepolicy(k))
def chunks(k):
 t=U[k]
 buf=[]
 for i,v in enumerate(t):
  if k in lect and i<2:continue
  tag=str(k)+'/'+str(i)
  if k in specs:
   a,c,f,h=specs[k]
   if a<=i<c:
    if i==a:
     if buf:yield buf;buf=[]
     g[tag]=f
     yield Element('graphic',tag,tag,extra=h)
    continue
  if k==13 and i==10:
   if buf:yield buf;buf=[]
   g[tag]=S.compare;yield Element('graphic',tag,tag,extra=89)
  if v.startswith('#'):
   if buf:yield buf;buf=[]
   yield Element('head',clean(v),tag,safe=False)
  elif v.startswith('>'):
   if v.startswith(('> 概念　','> 学理　')):
    n=noteinfo(v,t[i+1]);buf.append((n,tag));tags[k,n[1]]=tag
  elif v!='␀':buf.extend((s,tag) for s in clean(v).split('¶') if s)
 if buf:yield buf
@lru_cache(30000)
def para_el(v,tag,z,skip,take):
 ans=[];row=0;s=v
 while s:
  narrow=bool(skip<=row<skip+take)
  cur=wrap(s,z,M-(NW+GAP if narrow else 0),'Song',0 if row else 2*z)[0]
  line,off,sp=cur
  s=s[len(line):].strip()
  ans.append(Element('line',line,tag,line=(off,sp,row==0,not s,z),narrow=narrow));row+=1
 if row>1:ans[0].safe=False;ans[-2].safe=False
 return ans
import copy
def block(seq,z,shift,base):
 # position notes next to the paragraphs they illuminate
 notes=[];tx=[];weight=0
 for v,key in seq:
  if type(v)==tuple:
   n=math.ceil((v[-1]+4)/base)
   notes.append((weight,n,v,key))
  else:
   weight+=len(wrap(v,z,M,'Song',z*2))
   tx.append((v,key))
 if not notes:return [e for v,key in tx for e in para_el(v,key,z,0,0)]
 m=len(notes)
 limit=weight+sum(d[1] for d in notes)*.32
 offs=[]
 for i,(pos,n,val,key) in enumerate(notes):
  begin=offs[-1][0]+offs[-1][1]+1 if i else 0
  upper=round(limit)-sum(q[1]+1 for q in notes[i:])+1
  want=round(pos+sum(d[1] for d in notes[:i])*.3-n*.86+shift)
  offs.append([max(begin,min(upper,want)),n,val])
 for _ in range(12):
  ls=[]
  for v,key in tx:
   row=0;s=v
   while s:
    narrow=any(start<=len(ls)<start+n for start,n,_n in offs)
    line,off,sp=wrap(s,z,M-(NW+GAP if narrow else 0),'Song',0 if row else 2*z)[0]
    s=s[len(line):].strip()
    ls.append(Element('line',line,key,line=(off,sp,row==0,not s,z),narrow=narrow));row+=1
   if row>1:ls[-row].safe=False;ls[-2].safe=False
  if len(ls)>=offs[-1][0]+offs[-1][1]:break
  nlast=len(ls)
  for e in reversed(offs):
   e[0]=min(e[0],nlast-e[1]);nlast=e[0]-1
  if nlast< -1:raise ValueError(str(seq[0][1])+' too few rows')
 for a,n,v in offs:
  ls[a].note=v
  for e in ls[a:a+n-1]:e.safe=False
 return ls
def arr(keys,z,shift,base):
 f=[]
 for k in keys:
  for it in chunks(k):
   if type(it)==list:
    if len(it)==1 and type(it[0][0])==tuple:raise ValueError(('lone',it[0][1]))
    f.extend(block(it,z,shift,base))
   else:f.append(it)
 for j,e in enumerate(f):
  if e.kind=='head':f[j+1].safe=False
 return f
def choose(a,c,fixed=None):
 top=157 if a in lect else START
 single=a==c;cnt=c-a+1
 best=None
 for z in [11.98,11.88,11.78,11.65,11.52,11.4,11.2,11.0,10.8]+([10.52,10.35,10.15] if cnt<=2 else []):
  target=1.641*z
  ld=max(15.9,z*1.522)
  for sh in ([0] if single else [0,2,-2,4,-4]):
   try:f=arr(range(a,c+1),z,sh,ld)
   except ValueError as e:
    if "too few rows" in str(e):continue
    raise
   singlefit=single and estimate(f,top,ld)<=STOP
   try:ap=paginate(f,top,ld+1.45,fixed or cnt) if not singlefit else [(f,top)]
   except ValueError:continue
   if len(ap)>cnt+4 or (fixed!=None and fixed!=len(ap)):continue
   ls=[fitting(l,s,target,65) for l,s in ap]
   if min(ls)<ld-.12:continue
   penalty=(len(ap)-cnt)*(.35 if cnt<=3 else .24)+(B-z)**2*3.6+abs(sh)*.016+sum(max(0,l-21.7)**2*.48 for l in ls)
   penalty+=sum(((l-target)*(.5 if l<target else .33))**2 for l in ls)/len(ls)
   penalty+=sum(not l[-1].line[3] for l,s in ap if l[-1].line)*.052
   if best==None or penalty<best[0]:best=(penalty,z,ap,ls,sh)
  if best and ((B-z)**2*3.6>best[0] or singlefit):break
 if not best: raise ValueError('no pages for '+str(a))
 return best
if __name__=='__main__':
 import time
 for a,c in seg:
  s=time.time()
  try:
   pr,z,ap,ls,sh=choose(a,c);print(a,c,len(ap),z,' '.join(str(round(l,1)) for l in ls),sh,round(time.time()-s,1),flush=True)
  except Exception as e:print('FAIL',a,c,e)
