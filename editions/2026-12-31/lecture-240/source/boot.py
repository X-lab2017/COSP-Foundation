from plan import *
from sample import *
import sample as S
U=u
def clean(v):return plain(v).replace('**','')
def topic(k):
 t=U[k]
 return (t[0],t[1],t[2]) if k<57 or k>=104 else (t[1],t[0],t[2])
def fitgroup(text,width,high,hi=11.9,lo=9.65,s=1.60,f='Song',ind=2,gap=2.5):
 for i in range(round((hi-lo)*20)+1):
  z=hi-i*.05
  ls=sum(len(wrap(v,z,width,f,z*ind)) for v in text)
  ld=(high-gap*(len(text)-1))/max(ls-1,1)
  if ld>=s*z:break
 return z,min(z*1.782,ld),ls
def paras(p,x,y,tx,w,z,l,gap=2.5,ind=2,c=ink):
 for s in tx:y=p.para(y,s,x=x,w=w,z=z,l=l,ind=ind,c=c)+gap
 return y-l-gap
