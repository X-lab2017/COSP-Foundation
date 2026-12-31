'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const file=fs.readFileSync(__dirname+'/experiments.html','utf8')
const ids={},document={getElementById(id){return ids[id]??={setAttribute(){}}}}
const src=Array.from(file.matchAll(/<script>(.*?)<\/script>/gs),s=>s[1]).join('\n')
eval(src+`
for(let i=0;i<4;i++){
 $('tab'+i).onclick();
 console.log(i,$('answer').textContent,$('why').textContent.slice(0,40));
 $('toggle').onclick();console.log('alt',$('answer').textContent);
 $('reset').onclick();
}
for(let x=0;x<=4;x++)assert.ok(calc(0,[x]).graph.includes((2*x)+' 次'));
let num=0;
for(let f=0;f<=96;f+=4)for(let u=1;u<=20;u++)for(let c=0;c<=20;c++)for(let w=0;w<=8;w++)
{
 const first=u>c?w+Math.floor(f/(u-c))+1:null;
 if(first){assert.ok(f+w*u+(first-w)*c<first*u);assert.ok(f+w*u+(first-1-w)*c>=(first-1)*u)}
 let total=f;
 for(let t=1;t<=20;t++){
  total+=t<=w?u:c;let k=total-u*t;
  assert.ok((k<0)===(first!==null&&first<=t));
  if(t===6){let r=calc(1,[f,u,c,w,t]);assert.ok(r.answer.includes(k===0?'相同':(k>0?'多用':'节省')))}
  num++;
 }
}
for(let x=0;x<=10;x++)for(let p=0;p<=100;p+=5){
 let r=calc(2,[p,x]);let y=100*p+60*(100-p)-90*p-10*x*(100-p);assert.ok(r.answer.includes(y===0?'打平':y>0?'第一种':'第二种'));num++}
for(let a=0;a<=40;a++)for(let an=0;an<=40-a;an++)for(let b=0;b<=10;b++)for(let bn=0;bn<=10-b;bn++){
 const aa=a+24,bb=b+27;let min=aa-(37-bn),max=64-an-bb;
 let result=calc(3,[a,an,b,bn]);let s=min>0?'甲班人数':max<0?'乙班人数':min===0&&max===0?'相等':min===0?'甲班至少':max===0?'乙班至少':'还不能';
 assert.ok(result.answer.includes(s));num++;
}
console.log('verified scenarios',num+5)
`)
