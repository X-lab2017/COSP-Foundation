from boot import *
pairs={}
digits='〇一二三四五六七八九'
for ent in re.split(r'(?m)^(?=\d+\|)',Path('deep/pairs').read_text().strip())[1:]:
 s,*ls=ent.strip().splitlines();data=s.split('|')
 pairs[int(data[0])]=(data,ls[:ls.index('@')],ls[ls.index('@')+1:])
def insert(n,new,REF,queue):
 d=pairs[n][0];key='ess'+str(n)
 hd='对读'+digits[n]+'　'+d[1]
 left=new(hd,'map',True); right=new(hd,'map',True)
 left.own(key,hd+'　'+d[2],3);right.own(key+'b')
 REF[key]=int(left.folio);REF[key+'b']=int(right.folio)
 queue.append(('ess',n,left,right))
def frontguide(pg,REF):
 p=pg[8];x=p.x
 loose(p,68,'从开源看创新')
 tx=json.loads(Path('deep/front.json').read_text())
 for z in [12.04,11.92,11.8,11.68,11.55]:
  n=sum(len(wrap(s,z,M,'Song',2*z)) for i,s in enumerate(tx) if i!=3)
  l=min(z*1.80,(679-116-5*4.5-62)/(n-1))
  if l/z>1.60:break
 y=paras(p,x,116,tx[:3],M,z,l,4.5)+19
 p.band(x,y,M,44,warm)
 p.fit(p.mid,y+26,tx[3],12.35,M-23,'Bold',navy,'c')
 y=paras(p,x,y+66,tx[4:],M,z,l,4.5)
 print('frontguide',z,l,y)
 p=pg[9];x=p.x
 loose(p,68,'九章对读')
 p.draw(x,108,'同一件事，换一个位置看，有时会得出很不一样的判断。',11.75,'Song',muted)
 y=149
 for n,(d,ls,rs) in pairs.items():
  if n in (1,4,7):
   p.bar(y,['第一篇　国家战略','第二篇　企业与产业','第三篇　中国实践与共同治理'][(n-1)//3]);y+=33
  key='ess'+str(n)
  p.draw(x,y,digits[n],10.7,'Hei',accent)
  p.draw(x+29,y,d[2],12.55,'Bold',navy)
  p.draw(p.xr,y,str(REF[key])+'—'+str(REF[key]+1),10.8,'Bold',navy,'r')
  p.link((x,y-14,p.xr,y+21),key)
  y+=36
  if n%3==0:y+=21
 p.bar(625,'读原始材料')
 for i,(title,n) in enumerate([('维护者名单',3),('表决办法',7),('带教调查',9)]):
  xx=x+i*146;key='read'+str(n)
  p.draw(xx,661,title,11.25,'Song',ink);p.draw(xx+107,661,str(REF[key]),10.75,'Bold',navy,'r')
  p.link((xx-4,646,xx+108,668),key)
def head(p,n,d,j):
 x=p.x
 p.draw(x,64,'对读'+digits[n],10.6,'Hei',accent,sp=1.3)
 p.draw(x+57,64,d[1],10.6,'Light',muted,sp=.4)
 p.rule(x,76,p.xr); p.rule(x,76,x+35,accent,1.15)
 p.fit(x,111,d[j],20.1,M,'Bold',navy)
def mark(p,x,y,filled=True,c=accent):
 circle(p,x,y,3,c,1,c if filled else paper)
def graph(p,n,d):
 x=p.x
 p.fit(x,145,d[4],10.3,M,'Hei',navy)
 # All drawings are live vector shapes with searchable labels.
 y=157
 if n==1:
  for i,(name,ls) in enumerate([('成果',['教学设计','“果壳”处理器','可能的后续设计']),('人才',['五位本科生','研制“果壳”','参加“香山”研制'])]):
   yy=y+i*67;p.band(x,yy,M,57,[blue,warm][i])
   p.draw(x+12,yy+31,name,10.5,'Hei',navy)
   p.rule(x+93,yy+18,x+223,navy,.85)
   if i:p.rule(x+223,yy+18,x+352,navy,.85)
   else:
    for j in range(16):p.rule(x+223+8*j,yy+18,x+227+8*j,muted,.65)
   for j,(v,dx) in enumerate(zip(ls,[93,223,352])):
    mark(p,x+dx,yy+18,i or j<2);p.draw(x+dx,yy+41,v,10.5,'Song',ink,'c')
  return y+125
 if n==2:
  for i in range(2):
   xx=x+i*216
   p.band(xx,y,203,137,[blue,warm][i])
   p.draw(xx+101,y+20,['同一支维护队伍','两支队伍可独立维护'][i],10.4,'Hei',navy,'c')
   for j in range(2):
    a=xx+54+j*94;b=a if i else xx+101
    p.line((b,y+50),(a,y+78),muted,.83)
    p.line((a,y+78),(xx+101,y+107),muted,.83)
   for j in range(2):
    a=xx+54+j*94;b=a if i else xx+101
    mark(p,a,y+78,True,navy)
    p.draw(a+(10 if j else -10),y+82,['甲厂','乙厂'][j],10.25,'Song',ink,'l' if j else 'r')
    if i or j==0:
     mark(p,b,y+50,True,accent)
     p.draw(b,y+41,['甲组','乙组'][j] if i else '维护组',10.1,'Song',ink,'c')
   mark(p,xx+101,y+107,True,accent)
   p.draw(xx+101,y+126,'用户',10.2,'Song',ink,'c')
  return y+137
 if n==3:
  for i,nums in enumerate([[[6,0,6],[0,4,4],[6,4,10]],[[2,4,6],[4,0,4],[6,4,10]]]):
   xx=x+i*216
   p.fit(xx+101,y+12,['各自在本地合作','八次跨地合作'][i],10.8,190,'Hei',navy,'c')
   p.band(xx,y+22,203,24,blue)
   for j,txt in enumerate(['参与者','甲项目','乙项目','合计']):p.draw(xx+[32,81,131,179][j],y+38,txt,9.75,'Hei',navy,'c')
   for a,row in enumerate(nums):
    yy=y+46+a*28
    p.draw(xx+32,yy+18,['甲地','乙地','合计'][a],10.2,'Light',muted,'c')
    for j,num in enumerate(row):
     hi=a!=j and max(a,j)<2
     if hi:p.band(xx+[81,131][j]-24,yy,48,28,warm)
     p.draw(xx+[81,131,179][j],yy+18,str(num),11.6,'Bold' if hi else 'Song',accent if hi else navy,'c')
    p.rule(xx,yy+28,xx+203)
  return y+130
 if n==4:
  tx=x+30
  for v in (0,20,40,60,80,100):
   yy=y+118-v
   p.draw(x+20,yy+3,str(v),9,'Light',muted,'r')
   p.rule(tx,yy,tx+314,hair,.38)
  for i in range(9):
   xx=tx+i*39.25
   p.draw(xx,y+134,str(i),9.3,'Light',muted,'c')
   for j,colr in enumerate([navy,accent]):
    yy=y+118-([12*i,40+4*i][j])
    if i:p.line((xx-39.25,yy+[12,4][j]),(xx,yy),colr,1.45)
    circle(p,xx,yy,2.45,colr,.65,colr if j==0 else paper)
  p.draw(x+6,y+4,'累计工时',8.9,'Light',muted)
  p.draw(x+355,y+25,'自行维护',10.1,'Hei',navy)
  p.draw(x+355,y+49,'共同维护',10.1,'Hei',accent)
  p.draw(x+355,y+134,'更新次数',9,'Light',muted)
  mark(p,tx+196.25,y+58,False);p.draw(tx+159,y+39,'第五次持平',9.45,'Hei',accent,'c')
  return y+144
 if n==5:
  for i,(title,v,note) in enumerate([('每种软件重做一次','41.5 亿美元','每种软件的开发成本只算一次'),('每家按照所用软件重做','8.8 万亿美元','同一软件可在多家企业重复计入')]):
   xx=x+i*216;p.band(xx,y,203,111,[blue,warm][i])
   p.draw(xx+101,y+24,title,11,'Hei',navy,'c')
   p.draw(xx+101,y+61,v,19.4,'Bold',navy if not i else accent,'c')
   p.draw(xx+101,y+90,note,9.75,'Light',ink,'c')
  p.draw(x,y+132,'资料据霍夫曼等的研究。两数都是重置成本的估计，不能相加。',9.5,'Song',muted)
  return y+139
 if n in (6,7):
  data=[('3 月 1 日','Dart Code','用户报告按键运行时的错误'),('3 月 3 日','Flutter','改变一项条件，重现错误'),('3 月 4 日','Flutter','改动、审查与合并')] if n==6 else [('当日','会议决定','暂缓纳入这一项改动'),('事后','试验记录','旧设备出了什么问题，怎样重现'),('下次','复议约定','条件有何变化，谁可以提请复查')]
  p.line((x+70,y+17),(x+70,y+101),hair,1.2)
  for i,(tm,nm,msg) in enumerate(data):
   y0=y+22+i*42
   p.draw(x,y0,tm,10.45,'Bold',accent);mark(p,x+70,y0-4)
   p.draw(x+89,y0,nm,10.1,'Hei',navy)
   p.draw(x+215,y0,msg,10.25,'Song',ink)
   if i<2:p.rule(x+89,y0+16,p.xr)
   if n==6:
    url=['https://github.com/Dart-Code/Dart-Code/issues/5942','https://github.com/flutter/flutter/issues/183170','https://github.com/flutter/flutter/pull/183228'][i]
    p.page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(x,y0-15,p.xr,y0+7),'uri':url})
  return y+123
 if n==8:
  rows=[['传送办法','甲地近处','乙地远处','两地合计','各占一半时'],['第一种','10 / 10','54 / 90','64 / 100','80 / 100'],['第二种','81 / 90','5 / 10','86 / 100','70 / 100']]
  p.band(x,y,M,31,blue)
  for i,row in enumerate(rows):
   for j,v in enumerate(row):
    p.draw(x+(j+.5)*M/5,y+20+i*33,v,10.45,'Hei' if not i else 'Bold' if j>=3 else 'Song',navy if j!=3 else accent,'c')
   p.rule(x,y+31+i*33,p.xr)
  p.draw(x,y+118,'末列是假定近、远两处各试五十次，按原来各处的比例估算。',9.7,'Song',muted)
  return y+125
 if n==9:
  p.draw(x,y+12,'确知与可能主持过新工作的人数',9.8,'Light',muted)
  p.draw(p.xr,y+12,'实色为已知人数，浅色为尚未回信人数',9.1,'Light',muted,'r')
  for i,(r,count) in enumerate([(60,24),(90,27)]):
   yy=y+29+i*45;a=x+120
   p.draw(x,yy+13,['甲班','乙班'][i],10.55,'Hei',navy)
   p.draw(x+36,yy+13,str(r)+' 人回信',9.85,'Light',muted)
   p.band(a,yy,280,15,tint);p.band(a,yy,2.8*count,15,navy);p.band(a+count*2.8,yy,2.8*(100-r),15,'c5d7e3')
   p.draw(a+count*2.8-3,yy+30,str(count),9.6,'Bold',navy,'r')
   p.draw(a+(count+100-r)*2.8+3,yy+30,str(count+100-r),9.6,'Bold',accent)
  return y+114
def renderextra(kind,n,l,r):
 d,ls,rs=pairs[n]
 head(l,n,d,2);head(r,n,d,3)
 j=next(j for j,v in enumerate(ls) if v.startswith('#'))
 for z in [12.05,11.98,11.85,11.7,11.55,11.4,11.25]:
  ni=sum(len(wrap(v,z,M,'Song',2*z)) for v in ls if v[0]!='#')
  ld=min(z*1.85,(678-148-(len(ls)-3)*5-51)/(ni-2))
  if ld>1.6*z:break
 y=paras(l,l.x,148,ls[:j],M,z,ld,5)
 l.draw(l.x,y+26,ls[j][1:],12.5,'Hei',navy)
 y=paras(l,l.x,y+51,ls[j+1:],M,z,ld,5)
 start=graph(r,n,d)+39
 z2,ld2,nl=fitgroup(rs,M,670-start,hi=12.02,lo=10.3,s=1.64,gap=5.2)
 last=paras(r,r.x,start,rs,M,z2,ld2,5.2)
 print('essay',n,l.folio,round(z,2),round(y),round(z2,2),round(last))
records=json.loads(Path('deep/records.json').read_text())
def putrecord(n,new,REF,queue):
 key='read'+str(n);hd='读原始材料　'+records[str(n)][0]
 p=new(hd,lect[n*3-1] if n!=7 else 110,True)
 p.own(key,hd,4)
 REF[key]=int(p.folio)
 queue.append(('read',n,p))
def record(n,p):
 t=records[str(n)];x=p.x
 p.block(63,'读原始材料',t[0])
 p.fit(p.xr,63,t[1]+'　·　'+{3:'2024 年 11 月，中文节录',7:'两组票数均为设例',9:'维护者调查第 34 题'}[n],9.5,M-110,'Light',muted,'r')
 for j in range(2):
  xx=x+(M/2+5)*j
  p.band(xx,119,M/2-5,84,blue if not j else warm)
  for i,line in enumerate(t[3+j]):
   p.fit(xx+14,141+i*23,line,11 if i==0 else 10.8,M/2-30,'Hei' if i==0 else 'Song',navy if j==0 else accent if not i else ink)
 top=249
 for z in [12.19,12.05,11.85,11.7,11.55,11.4,11.25,11.1,10.95]:
  total=sum(len(wrap(txt,z,M,'Song',z*2))for txt in t[6:8]+t[9:11])
  l=min(22.2,(670-top-79-6)/(total-1))
  if l>1.6*z:break
 p.draw(x,top,t[5],12.15,'Hei',navy)
 stop=paras(p,x,top+26,t[6:8],M,z,l,3)
 p.draw(x,stop+27,t[8],12.15,'Hei',navy)
 stop=paras(p,x,stop+53,t[9:11],M,z,l,3)
 print('record',n,z,l,stop)
 p.page.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(p.xr-214,51,p.xr,70),'uri':t[12]})
