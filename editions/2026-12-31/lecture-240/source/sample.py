# -*- coding: utf-8 -*-
"""COSP · 讲读本。按讲连续排文，专题以对页为单位设计。"""
from flow import *
from plan import parts, ch, lect, end
TOC=[[str(k),plain(unit(k)[0])] for k in ['i','vi']+sorted(parts+ch+lect+end)]
TOC+=[['159','结语　'+plain(unit(159)[0])],['160','附录　参考文献'],['167','索引　概念与学理']]
REF={'i':1,'vi':5,'toc':6,'methods':8,'map':9,'1':10,'2':11,'3':12}
blue='eaf1f6';warm='f8f4ec';gold='ab7543'
def area(p,y,k,h=17):
 k=str(k)
 if k in REF:
  p.draw(p.xr,y,str(REF[k]),10.4,'Bold',navy,'r')
  p.link((p.x,y-h*.76,p.xr,y+.24*h),k)

def loose(p,y,s):
 p.draw(p.x,y,s,23,'Bold',navy,sp=2.3)
 p.rule(p.x,y+14,p.x+36,accent,1.4)

def makepages():
 global pg,cover,fl
 cover=Leaf('');fl=Leaf('');pg=[None]
 for j in range(1,13):
  n=next(i for i in reversed(REF) if REF[i]<=j)
  h={'methods':'从开源看创新','map':'九章对读','i':'前言','vi':'写给读者','toc':'全书目录','1':'第一篇　国家战略','2':unit(2)[0],'3':plain(unit(3)[0]),'8':'开源简史　开源五十年','9':'开源简史　三位开拓者','18':'数说开源　项目影响力','19':'开源简史　开源鸿蒙','20':'本章结论'}.get(n)
  if not h:h=plain(unit(n)[0])
  if j%2==0 and j in range(11,31) and n not in ('8','9','18','19','20'):h=plain(unit(3)[0])
  elif j%2==0 and j<6:h='开源通识读本'
  back='toc' if j<=5 or 8<=j<=10 else 'vi' if j<8 else '1' if j<=12 else '3'
  pg.append(Leaf(str(j),h,back,j in (1,5,6,8,9,10,12)))
 cover.own('cover','开源通识读本')
 for k,v in REF.items():
  s={'methods':'从开源看创新','map':'九章对读','toc':'全书目录','2':unit(2)[1],'8':'开源简史　开源五十年','9':'开源简史　三位开拓者','18':'数说开源　项目影响力','19':'开源简史　开源鸿蒙'}.get(k)
  if not s:s=plain(unit(k)[0])
  pg[v].own(k,s,1 if v<11 and v!=9 else 2 if v<13 else 3 if k in ('4','10','15','20') else 4)

def circle(p,x,y,r,c=navy,th=.6,fill=None):
 p.page.draw_circle((x,y),r,color=col(c),fill=col(fill) if fill else None,width=th)

def jacket():
 t=unit(0);p=cover;x=43
 p.page.insert_image((0,0,W,H),filename=str(BASE/'art'/'grove.png'),keep_proportion=False)
 deep='123653';verm='a93421';gilt='ac7b3e'
 p.draw(W/2,131,plain(t[0]),57,'Bold',deep,'c',6)
 en=BASE/'art'/'CormorantGaramond_700Bold.ttf'
 f=fitz.Font(fontfile=str(en))
 assert f.has_glyph(0x2019)
 p.page.insert_text(((W-f.text_length(t[1],fontsize=17.9))/2,169),t[1],fontname='Latin',fontfile=str(en),fontsize=17.9,color=col(deep))
 p.draw(W/2,223,t[2],15,'Bold',verm,'c',2.75)
 # Knock out the solid backing at PDF composition time. Retain the supplied mark unchanged.
 mark=p.page.insert_image((x-3,H-59,x+167,H-23),filename=str(BASE/'art'/'logo.png'))
 doc.xref_set_key(mark, 'Mask', '[229 255 231 255 233 255]')
 p.draw(W-x,H-44,t[3],10.2,'Hei',verm,'r',1.35)
 p.draw(W-x,H-27,t[4],9.25,'Song',deep,'r',.72)
 p=fl
 p.rule(p.mid-12,264,p.mid+12,accent,1.15)
 p.draw(p.mid,315,'国家发展开源的一项战略意义，',15.9,'Song',ink,'c',.24)
 p.draw(p.mid,349,'就在于让更多使用者有机会成为自主创新的发起者。',15.9,'Song',ink,'c',.24)
 p.link((p.x,291,p.xr,371),'20')

def forreaders():
 p=pg[5];t=unit('vi')
 loose(p,65,plain(t[0]));y=105
 z=11.50;l=19.25
 def one(y,s):
  return p.para(y,s,z=z,l=l)
 for s in t[1:5]:y=one(y,s)+3
 for j,k in [(5,'1'),(7,'56'),(9,'103')]:
  a,b=plain(t[j]).split('　');y+=9
  p.draw(p.x,y,a,11.5,'Hei',accent);p.fit(p.x+54,y,b,12.45,M-54,'Hei',navy)
  p.link((p.x,y-15,p.xr,y+4),k)
  y=one(y+22,t[j+1])+4
 p.rule(p.x,y-4,p.x+28,accent,1.05)
 y=one(y+12,t[11])+4
 y=one(y,t[12])
 p.link((p.x,y-l-13,p.xr,y-l+3),'158')
 print('读者末行',round(y-l))

def contents():
 toc=TOC[:2]+[['methods','从开源看创新'],['map','九章对读']]+TOC[2:]
 toc.insert(next(i for i,t in enumerate(toc) if t[0]=='159'),['lens','再论开源　从协作网络看创新'])
 if 'paths' in REF:toc.append(['paths','循题查阅　从一个问题读通三篇'])
 toc=[(k,s)for k,s in toc if s!='本章结论']
 split=next(j for j,(k,v) in enumerate(toc) if k=='73')
 for j,(p,seq) in enumerate([(pg[6],toc[:split]),(pg[7],toc[split:])]):
  if not j:
   loose(p,66,'全书目录')
  y=105 if not j else 67
  dy=(671-y-7*sum(v.split('　')[0].endswith('篇')for _,v in seq)-4*sum(not v.split('　')[0].endswith(('篇','讲'))for _,v in seq))/(len(seq)-1)
  for k,v in seq:
   a,_,b=v.partition('　')
   if a.endswith('篇'):
    y+=7;p.band(p.x-5,y-14,M+10,20.5,blue)
    z=12.25;f='Hei';c=accent;x=p.x
   elif a.endswith('讲') or a=='本章结论':
    z=10.96;f='Song';c=ink if a!='本章结论' else muted;x=p.x+32
   else:
    y+=4;z=12.25;f='Hei' if not a.endswith('章') else 'Bold';c=navy;x=p.x+13 if a.endswith('章') else p.x
   if b:
    dx=65 if a.endswith('讲') else 65 if k in ('lens','paths') else 52
    z=min(z,(M-(x-p.x)-dx-(24 if k in REF else 0))/wide(b,1,f))
    p.draw(x,y,a,z,f,c);p.draw(x+dx,y,b,z,f,c)
   else:p.draw(x,y,a,z,f,c)
   area(p,y,k,20);y+=dy
  print('目录末行',round(y-dy))
def ai():
 p=pg[11];t=unit(2);x=p.x
 p.draw(x,72,t[0],10,'Hei',accent,sp=.8)
 p.fit(x,100,t[1],17.6,M,'Bold',navy)
 y=p.para(121,t[2],z=10.6,l=15.4)+1
 p.band(x-6,y,M+12,133,blue)
 p.line((p.mid,y+9),(p.mid,y+124),'adbdcb',.55)
 for j in [0,1]:
  a=x+3 if not j else p.mid+10
  p.fit(a,y+16,t[3+j],10.4,194,'Hei',navy)
  p.fit(a,y+32,t[5+j],8.5,194,'Light',muted)
  p.para(y+106,t[14+j],x=a,w=193,z=8.6,l=13.6,c=muted,ind=0)
 for j,i in enumerate([7,11]):
  yy=y+56+26*j
  p.draw(x+3,yy,t[i],9.45,'Light')
  p.band(x+31,yy-7,105,6.2,'d2dfe9');p.band(x+31,yy-7,105*(.72 if not j else .10),6.2,navy if not j else accent)
  p.draw(x+195,yy,t[i+1],11,'Bold',navy if not j else accent,'r')
 a=p.mid+10;cx=a+31;cy=y+66
 circle(p,cx,cy,21,'cbdbe6',5)
 pts=[(cx+21*math.sin(i*.617*math.tau/80),cy-21*math.cos(i*.617*math.tau/80)) for i in range(81)]
 p.page.draw_polyline(pts,color=col(accent),width=5,lineJoin=1)
 p.draw(cx,cy+3,t[10],9.8,'Bold',accent,'c')
 p.draw(a+67,y+61,t[9],10.05,'Hei',navy)
 p.draw(a+67,y+80,t[13],9.1,'Song')
 y=p.para(y+150,t[16],z=9.45,l=14,ind=0,c=muted)
 y=p.para(y+9,t[17],z=10.55,l=15.6)
 p.fit(p.x,y+5,t[18],12.2,M,'Bold',navy);y+=26
 for i in (19,22,25):
  p.draw(p.x,y,t[i],10.55,'Hei',accent)
  p.fit(p.x+98,y,t[i+1],10.8,M-98,'Hei',navy)
  y=p.para(y+17.0,t[i+2],z=10.5,l=14.8)+3.5
 p.rule(x,y-6,p.xr)
 y=p.para(y+9,t[28],z=10.55,l=14.8)
 y=p.para(y+2,t[29],z=10.55,l=14.8)
 print('AI末行',round(y-15.6))

def chapter():
 p=pg[12];t=unit(3);x=p.x
 a,b=plain(t[0]).split('　')
 p.draw(x,66,a,18.5,'Hei',accent)
 p.fit(x+76,66,b,21.7,M-76,'Bold',navy)
 p.draw(x,94,t[1],12,'Song',muted,sp=.35)
 p.band(x-7,110,M+14,231,blue)
 p.pic('plan.png',x+25,117,95,141)
 p.draw(x+71,270,'“十五五”规划《建议》',8.85,'Light',navy,'c')
 m=x+282
 for a,b in [(m,165),(m-42,219),(m+42,219)]:circle(p,a,b,49,'6784a0',.72)
 for a,b,i,j in [(m,144,2,3),(m-52,228,6,8),(m+52,228,7,9)]:
  p.draw(a,b,t[i],10.7,'Hei',navy,'c');p.draw(a,b+15,t[j],8.55,'Song',muted,'c')
 circle(p,m,192,21,accent,.45,accent)
 for y,i in [(189,4),(202,5)]:p.draw(m,y,t[i],10.2,'Hei',paper,'c')
 p.rule(x+10,284,p.xr-10,'b2c5d4')
 p.draw(p.mid,305,t[10],13.05,'Bold',navy,'c')
 p.draw(p.mid,326,t[11],9.0,'Song',muted,'c')
 y=367
 for q in t[12:16]:y=p.para(y,q,z=11.05,l=17.7)+2.7
 print('章首末行',round(y-20))
 p.bar(591,plain(t[16]))
 for j,(k,v) in enumerate(TOC[4:8]):
  a,_,b=v.partition('　');y=614+j*20.5
  p.draw(x,y,a,10.55,'Hei',navy)
  p.draw(x+63,y,b,10.6,'Song',ink)
  area(p,y,k,19)
def compare(p,y):
 x=p.x
 p.rule(x,y,p.xr,navy,.7)
 for j,(a,b) in enumerate([('两种问法','分别要看哪一段时间'),('训练暂停多久','从暂停到继续训练，设备等了多久'),('保存过程多久','从开始保存到资料全部写完，经过多久')]):
  yy=y+18+22*j
  p.draw(x+4,yy,a,9.5,'Hei' if j==0 else 'Light',navy if j!=1 else accent)
  p.fit(x+114,yy,b,9.7,M-120,'Hei' if j==0 else 'Song',navy if not j else ink)
  if j==0:p.rule(x,yy+7,p.xr,hair,.5)
 p.rule(x,y+72,p.xr,navy,.7)

def policy(p,y):
 t=unit(14);x=p.x
 p.own('policy',t[9],4,y-17)
 p.band(x-5,y-5,M+10,181,warm);p.rule(x-5,y-5,p.xr+5,'c6a478',.73)
 p.draw(x+6,y+16,t[9],10.5,'Hei',accent)
 p.draw(x+68,y+16,t[10],11.45,'Hei',navy)
 b=y+38
 for s in t[11:14]:b=p.para(b,s,x=x+6,w=M-12,z=10.55,l=16.55,ind=2)+3
 print('政策净高',round(b-19-y))
def orbit(p,y):
 t=unit(16)
 p.draw(p.x,y+11,t[6],11.6,'Hei',navy)
 p.draw(p.xr,y+11,t[7],9.1,'Light',muted,'r')
 for j in [0,1]:
  yy=y+47+j*46
  p.band(p.x,yy-20,M,34,blue if not j else warm)
  p.draw(p.x+8,yy,t[8+4*j],10.1,'Hei',navy if not j else accent)
  for i in range(3):
   xx=p.x+119+i*115
   p.fit(xx,yy,t[9+4*j+i],10.8,99,'Song',ink,'c')
   if i!=2:
    ox=xx+57.5
    p.rule(ox-6,yy-3.4,ox+6,muted,.7)
    for v in [-1,1]:p.line((ox+2,yy-3.4+v*3),(ox+6,yy-3.4),muted,.75)
 p.rule(p.x,y+119,p.xr,hair,.5)
def lectitle(p,a,b):
 label,title=plain(a).split('　',1)
 p.draw(p.x,82,label,15.6,'Hei',accent,sp=.3)
 dx=64 if len(label)<=3 else max(64, wide(label,15.6,'Hei')+.3*(len(label)-1)+9)
 p.fit(p.x+dx,82,title,18.3,M-dx,'Bold',navy)
 p.fit(p.x,112,b,11.5,M,'Song',muted)
 p.rule(p.x,132,p.xr,'92aabd',.58)
def prose():
 loose(pg[1],76,plain(unit('i')[0]))
 f=stream(matter(['i','ii','iii']));a=paginate(f,121,19.35,4)
 assert len(a)==4
 paintflow(pg[1:5],a,{'level':2},lead=19.35,maxlead=21.45)
def special(p,t):
 p.draw(p.x,71,t[0],10.6,'Hei',accent,sp=1.1)
 if '—' in t[1]:p.draw(p.xr,71,t[1],9.45,'Light',muted,'r',.25)
 p.fit(p.x,103,t[2].replace('开源五十年 ','开源五十年　'),18.5,M,'Bold',navy)
 return p.para(130,t[3],z=10.88,l=17.35)
def spine(p,heights,c=accent):
 x=p.x+3.8
 p.line((x,heights[0]-3.7),(x,heights[-1]-3.7),'b79676',.95)
 for y in heights:circle(p,x,y-3.7,3.1,c,.72,paper);circle(p,x,y-3.7,1.35,c,.3,c)
def timeline():
 t=unit(8);p=pg[REF['8']];x=p.x
 a=special(p,t);ys=[a+17+45.2*j for j in range(8)]
 spine(p,ys)
 for y,i in zip(ys,range(4,26,3)):
  p.draw(x+13,y,t[i],11,'Bold',accent)
  e=p.draw(x+51,y,t[i+1],10.7,'Hei',navy)
  ar=wrap(t[i+2],10.32,M-51,'Song',e+9-x-51)
  for j,(s,off,sp) in enumerate(ar):p.draw(x+51+off,y+16.6*j,s,10.32,'Song',ink,sp=sp)
  if len(ar)>2:print('timeline',i,len(ar))
 y=ys[-1]+36;w=(M-12)/3
 p.band(x,y,M,91,warm)
 for j,i in enumerate([28,31,34]):
  xx=x+4+j*(M/3)
  if j:p.line((xx-4,y+9),(xx-4,y+82),'d7c5ae',.67)
  p.draw(xx+5,y+17,t[i],10.2,'Hei',navy)
  p.draw(xx+5,y+33,t[i+1],9.4,'Bold',accent)
  p.para(y+49,t[i+2],x=xx+5,w=w-14,z=9.74,l=14.9,ind=0)
 end=p.para(y+114,t[37],z=10.65,l=16.5)
 print('时间线末行',round(end-16.5))

def people():
 t=unit(9);p=pg[REF['9']];x=p.x
 a=special(p,t)
 for j,i in enumerate([4,9,14]):
  y=a+18+136*j
  p.rule(x,y-19,p.xr,'b8c6d0',.6)
  p.pic('portrait%d.jpg'%j,x+1,y-7,75,75)
  p.draw(x+38.5,y+86,t[i+1],10,'Hei',navy,'c')
  p.fit(x+38.5,y+101,t[i+2],8.55,82,'Song',muted,'c')
  p.draw(x+95,y,t[i],12.2,'Hei',navy)
  e=y+22
  for q in t[i+3:i+5]:e=p.para(e,q,x=x+95,w=M-95,z=10.4,l=16.35,ind=0)+3
  print('人物',j,round(e-19-y))
 y+=114;p.rule(x,y,p.xr)
 y=p.para(y+24,t[19],z=10.85,l=17.5)
 y=p.para(y+2,t[20],z=10.85,l=17.5)
 print('人物末行',round(y-17.5))

def numbers():
 p=pg[REF['18']];t=unit(18);x=p.x;y=special(p,t)+9
 p.draw(x,y,t[4],11.6,'Hei',navy);p.draw(p.xr,y,t[5],9.5,'Light',muted,'r')
 y+=13;p.rule(x,y,p.xr,navy,.88)
 for j,i in enumerate(range(6,30,4)):
  if j==1:p.band(x,y,M,23.2,blue)
  fr='Hei' if j<2 else 'Light'
  for k,(a,align) in enumerate([(6,'l'),(45,'l'),(302,'r'),(M-5,'r')]):
   if j and k==2:
    val=float(t[i+2].replace(',',''))/float(t[12].replace(',',''))
    p.band(x+157,y+10,81,5,'e1e8eb')
    p.band(x+157,y+10,81*val,5,accent if j==1 else '6683a2')
   p.draw(x+a,y+15.6,t[i+k],9.65 if j==0 else 10.3,fr,navy if j<2 else ink,align)
  y+=23.2;p.rule(x,y,p.xr,hair if j<5 else navy,.44 if j<5 else .85)
 y=p.para(y+25,t[30],z=10.86,l=18.5)
 p.draw(x,y+12,t[31],12.4,'Hei',navy)
 y=p.para(y+35,t[32],z=10.86,l=18.5)
 y=p.para(y+3,t[33],z=10.86,l=18.5)
 y+=4;p.rule(x,y,p.xr,navy,.68)
 for k,(a,b,c) in enumerate([('观察对象','衡量办法','单位'),('项目协作','统计活跃开发者，计算项目影响力','人、分'),('消费电子产品','统计搭载鸿蒙 5、6、7 的终端','台'),('矿山生产','比较转移工作面时设备接入的用时','天')]):
  p.draw(x+5,y+15,a,9.7,'Hei' if not k else 'Light',navy)
  p.draw(x+105,y+15,b,10.1,'Hei' if not k else 'Song',ink if k else navy)
  p.draw(p.xr-7,y+15,c,9.85,'Hei' if not k else 'Light',navy if k==0 else accent,'r')
  y+=22;p.rule(x,y,p.xr,hair if k not in [0,3] else navy,.48)
 print('排行末行',round(y))
def harmony():
 p=pg[REF['19']];x=p.x;t=unit(19)
 p.draw(x,71,t[0],10.6,'Hei',accent,sp=1.1)
 p.draw(p.xr,71,t[1],9.55,'Light',muted,'r',.24)
 p.fit(x,103,t[2],17.8,M,'Bold',navy)
 p.pic('openharmony.png',x,121,69,60)
 y=p.para(132,t[3],x=x+83,w=M-83,z=10.7,l=16.7,ind=0)
 ys=[y+12+58.8*i for i in range(6)]
 spine(p,ys)
 for yy,i in zip(ys,range(4,20,3)):
  p.draw(x+13,yy,t[i],10.25,'Bold',accent)
  p.draw(x+68,yy,t[i+1],11.12,'Hei',navy)
  y=p.para(yy+19,t[i+2],x=x+68,w=M-68,z=10.3,l=15.95,ind=0)
 y+=5;p.rule(x,y,p.xr)
 p.draw(x,y+23,t[22],12.2,'Hei',navy)
 y=p.para(y+46,t[23],z=10.75,l=17.35)
 print('鸿蒙末行',round(y-17.35))
