// 役判定（画面と update.py の両方で使う）
const yn=t=>t>50?(t-50)*10+5:t,yterm=t=>t>40||t%10==1||t%10==9;
const doraNext=i=>{i=yn(i);return i<40?i-i%10+i%10%9+1:i<45?41+(i-40)%4:45+(i-44)%3};
function splits(c){const t=Object.keys(c).map(Number).find(k=>c[k]>0);if(!t)return[[]];const out=[];
for(const [k,a] of [['k',[t,t,t]],['s',[t,t+1,t+2]]]){if(k=='s'&&(t>40||t%10>7))continue;const d={...c};if(a.every(x=>d[x]-->0))splits(d).forEach(r=>out.push([{k,t},...r]))}return out}
function evalWin(x){const h=x.h.map(yn),w=yn(x.w),all=[...h,...x.m.flatMap(m=>m[0].map(yn))],menzen=x.m.every(m=>!m[1]),c={};h.forEach(t=>c[t]=(c[t]||0)+1);
const suits=new Set(all.map(t=>t/10|0)),base=[];
if(x.double)base.push(['ダブリー',2]);else if(x.riichi)base.push(['立直',1]);
for(const [f,n] of [[x.ippatsu,'一発'],[x.tsumo&&menzen,'門前清自摸和'],[x.rinshan,'嶺上開花'],[x.chankan,'槍槓'],[x.last&&!x.rinshan,x.tsumo?'海底撈月':'河底撈魚']])if(f)base.push([n,1]);
const color=y=>{if(all.every(t=>!yterm(t)))y.push(['タンヤオ',1]);if([...suits].filter(s=>s<4).length==1)y.push(suits.has(4)?['ホンイツ',menzen?3:2]:['清一色',menzen?6:5]);if(all.every(yterm)&&suits.has(4)&&suits.size>1)y.push(['混老頭',2])};
const man=[];if(x.first)man.push([x.seat?'地和':'天和',13]);if(all.every(t=>t>40))man.push(['字一色',13]);if(all.every(t=>t<40&&yterm(t)))man.push(['清老頭',13]);if(all.every(t=>[32,33,34,36,38,46].includes(t)))man.push(['緑一色',13]);
const cand=[];
if(!x.m.length){if([11,19,21,29,31,39,41,42,43,44,45,46,47].every(t=>c[t]))man.push(['国士無双',13]);
 if(Object.values(c).length==7&&Object.values(c).every(v=>v==2)){const y=[['七対子',2]];color(y);cand.push(y)}}
for(const pt in c){if(c[pt]<2)continue;const d={...c};d[pt]-=2;const pair=+pt;
 for(const sp of splits(d)){const G=[...sp.map(g=>({...g})),...x.m.map(([t,open])=>{const a=t.map(yn).sort();return{k:a[0]==a[1]?'k':'s',t:a[0],open,meld:1,kan:t.length==4}})];
  if(G.length!=4)continue;
  const places=G.filter(g=>!g.meld&&(g.k=='k'?g.t==w:w>=g.t&&w<=g.t+2));if(pair==w)places.push(null);
  for(const wg of places){const y=[],S=G.filter(g=>g.k=='s'),K=G.filter(g=>g.k=='k'),has=t=>K.some(g=>g.t==t),seq=t=>S.filter(g=>g.t==t).length;
   for(const [t,n] of [[45,'白'],[46,'發'],[47,'中']])if(has(t))y.push(['役牌 '+n,1]);
   if(has(41+x.round))y.push(['場風',1]);if(has(41+x.seat))y.push(['自風',1]);
   if(menzen&&!K.length&&pair<45&&pair!=41+x.round&&pair!=41+x.seat&&wg&&((w==wg.t&&wg.t%10!=7)||(w==wg.t+2&&wg.t%10!=1)))y.push(['平和',1]);
   const dup=[...new Set(S.map(g=>g.t))].reduce((a,t)=>a+(seq(t)/2|0),0);if(menzen&&dup)y.push(dup>1?['二盃口',3]:['一盃口',1]);
   if([1,2,3,4,5,6,7].some(v=>seq(10+v)&&seq(20+v)&&seq(30+v)))y.push(['三色同順',menzen?2:1]);
   if([1,2,3,4,5,6,7,8,9].some(v=>has(10+v)&&has(20+v)&&has(30+v)))y.push(['三色同刻',2]);
   if([10,20,30].some(s=>seq(s+1)&&seq(s+4)&&seq(s+7)))y.push(['一気通貫',menzen?2:1]);
   if(K.length==4)y.push(['対々和',2]);
   const an=K.filter(g=>!g.open&&!(g==wg&&!x.tsumo)).length,kan=G.filter(g=>g.kan).length;
   if(an==3)y.push(['三暗刻',2]);if(kan==3)y.push(['三槓子',2]);
   if(S.length&&yterm(pair)&&G.every(g=>yterm(g.t)||(g.k=='s'&&g.t%10==7)))y.push(all.some(t=>t>40)?['チャンタ',menzen?2:1]:['ジュンチャン',menzen?3:2]);
   const dr=K.filter(g=>g.t>=45).length,wd=K.filter(g=>g.t>40&&g.t<45).length;
   if(dr==2&&pair>=45)y.push(['小三元',2]);if(dr==3)man.push(['大三元',13]);
   if(wd==4)man.push(['大四喜',13]);else if(wd==3&&pair>40&&pair<45)man.push(['小四喜',13]);
   if(an==4)man.push(['四暗刻',13]);if(kan==4)man.push(['四槓子',13]);
   color(y);cand.push(y)}}}
const single=[...suits];if(!x.m.length&&single.length==1&&single[0]<4&&[1,2,3,4,5,6,7,8,9].every(v=>(c[single[0]*10+v]||0)>=(v==1||v==9?3:1)))man.push(['九蓮宝燈',13]);
if(man.length)return[...new Map(man)].map(a=>[a[0],13]);
const sum=y=>y.reduce((a,b)=>a+b[1],0),out=[...base,...(cand.sort((a,b)=>sum(b)-sum(a))[0]||[])];
const count=ind=>ind.reduce((a,i)=>a+all.filter(t=>t==doraNext(i)).length,0),red=[...x.h,...x.m.flatMap(m=>m[0])].filter(t=>t>50).length;
for(const [n,v] of [['ドラ',count(x.dora)],['赤ドラ',red],['裏ドラ',x.riichi?count(x.ura):0]])if(v)out.push([n,v]);return out}
if(typeof require!='undefined'&&typeof module!='undefined'&&require.main===module){const fs=require('fs'),f='data/mleague/index.json',idx=JSON.parse(fs.readFileSync(f)),ctx=JSON.parse(fs.readFileSync(0));
let bad=0,tot=0;for(const g of idx)g.rounds.forEach((r,j)=>{const names=new Set();for(const x of ctx[g.id][j]){const y=evalWin(x),han=y.reduce((a,b)=>a+b[1],0),m=x.score.match(/符(\d+)飜/);if(m){tot++;bad+=+m[1]!=han}y.forEach(a=>names.add(a[0]));if(x.score.includes('役満'))names.add('役満')}r[1]=[...names];r[2]=names.has('役満')});
fs.writeFileSync(f,JSON.stringify(idx));console.log('翻数の照合',tot,'件中 不一致',bad)}
