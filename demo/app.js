'use strict';
const keys=['market','window','cutoff','buffer','training','cover'], $=id=>document.getElementById(id);
const USD=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2});
const money=c=>USD.format(c/100), pct=p=>p.toFixed(2)+'%';
const nth=(node,val)=>{node.textContent=val;return node};
const desc={market:'Issue scope',window:'Holdout weeks',cutoff:'Notice cutoff',buffer:'Posting buffer',training:'Calibration window',cover:'Nominal interval'};
let current, baseline, plotRows;
function calculate(rows) {
 const a=rows.reduce((z,[actual,cal,,fit,lo,hi])=>[z[0]+Math.abs(actual-fit),z[1]+fit-actual,z[2]+(actual>=lo&&actual<=hi),z[3]+Math.abs(actual-cal)],[0,0,0,0]);
 return [a[0]/rows.length,a[1]/rows.length,100*a[2]/rows.length,a[3]/rows.length];
}
const series=[['realized_usd',0],['calendar_usd',1],['notice_adjusted_usd',2],['calibrated_usd',3],['lower_usd',4],['upper_usd',5]];
function render(control) {
 const setting=Object.fromEntries(keys.map(k=>[k,$(k).value]));
 const all=evidence[[setting.cutoff,setting.buffer,setting.market,setting.training,setting.cover].join('|')];
 plotRows=all.slice(78-Number(setting.window)); const result=calculate(plotRows);
 if(!baseline)baseline=result;
 const prev=control==='reset'?current:control?current:null;
 const format=[money,money,pct,money], titles=['Calibrated weekly MAE','Calibrated average weekly bias','Observed interval coverage','Calendar weekly MAE'];
 $('metrics').replaceChildren(...titles.map((t,i)=>{const div=document.createElement('div'), d=nth(document.createElement('dt'),t), now=format[i](result[i]);const old=prev&&format[i](prev[i]);const v=nth(document.createElement('dd'),!old?now:old===now?now+' · unchanged':old+' → '+now);div.append(d,v);return div;}));
 $('status').textContent=control==='reset'?'Baseline restored · comparing with the last displayed state.':control?((control==='market'||control==='window'?'Scope filter':'Forecast scenario')+' · '+desc[control]+': '+$(control).selectedOptions[0].textContent+' · previous display → current.'): 'Baseline · all issues, 78 holdout weeks, 2-day notice cutoff and 90% nominal interval.';
 $('traceNote').textContent=plotRows.length+' weekly observations · latest realized '+money(plotRows.at(-1)[0])+' · latest calibrated forecast '+money(plotRows.at(-1)[3])+'.';
 current=result;
 draw(plotRows);
 $('ledger').replaceChildren(...plotRows.slice(-5).map((r,i)=>{const tr=document.createElement('tr');[256+i,money(r[0]),money(r[3]),money(r[4])+' to '+money(r[5])].forEach(x=>tr.append(nth(document.createElement('td'),x)));return tr;}));
}
function draw(rows) {
 const ns='http://www.w3.org/2000/svg', box=$('plot');
 const W=Math.max(290,Math.round(box.clientWidth)),H=260,L=54,R=12,T=13,B=31;
 const v=rows.flatMap(r=>[r[0],r[1],r[3],r[4],r[5]]), mn=Math.min(...v),mx=Math.max(...v), pad=(mx-mn||10000)*.05;
 const min=mn-pad,max=mx+pad,x=i=>L+i*(W-L-R)/(rows.length-1),y=z=>T+(max-z)*(H-T-B)/(max-min);
 function el(name,attrs,word) {const n=document.createElementNS(ns,name);Object.entries(attrs).forEach(([k,val])=>n.setAttribute(k,val));if(word)n.textContent=word;return n}
 const svg=el('svg',{viewBox:`0 0 ${W} ${H}`,role:'img','aria-label':'Weekly cash in USD, comparing realized, calendar and calibrated forecasts with uncertainty interval'});
 const pts=c=>rows.map((r,i)=>[x(i),y(r[c])]);
 for(let i=0;i<4;i++) {const val=min+i*(max-min)/3, gy=y(val);svg.append(el('line',{x1:L,y1:gy,x2:W-R,y2:gy,stroke:'#e7d8eb'}),el('text',{x:L-4,y:gy+4,'text-anchor':'end','font-size':11,fill:'#59356a'},'$'+(val/1e8).toFixed(2)+'M'));}
 const area=pts(5).concat(pts(4).reverse()).map(j=>j.join(',')).join(' ');
 svg.append(el('polygon',{points:area,fill:'#dcc6e7'}));
 for(const [c,color,width,dash] of [[1,'#59356a',1,'3 3'],[3,'#185e61',2,'0'],[0,'#a03b55',1.8,'0']])svg.append(el('polyline',{points:pts(c).map(j=>j.join(',')).join(' '),fill:'none',stroke:color,'stroke-width':width,'stroke-dasharray':dash}));
 for(const i of [0,Math.floor((rows.length-1)/2),rows.length-1])svg.append(el('text',{x:x(i),y:H-9,'text-anchor':i===0?'start':i===rows.length-1?'end':'middle','font-size':11,fill:'#59356a'},'Week '+(261-rows.length+i)));
 box.replaceChildren(svg);
}
window.addEventListener('resize',()=>{if(plotRows)draw(plotRows);});
$('controls').addEventListener('change',e=>render(e.target.id));
$('controls').addEventListener('reset',e=>{e.preventDefault();keys.forEach(k=>$(k).selectedIndex=0);render('reset');});
$('export').onclick=()=>{
 const csv=['week,'+series.map(x=>x[0]).join(','),...plotRows.map((r,i)=>[261-plotRows.length+i,...series.map(([,k])=>(r[k]/100).toFixed(2))].join(','))].join('\n')+'\n';
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='coupon-cash-forecast.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),500);
};
render();
