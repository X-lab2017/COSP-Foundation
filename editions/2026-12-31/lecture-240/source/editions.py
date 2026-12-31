"""Make the original trim and A4 copies. Content remains vector PDF."""
import sys,re,fitz,pathlib,collections
from pathlib import Path
mm=72/25.4
root=Path(__file__).resolve().parent/'build'
d=fitz.open(sys.argv[1])
assert len(d)==240
trim=root/'开源通识读本_专家终审打印本.pdf'
a4=root/'开源通识读本_专家终审_A4双面打印.pdf'
def pref(out):
 c=out.pdf_catalog()
 for k,v in {'PageLayout':'/TwoPageRight','PageMode':'/UseNone','Lang':'(zh-CN)','ViewerPreferences':'<</DisplayDocTitle true /PrintScaling /None /Duplex /DuplexFlipLongEdge>>'}.items():out.xref_set_key(c,k,v)
def save(out,f):
 pref(out)
 out.save(str(f),garbage=4,deflate=True,deflate_images=True,deflate_fonts=True,use_objstms=True)
# Black text stays on one separation. Keep the color artwork and drawings.
hits=0
for i in range(2,len(d)):
 p=d[i]
 for k in p.get_contents():
  s=d.xref_stream(k)
  snippet=b'.1254902 .14901962 .17254903 rg .1254902 .14901962 .17254903 RG BT'
  hits+=s.count(snippet)
  if snippet in s:d.update_stream(k,s.replace(snippet,b'0 g 0 G BT'))
print('monochrome text runs',hits)
assert hits>2300
save(d,trim)
d.close()
d=fitz.open(trim)
w,h=210*mm,297*mm
o=fitz.open()
maps=[]
for i,p in enumerate(d):
 q=o.new_page(width=w,height=h)
 z=1.04
 dx=(w-p.rect.width*z)/2
 if i>0:dx+=(-1 if i%2 else 1)*2*mm
 dy=(h-p.rect.height*z)/2
 r=fitz.Rect(dx,dy,dx+p.rect.width*z,dy+p.rect.height*z)
 maps.append(p.rect.torect(r))
 q.show_pdf_page(r,d,i,keep_proportion=False)
def point(i,t):
 # Preserve true top-of-page destinations.
 if t.y<2:return fitz.Point(0,0)
 return fitz.Point(0,(t*maps[i]).y)
for i,p in enumerate(d):
 q=o[i]
 for a in p.get_links():
  f=a['from']*maps[i]
  if a['kind']==fitz.LINK_GOTO:
   n=a['page']
   link={'kind':1,'from':f,'page':n,'to':point(n,a['to'])}
  else:
   assert a['kind']==2
   link={'kind':2,'from':f,'uri':a['uri']}
  q.insert_link(link)
toc=d.get_toc(False)
for row in toc:
 e=row[3]
 row[3]={'kind':1,'page':row[2]-1,'to':point(row[2]-1,e['to']),'zoom':0}
o.set_toc(toc,collapse=2)
o.set_page_labels(d.get_page_labels())
m=d.metadata
o.set_metadata(dict(title=m['title']+'（A4 双面）',subject=m['subject'],author=m['author']))
save(o,a4)
print('A4',o.page_count, 'pages')
