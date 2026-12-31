from boot import *
regions={21:(120,375,13),38:(120,451,36),58:(194,363,13),73:(196,420,14),88:(196,420,12),105:(172,361,22),122:(175,417,12),141:(194,436,22)}
timeline_dates={30:[397,461,525,589,653],31:[367,413,459,505,551],51:[205+70*i for i in range(8)],52:[223,381,555],66:[269,362,454,547],77:[],85:[268,359,449,539],92:[268,359,450,541,632],96:[270,364,459,553,648],109:[256,341,426,531,636],112:[272,372,472,572],115:[256,341,426,531,636],132:[278,379,480,581],156:[272,367,462,557]}
grlinks=[]
oldblocks={}
def uri(p,rr,url):
 p.page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(rr),'uri':url})
patch={}
def clipput(p,k,sy,ey,y,w=M,cutoff=None):
 src=b[k+6];x=63.28 if k%2 else 53.28
 rect=fitz.Rect(x,sy,x+479,ey)
 matrixratio=w/rect.width
 tx=(p.mid if p else 0)-w/2;h=rect.height*matrixratio
 out=fitz.Rect(tx,y,tx+w,y+h)
 mat=rect.torect(out)
 if not p:
  links=src.get_links()
  # Remove out-of-frame text so the reading and search layers do not contain old folios.
  oldblocks[k]=[l for a in src.get_text('dict',flags=0)['blocks']for l in a['lines']for l in l['spans'] if sy<l['origin'][1]<ey]
  for zone in [(0,0,595,sy-1),(0,ey+1,595,842)]:src.add_redact_annot(zone,fill=False,cross_out=False)
  replace=[]
  if k==54:
   rec=next(a for a in oldblocks[k] if a['text'].startswith('假如我国的工程师'))
   yy=rec['origin'][1]
   src.add_redact_annot((x,yy-6,x+479,yy+.7),fill=False,cross_out=False)
   s=U[k][3]
   replace.append([fitz.Point(*rec['origin']),s,rec['size'],'Song','%06x'%rec['color']])
  # Replace the typeset caption lines in their original positions.
  cap={38:[(416,34),(433,35)],53:[(618,53),(633.88,54)],57:[(489,18),(504.4,19)],85:[(654,32)],97:[(393,16),(408.4,17),(591.8,28),(607.2,29)],104:[(609,146)],117:[(598.25,132)],138:[(565,140)],139:[(324,14),(338,15)],141:[(410.25,21)],155:[(311,18)]}
  for yy,j in cap.get(k,[]):
   rec=next(a for a in oldblocks[k] if abs(a['origin'][1]-yy)<.12 and len(a['text'].strip())>4)
   q=max(rec['size'],10.12)
   src.add_redact_annot((x+2,yy-6,x+477,yy+.5),fill=False,cross_out=False)
   replace.append([fitz.Point(*rec['origin']),U[k][j],q,'Song','3c5061'])
  if k==86:
   old,new=(('第 48 页','第九讲的') if k==53 else ('第 83 页','第十五讲的'))
   span=next(a for a in oldblocks[k] if old in a['text'])
   x1,yy=span['origin'];q=span['size']
   replace.append([fitz.Point(x1,yy),span['text'].replace(old,new),q,('Light' if k==53 else 'Song'),'%06x'%span['color']])
   src.add_redact_annot((x1-1,yy-q*.61,x+479,yy),fill=False,cross_out=False)
  if k==53:
   for j,yy in enumerate([659,678]):
    rec=next(a for a in oldblocks[k] if abs(a['origin'][1]-yy)<1)
    src.add_redact_annot((x,yy-7,x+479,yy+1),fill=False,cross_out=False)
    replace.append([fitz.Point(*rec['origin']),U[k][55+j],rec['size'],'Song','20262c'])
  if k==150:
   for j,yy in enumerate([378,396.6]):
    rec=next(a for a in oldblocks[k] if abs(a['origin'][1]-yy)<.2)
    src.add_redact_annot((x,yy-6,x+479,yy+.7),fill=False,cross_out=False)
    replace.append([fitz.Point(*rec['origin']),U[k][16+j],rec['size'],'Song','%06x'%rec['color']])
  if k==67:
   for j,yy in enumerate([581.8,597.2]):
    rec=next(a for a in oldblocks[k] if abs(a['origin'][1]-yy)<.2)
    src.add_redact_annot((x,yy-6,x+479,yy+.7),fill=False,cross_out=False)
    replace.append([fitz.Point(*rec['origin']),U[k][32+j],rec['size'],'Light','505f69'])
  src.apply_redactions(images=0,graphics=0,text=0)
  patch[k]=links,replace
  return
 links,replace=patch[k]
 p.page.show_pdf_page(out,b,k+6,clip=rect)
 for pt,s,z,f,c in replace:
  pt=pt*mat;z*=matrixratio
  p.fit(pt.x,pt.y,s,z,tx+w-9-pt.x,f,c)
 for j in links:
  if j['from'].y0<sy-6 or j['from'].y0>=ey:continue
  rr=(j['from'] & rect)*mat
  if rr.is_empty:continue
  if j['kind']==fitz.LINK_URI:uri(p,rr,j['uri'])
  elif j['kind']==fitz.LINK_GOTO:
   ref=j['page']-6
   if ref>=1 and ref<=169:
    if ref==48:ref=47
    elif ref==83:ref=82
    p.link(tuple(rr),'loc'+str(ref))
    grlinks.append((k,ref))
 if k in (52,109,112,115,132,156):
  a=timeline_dates[k]
  if not a:
   a=[s['origin'][1] for s in oldblocks[k] if s['origin'][0]<x+22 and s['text'].strip().startswith('20')]
  pts=[fitz.Point(x+7.5,iy-4)*mat for iy in a]
  if len(pts)>1:
   p.line(pts[0],pts[-1],'b28569',.67)
   for v in pts:circle(p,v.x,v.y,2.08,accent,.63,accent)
 return out
def plate(p,k):
 top,nm,hd=topic(k)
 c=accent if top!='中国实践' else '276663'
 p.draw(p.x,71,top,10.6,'Hei',c,sp=1.15)
 if k in (30,31,67,86,138,150,155):nm=nm.split(' · ')[-1]
 if k not in (54,66,85,97,104,126,131,137,139,149,151,157):p.fit(p.xr,71,nm,9.5,M-105,'Light',muted,'r',.2)
 p.fit(p.x,102,hd,18.25,M,'Bold',navy)
 clipput(p,k,120,755 if k not in (104,150) else 715,115,M+8)
def opening(p,k):
 t=U[k];x=p.x
 a,bd=clean(t[0]).split('　',1)
 p.draw(x,66,a,18.5,'Hei',accent)
 p.fit(x+76,66,bd,21.7,M-76,'Bold',navy)
 p.fit(x,93,t[1],12,M,'Song',muted,sp=.27)
 sy,ey,q=regions[k]
 fi=t.index('#### 本章导读')
 tx=list(map(clean,t[q:fi]));first=[t[2]] if k not in (21,38) else []
 # Single lead-in, followed by the original diagram and then the reading.
 width=M+4;endpos=560
 for w in [M+4,M-6,M-14,M-24,M-34]:
  h=(ey-sy)*w/479
  high=endpos-110-h-23-(14 if first else 0)
  z,l,ls=fitgroup(first+tx,M,high,hi=11.4,lo=10.0,s=1.58)
  if l>=15.5:break
 y=110
 if first:
  y=paras(p,x,118,first,M,z,l)+12
 out=clipput(p,k,sy,ey,y,w)
 y=out.y1+20
 y=paras(p,x,y,tx,M,z,l)
 print('chapter',k,round(z,2),round(l,2),round(w),round(y),flush=True)
 yy=591
 p.bar(yy,'本章导读')
 start=[j for j,(key,n) in enumerate(TOC) if key==str(k)][0]+1
 for j,(key,v) in enumerate(TOC[start:start+4]):
  a,_,bd=v.partition('　');y=yy+23+j*20.5
  p.draw(x,y,a,10.55,'Hei',navy);p.fit(x+63,y,bd,10.6,M-87,'Song',ink)
  area(p,y,key,18)
def section(p,k):
 t=U[k];x=p.x
 p.draw(x,66,clean(t[0]),15.7,'Hei',accent,sp=1.3)
 p.fit(x,108,t[1],22,M,'Bold',navy)
 z,l,ls=fitgroup(t[2:8],M,310,hi=11.78,s=1.61,gap=3.2)
 y=paras(p,x,150,t[2:8],M,z,l,3.2)
 print('part',k,round(z,1),round(l,1),round(y))
 p.bar(498,'本篇导读')
 j0={1:3,56:19,103:35}[k]
 for n,start in enumerate([j0,j0+5,j0+10]):
  y=537+n*56
  key,hd=TOC[start]
  a,bd=hd.split('　',1)
  p.draw(x,y,a,12,'Hei',navy)
  p.fit(x+56,y,bd,12,M-86,'Hei',navy)
  p.fit(x+56,y+20,U[int(key)][1].rstrip('。'),10.55,M-56,'Song',muted)
  area(p,y,key,20)

def lastpage(p,k):
 t=U[k];x=p.x
 if k==159:
  p.block(65,'结语',clean(t[0]))
  st=136
 else:
  loose(p,67,'本章结论');st=109
 tx=list(map(clean,t[1:]));z,l,n=fitgroup(tx,M,679-st,hi=11.84,s=1.55,gap=2.6)
 y=st
 for j,txt in enumerate(tx,1):
  if k==159 and txt.startswith('开源是一种以人类知识积累'):
   i=txt.index('共同最大化')
   for phrase in [txt[:i],txt[i:]]:
    p.draw(p.mid,y,phrase,z+.38,'Bold',navy,'c',.34)
    y+=l
   y+=2.6
   continue
  part=t[j].split('**');a=b1=-1

  if len(part)>1:a=len(part[0]);b1=a+len(part[1])
  n=0
  for line,off,sp in wrap(txt,z,M,'Song',2*z):
   x0=p.x+off
   if k==158 and '144' in line:p.link((x0,y-z,p.xr,y+3),'104')
   for s0,s1 in zip([n,max(a,n),max(b1,n)],[a,b1,n+len(line)]):
    if s0>=n+len(line) or s0>=s1:continue
    word=line[s0-n:s1-n];hi=a<=s0<b1
    x0=p.draw(x0,y,word,z,'Bold' if hi else 'Song',navy if hi else ink,sp=sp)+sp
   y+=l;n+=len(line)
  y+=2.6
 print('wrap',k,round(z,2),round(l,2),round(y-2.6-l))

for k in feat:clipput(None,k,120,755 if k not in (104,150) else 715,115,M+8)
for k,(a,c,_) in regions.items():clipput(None,k,a,c,100)
