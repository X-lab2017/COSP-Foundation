"""Chinese text flow. Paragraphs run across source-page boundaries.
A side note occupies only the adjacent lines, on the outer edge of a leaf.
"""
from typebook import *
from dataclasses import dataclass
from collections import defaultdict
START=71
STOP=H-56
NW=119
GAP=12
NZ=9.65
NL=14.30
@dataclass
class Element:
 kind:str
 s:str
 source:str
 line:tuple=None
 narrow:bool=False
 note:tuple=None
 safe:bool=True
 extra:float=0
 leading:float=0
 heading:str=''
def noteinfo(head,body):
 kind,label=plain(head).split('　',1)
 a=wrap(plain(body),NZ,NW-16,'Song',0)
 height=33+len(a)*NL
 return kind,label,a,height

def panel(p,x,y,n):
 kind,label,a,h=n
 typ=kind=='概念'
 tint='f1f5f8' if typ else 'faf5ed';line='466e91' if typ else 'a55935'
 p.band(x,y,NW,h,tint);p.rule(x,y,x+NW,line,.80)
 p.link((x,y,x+NW,y+h),getattr(p,'indexkey','167'))
 p.draw(x+8,y+17,kind,8.55,'Hei',line,sp=.5)
 p.fit(x+34,y+17,label,10.2,NW-41,'Hei',navy)
 for j,(s,space,sp) in enumerate(a):p.draw(x+8,y+34+NL*j,s,NZ,'Song',ink,sp=min(sp,1.25))

def stream(blocks,z=B):
 # Each item carries a source marker only for proofreading, never for pagination.
 flow=[];anchor=defaultdict(list)
 def para(v,tag):
  row=0;s=v
  while s:
   narrow=bool(left[0]);ind=2*z if not row else 0
   cur=wrap(s,z,M-(NW+GAP if narrow else 0),'Song',ind)[0]
   line,off,sp=cur
   s=s[len(line):].strip()
   if narrow:left[0]-=1
   flow.append(Element('line',line,tag,line=(off,sp,row==0,not s,z),narrow=narrow))
   row+=1
  if row>1:
   flow[-row].safe=False
   flow[-2].safe=False
 left=[0]
 for kind,v,tag in blocks:
  if kind=='note':
   anchor[len(flow)].append(v);continue
  if kind=='para':para(v,tag)
  elif kind=='head':flow.append(Element('head',plain(v),tag,safe=False))
  elif kind=='sign':flow.append(Element('sign',v,tag))
  elif kind=='graphic':flow.append(Element('graphic',v[0],tag,extra=v[1]))
  elif kind=='float':
   if left[0]:raise ValueError('两个边栏的锚点过近 '+tag)
   height=v[-1]
   size=math.ceil((height+3)/17.8)
   starts=len(flow);left[0]=size
   anchor[starts].append(v)
  if kind in ['head','sign','graphic'] and left[0]:
   raise ValueError('边栏与标题过近 '+tag+' '+str(left))
 if left[0]:raise ValueError('末段太短，边栏需上移。')
 for k,ns in anchor.items():
  for note in ns:
   count=math.ceil((note[-1]+3)/17.8)
   for row in range(k,k+count-1):flow[row].safe=False
   flow[k].note=note
 for j,node in enumerate(flow[:-1]):
  if flow[j+1].kind=='sign':node.safe=False
  if node.kind=='head' and j+1<len(flow):flow[j+1].safe=False
 return flow

# The key gives a paragraph near the first application of the term in this lecture.
PLACEMENT={4:{7:6},5:{4:2},6:{3:2,7:6},7:{3:5,8:10},10:{6:10},11:{3:5},
 12:{3:2},14:{1:3},15:{5:4,8:10},16:{3:2},17:{3:5,6:9}}
def matter(keys):
 blocks=[]
 for key in keys:
  t=unit(key)
  floats={j:noteinfo(t[i],t[i+1]) for i,j in PLACEMENT.get(key,{}).items()}
  for j,v in enumerate(t):
   tag=str(key)+'/'+str(j)
   if j==0 and t[0].startswith(('### ','# ')):continue
   if j==1 and key in (4,10,15):continue
   if v.startswith('>'):continue
   if key==14 and j>=9:
    if j==9:blocks.append(('graphic',('policy',190),tag))
    continue
   if key==16 and 6<=j<16:
    if j==6:blocks.append(('graphic',('orbit',125),tag))
    continue
   if key==13 and j==10:blocks.append(('graphic',('compare',89),tag))
   if j in floats:blocks.append(('float',floats[j],tag))
   kind='head' if v.startswith('#') else 'sign' if key=='iii' and j==12 else 'para'
   blocks.append((kind,v,tag))
 return blocks

def estimate(lines,top,lead=L,p=None,g=None):
 y=top;bt=top;last='';lside=p and p.idx%2==1
 for i,e in enumerate(lines):
  if e.kind=='line':
   off,sp,opens,ends,z=e.line
   if opens and last=='line':y+=2.6
   if p:
    dx=NW+GAP if lside and e.narrow else 0
    ax=p.x+off+dx
    if opens and e.source in ('20/7','20/8','20/9'):
     a,_,b=e.s.partition('。')
     if b:
      ax=p.draw(ax,y,a+'。',z,'Bold',navy,sp=sp)+sp
      p.draw(ax,y,b,z,'Song',ink,sp=sp)
     else:p.draw(ax,y,e.s,z,'Song',ink,sp=sp)
    else:p.draw(ax,y,e.s,z,'Song',ink,sp=sp)
    if e.note:panel(p,p.x if lside else p.xr-NW,y-10,e.note)
   bt=y;y+=lead
  if e.kind=='head':
   y+=13 if i else 4
   if p:
    p.fit(p.x,y,e.s,13.3,M,'Hei',navy)
    if g and g.get('level'):p.own('h'+e.source,e.s,g['level'],y-32)
   bt=y;y+=lead+9
  if e.kind=='graphic':
   y+=3 if i else -6
   if p:g[e.s](p,y)
   bt=y+e.extra-9;y+=e.extra+12
  if e.kind=='sign':
   y+=12
   if p:p.draw(p.xr,y,e.s,11,'Song',navy,'r')
   bt=y;y+=lead
  last=e.kind
 return bt

def paginate(lines,top,lead=L,count=None):
 # Balance the complete lecture, penalising short lines, split headings and cross-page notes.
 n=len(lines)
 if not count:count=max(1,math.ceil((estimate(lines,top,lead)-START+lead)/(STOP-START+lead+3)))
 for extra in range(6):
  num=count+extra
  prev={0:(0,[])}
  for pg in range(num):
   nxt={};start=START if pg else top
   for i,(cost,path) in prev.items():
    for j in range(i+1,min(n,i+42)+1):
     if not lines[j-1].safe or (pg==num-1 and j!=n) or (j==n and pg<num-1):continue
     chunk=lines[i:j]
     bt=estimate(chunk,start,lead)
     room=STOP-bt
     if room < -55:break
     if room >210 and j!=n:continue
     if room<0 and estimate(chunk,start,lead-1.45)>STOP+1.8:continue
     if lines[i].kind=='graphic' and lines[i].s=='policy' and len(chunk)==1 and pg:continue
     penalty=0
     if lines[j-1].kind=='line' and not lines[j-1].line[3]:penalty=3200
     if lines[j-1].kind=='graphic' and j!=n:penalty+=560
     if lines[i].kind=='graphic':penalty+=350
     pen=cost+(room**2)*(1.65 if room<0 else 1)+penalty
     if j not in nxt or pen<nxt[j][0]:nxt[j]=(pen,path+[(i,j)])
   prev=nxt
  if n in prev:
   path=prev[n][1];return [(lines[i:j],START if k else top) for k,(i,j) in enumerate(path)]
 raise ValueError('未找到合适的分页，可检查边栏长度和插图落点。')

def fitting(lines,st,lead=L,maxlead=21.05):
 y=estimate(lines,st,lead)
 flex=estimate(lines,st,lead+1)-y
 want=(STOP-y-1)/max(1,flex)
 return min(maxlead,lead+want)
def paintflow(pp,arr,g=None,lead=L,maxlead=21.05):
 assert len(pp)==len(arr)
 for p,(lines,st) in zip(pp,arr):
  ld=fitting(lines,st,lead,maxlead)
  bt=estimate(lines,st,ld,p,g)
  if bt>STOP+2:alerts.append((p.idx,'over',bt))
  stats.append((p.folio,round(STOP-bt),round(ld,2)))
def analyse(keys,top,cnt,lead=L,z=B):
 f=stream(matter(keys),z=z)
 a=paginate(f,top,lead,cnt)
 print(keys,len(f),len(a))
 for s,st in a:print(s[0].source,s[0].s[:8],s[-1].source,s[-1].s[-8:],round(STOP-estimate(s,st,lead)),round(fitting(s,st,lead),2),[e.note[1] for e in s if e.note])
if __name__=="__main__":
 for ks,st,n in [(['i','ii','iii'],121,4),([4,5,6,7],157,5),([10,11,12,13,14],157,6),([15,16,17],157,4)]:
  try:analyse(ks,st,n,19.35)
  except Exception as e:print('issue',e)
 analyse([20],110,1,17.1,10.74)
