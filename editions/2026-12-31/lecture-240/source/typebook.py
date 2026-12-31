# -*- coding: utf-8 -*-
"""Portable Chinese reader typesetter. All positions are in PDF points."""
from pathlib import Path
import re,fitz,sys,json,os,math,functools
from fontprep import prepare, BASE
from functools import lru_cache
cfg=json.loads((BASE/'style.json').read_text(encoding='utf8'))
mm=72/25.4
W,H=[v*mm for v in cfg['trim_mm']]
B,L=cfg['body_pt'],cfg['body_leading_pt']
M=B*cfg['columns'];inner=mm*cfg['inner_mm'];outer=W-M-inner
navy,accent,ink,muted,hair=[cfg[k] for k in ['navy','accent','ink','muted','hair']]
tint='f3f5f6';paper='ffffff'
from units import u
def unit(key):return u[int(key) if str(key).isdigit() else key]
def plain(s):return re.sub(r'^[#>]+\s*','',s.strip())
def no(s):return re.sub(r'\s+','',s)
fonts=prepare()
doc=fitz.open()
pages=[];dest={};jump=[];outlines=[];alerts=[];stats=[];issues=[]
@lru_cache(None)
def col(c):return tuple(i/255 for i in bytes.fromhex(c))
@lru_cache(None)
def adv(ch,f):return fonts[f].text_length(ch,fontsize=1)
def wide(s,z,f='Song'):return sum(adv(x,f) for x in s)*z
before='，。、！？：；）》」』”’〕】〉…—,.!?;:%％)]、'
after='“‘《（「『【〈〔—(['
def cut(s,j):
 if not 0<j<len(s):return True
 a,b=s[j-1:j+1]
 if a in after or b in before:return False
 if a.isascii() and b.isascii() and not (a.isspace() or b.isspace() or a in '/)'):return False
 if a.isdigit() and b in '年月日时分秒人万亿元台套家款':return False
 return True
@lru_cache(8000)
def wrap(s,z,w=M,f='Song',ind=0):
 # allow mild tracking adjustments; penalise kinsoku violations, loose lines and single-character tails
 s=s.strip();r=[];off=ind
 while s:
  room=w-off
  a=0;opts=[]
  for j,c in enumerate(s,1):
   a+=adv(c,f)*z
   if a>room+min(z*1.2,room*.058) and opts:break
   if not cut(s,j) or c==' ':continue
   if j==len(s) and (a<=room+min(z*.8,room*.03)):
    opts.append((-100,j));break
   if a>room+z*1.25 and opts:break
   tail=s[j:].strip()
   cost=abs(a-room)*(1 if a<=room else 1.85)
   if tail:
    need=4.66 if room>=240 and f=='Song' else 2.75
    cost+=max(0,need*z-wide(tail[:8],z,f))*1.63
   opts.append((cost,j))
  if not opts:raise ValueError(s[:40])
  j=min(opts)[1]
  line=s[:j].rstrip();s=s[j:].lstrip()
  sp=(room-wide(line,z,f))/max(1,len(line)-1)
  if not s and sp>0:sp=0
  if s and s.startswith('（') and sp>z*.15:sp=z*.12  # avoid a wide gap before an unbreakable Latin label
  r.append((line,off,sp));off=0
 return tuple(r)

class Leaf:
 def __init__(self,folio,head='',back='',opening=False):
  self.idx=len(pages);pages.append(self);self.folio=folio;self.head=head;self.back=back
  page=doc.new_page(width=W,height=H)
  self.x=inner if self.idx%2==0 else outer
  self.xr=self.x+M;self.mid=self.x+M/2
  self.opening=opening
  self.faces=set()
  self.boxes=[]
  self.running=False
 @property
 def page(self):return doc[self.idx]
 def own(self,key,title=None,level=1,y=0):
  key=str(key)
  if key in dest:raise ValueError(key)
  dest[key]=(self.idx,y)
  if title:outlines.append([level,title,self.idx+1,y])
 def link(self,r,key):jump.append((self.idx,fitz.Rect(*r),str(key)))
 def draw(self,x,y,s,z=B,f='Song',c=ink,align='l',sp=0):
  if not s:return
  p=self.page
  if f not in self.faces:
   p.insert_font(fontname=f,fontfile=str(BASE/'.fontcache'/(f+'.otf')));self.faces.add(f)
  w=wide(s,z,f)+sp*(len(s)-1)
  if align=='r':x-=w
  elif align=='c':x-=w/2
  if x<7 or x+w>W-7 or y<5 or y>H-5:alerts.append((self.idx,'trim',round(x),round(x+w),s[:14]))
  if y>H-48 and not self.running and self.idx>1:alerts.append((self.idx,'low',round(y),s[:14]))
  if sp<-z*.092 or (sp>z*.185 and len(s)>8):issues.append((self.idx,'spacing',round(sp,2),s[:18]))
  for v in s:
   if not fonts[f].has_glyph(ord(v)):alerts.append((self.idx,'glyph',v))
  self.boxes.append((x,y-z*.81,x+w,y+z*.13,s))
  p.insert_text((x,y),s,fontname=f,fontsize=z,color=col(c))
  if abs(sp)>.00001:
   xr=p.get_contents()[-1];data=doc.xref_stream(xr)
   doc.update_stream(xr,data.replace(b'BT\n',('BT\n%.6f Tc\n'%sp).encode()))
  return x+w
 def fit(self,x,y,s,z,width=M,f='Song',c=ink,align='l',sp=0):
  if not s:return x
  z=min(z,(width-sp*(len(s)-1))/wide(s,1,f))
  return self.draw(x,y,s,z,f,c,align,sp)
 def rule(self,x,y,xr,c=hair,lw=.55):
  self.page.draw_line((x,y),(xr,y),width=lw,color=col(c))
 def line(self,a,b,c=hair,lw=.55):
  self.page.draw_line(a,b,width=lw,color=col(c))
 def band(self,x,y,w,h,c=tint):
  self.page.draw_rect((x,y,x+w,y+h),fill=col(c),color=None)
 def pic(self,file,x,y,w,h):
  self.boxes.append((x,y,x+w,y+h,file))
  self.page.insert_image((x,y,x+w,y+h),filename=str(BASE/'art'/file),keep_proportion=True)
 def para(self,y,s,x=None,w=M,z=B,l=L,f='Song',c=ink,ind=2,align='l'):
  x=self.x if x is None else x
  ar=wrap(s,z,w,f,ind*z)
  for a,off,sp in ar:
   if align=='l':self.draw(x+off,y,a,z,f,c,sp=sp)
   else:self.draw(x+w/2,y,a,z,f,c,'c')
   y+=l
  return y
 def bar(self,y,s):
  self.draw(self.x,y,s,10.3,'Hei',accent,sp=1.4)
  self.rule(self.x+wide(s,10.3,'Hei')+1.4*(len(s)-1)+11,y-3,self.xr,hair,.55)
 def chrome(self):
  if not self.folio:return
  self.running=True;left=self.idx%2==1;xx=self.x if left else self.xr;al='l' if left else 'r'
  # On text continuations the only running matter is the lecture number.
  if getattr(self,'continuation',None):
   self.draw(xx+(31 if left else -31),H-27,self.continuation,8.55,'Light','526271',al,.32)
  self.draw(xx,H-27,self.folio,10,'Bold',navy,al,.4)
  if self.back:self.link((xx-20,H-50,xx+20,H-9),self.back)
  self.running=False
 def block(self,y,label,title,sub=''):
  self.draw(self.x,y,label,11,'Hei',accent,sp=1.25)
  self.fit(self.x,y+34,title,18.25,M,'Bold',navy)
  if sub:self.fit(self.x,y+59,sub,10.45,M,'Light',muted)
  return y+(94 if sub else 69)
def bookfinish(file,front=6,title="开源通识读本 · 讲读版全书评审稿"):
 for p in pages:
  p.chrome()
  a=sorted(p.boxes,key=lambda x:x[1])
  for i,(x,y,r,b,s) in enumerate(a):
   for x2,y2,r2,b2,s2 in a[i+1:]:
    if y2>b-.9:break
    if r2>x+1.3 and r>x2+1.3:alerts.append((p.idx,'overlap',s[:12],s2[:12]))
 for i,r,k in jump:
  f,top=dest[k];doc[i].insert_link(dict(kind=fitz.LINK_GOTO,page=f,to=fitz.Point(0,top))|{'from':r})
 outlines.sort(key=lambda x:(x[2],x[3]))
 doc.set_toc(outlines,collapse=2)
 if front is None:doc.set_page_labels([dict(startpage=0,style='D',firstpagenum=1)])
 else:doc.set_page_labels([dict(startpage=0,prefix='Cover',style=''),dict(startpage=1,prefix='Title',style=''),dict(startpage=2,style='D',firstpagenum=1)])
 doc.set_metadata({'title':title,'author':'《开源通识读本》编写组','subject':'开源的价值、战略与产业实践'})
 cat=doc.pdf_catalog()
 for k,v in {'PageLayout':'/TwoPageRight','PageMode':'/UseNone','Lang':'(zh-CN)','ViewerPreferences':'<</DisplayDocTitle true /PrintScaling /None /Duplex /DuplexFlipLongEdge>>'}.items():doc.xref_set_key(cat,k,v)
 for p in pages:doc[p.idx].clean_contents()
 doc.save(file,garbage=4,deflate=True,deflate_fonts=True,use_objstms=True)
 print('Pages',len(pages),'Links',len(jump),'Bookmarks',len(outlines))
 if alerts: print('!!',len(alerts),alerts[:15])
 if issues: print('spacing',len(issues),issues[:9])
 print('Residuals',stats)
 Path('logs/final.json').write_text(json.dumps(dict(alerts=alerts,stats=stats,issues=issues),ensure_ascii=False,indent=1))
 if alerts:sys.exit(2)
