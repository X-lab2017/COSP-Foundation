from boot import *
def make_routes(new,REF,queue,notes):
 p=new('循题查阅','toc',True)
 REF['paths']=int(p.folio)
 p.own('paths','循题查阅　从一个问题读通三篇',2)
 queue.append(('routes',p,notes))
def routes(p,notes):
 tx=json.loads(Path('deep/routes.json').read_text())
 x=p.x
 p.block(62,'循题查阅','从一个问题读通三篇')
 for j,nm in enumerate(['国家战略','企业与产业','中国实践与共同治理']):
  xx=x+j*M/3
  p.band(xx,135,M/3-.45,22,blue)
  p.draw(xx+7,150,nm,10.6,'Hei',navy)
 for i,(topic,s,*terms) in enumerate(tx):
  y=191+84*i
  p.draw(x,y,str(i+1).zfill(2),10.3,'Bold',accent)
  p.fit(x+25,y,topic,12.05,M-25,'Hei',navy)
  p.fit(x,y+20,s,10.65,M,'Song',ink)
  for j,term in enumerate(terms):
   xx=x+j*M/3
   n=next(n for (k,t),n in notes.items()if t==term and prev(k,parts)==parts[j])
   p.draw(xx+6,y+44,term,10.15,'Light',muted)
   p.draw(xx+M/3-9,y+44,str(n),10.35,'Bold',accent,'r')
   p.link((xx,y+28,xx+M/3-.7,y+49),'n'+str(n))
  p.rule(x,y+58,p.xr)
