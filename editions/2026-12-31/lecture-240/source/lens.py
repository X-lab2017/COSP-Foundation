from boot import *
zh='〇一二三四五六七八九'
lens=json.loads(Path('deep/lens.json').read_text())
def make_lens(new,REF,queue):
 for i,(desc,tx) in enumerate(lens,1):
  key='lens' if i==1 else 'lens'+str(i)
  p=new('再论开源　从协作网络看创新','toc',True)
  if i==1:
   p.own('lens','再论开源　从协作网络看创新',1)
   p.own('lens1','一　'+desc[0],2,69)
  else:p.own(key,zh[i]+'　'+desc[0],2)
  REF[key]=int(p.folio)
  queue.append(('lens',i,p,desc,tx))
def displaylens(i,p,desc,tx):
 x=p.x
 p.draw(x,62,'再论开源',10.6,'Hei',accent,sp=1.2)
 if i==1:p.draw(x+63,62,'从协作网络看创新',10.6,'Light',muted)
 if i in (2,3):p.fit(p.xr,62,desc[1],10,M-190,'Light',muted,'r')
 p.rule(x,74,p.xr);p.rule(x,74,x+46,accent,1.25)
 p.fit(x,110,zh[i]+'　'+desc[0],18.45,M,'Bold',navy)
 start=152;stop=672
 z,l,count=fitgroup(tx,M,stop-start,hi=12.10,lo=10.7,s=1.61,gap=4.0)
 y=paras(p,x,start,tx,M,z,l,4.0)
 print('lens',i,round(y),z,l)
