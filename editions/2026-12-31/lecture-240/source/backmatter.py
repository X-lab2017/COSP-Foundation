from plates import *
def indexpage(p,k,notes,loc):
 x=p.x;t=U[k]
 p.draw(x,70,'概念与学理',17,'Bold',navy)
 p.draw(p.xr,70,'　'.join(t[0].split('　')[2:]),11.5,'Hei',accent,'r')
 ix=[j for j,s in enumerate(t) if s.startswith('###')]+[len(t)]
 y=114
 sh=17.9 if k==167 else 25.15
 for i,j in zip(ix,ix[1:]):
  a,n,key=clean(t[i]).split('　')
  p.band(x-3,y-13,M+6,19,blue);p.draw(x+3,y,a+'　'+n,10.65,'Hei',navy)
  area(p,y,key,17)
  y+=21 if k==167 else 26
  m=math.ceil((j-i-1)/2)
  for num,line in enumerate(t[i+1:j]):
   ct,name0=line.split('　',1)
   name=name0.split('　')[0][1:]
   keys=list(map(int,re.findall(r'\(#p(\d+)\)',name0)))
   dests=[notes[(a,name)] for a in keys]
   xx=x+(M/2+9)*(num//m)
   yy=y+(num%m)*sh
   p.draw(xx+1,yy,ct,8.5,'Light',accent if ct=='学理' else '426888')
   right=xx+M/2-10
   p.fit(xx+26,yy,name,10.45,117 if len(dests)>1 else 148,'Song',ink)
   if len(dests)>1:
    p.draw(right,yy,str(dests[0])+'、'+str(dests[1]),9.85,'Bold',navy,'r')
    p.link((right-21,yy-11,right+1,yy+3),'n%d'%dests[1])
   else:p.draw(right,yy,str(dests[0]),9.85,'Bold',navy,'r')
   p.link((xx,yy-11,right-21 if len(dests)>1 else right+1,yy+3),'n%d'%dests[0])
  if j!=ix[-1]:p.line((x+M/2,y-10),(x+M/2,y+(m-1)*sh+1),hair,.38)
  y+=m*sh+(13 if k==167 else 15)
 print('index',k,round(y-sh-13))
