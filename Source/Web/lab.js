import { WebGLRenderer } from 'three'
import { load, data } from './geometry.js'
import { model } from './model.js'
import { location as locate } from './locator.js'
import { setup } from './bench.cjs'
import { $, limit, pad } from './common.js'
const RAD=180/Math.PI
const scenes=[
 [69,'动力总成','双孔梁下方的横轴通向左右两端','总成'],
 [12,'双孔梁与电机','从机背看 · 传动轴位于铝梁下方','在机位置'],
 [78,'电机减速组','22 / 50 齿与 18 / 70 齿 · 两级减速','电机'],
 [13,'动力蜗杆','单头蜗杆驱动 40 齿轮，带动横轴','蜗杆'],
 [17,'摆臂与限位','横轴末端 · 活动触点随预设角变化','摆臂'],
 [66,'穿板取力','横轴另一路先经过 40 / 40 齿轮副','穿板轮'],
 [68,'两路输出','穿板轮至 D05 与 D07 · 隐藏路径为推定','分流'],
 [15,'D05 差速器','行星架固定 · 两端轮相对反向转动','差速器'],
 [10,'同轴内外轴','内轴带动球架，外管带动球面轮系','同轴轴系'],
 [9,'球心锥齿轮','径向输入驱动极轴 · 齿数按功能推定','球心'],
 [1,'开盖观察','机背朝向观察者 · 以右下角的正面图定位','开盖'],
 [0,'面板读数','显示机构按轴角随动，未计入台架负载','整机']
]
const trials={
 nominal:['12 V   ·   74° 往返','1.50 秒接通电机。摆臂触及上限后停机，32 秒换向。拖到换向前后，比较球架与极轴的起动时刻。'],
 lower:['12 V   ·   36° 短行程','减小预设角，摆臂更早触及活动限位。换向命令在 17 秒发出。'],
 middle:['12 V   ·   55° 中行程','预设角 55°，22 秒换向。可以与长行程比较球架和摆臂的角差。'],
 early:['12 V   ·   提前换向','同一传动链改为 17 秒换向。摆臂尚未到达 74° 就开始回程。'],
 drag70:['电机阻尼   ·   0.7 倍','减小转子等效阻尼，电机达到更高的稳态转速，摆臂更早到达上限。'],
 drag130:['电机阻尼   ·   1.3 倍','增大转子等效阻尼，到 32 秒时摆臂仍差一点才到上限。'],
 load4:['球架负载   ·   4 倍','将球架附加黏性阻尼从 0.1 调到 0.4 N·m·s。其他条件不变。'],
 off:['零输入   ·   0 V','不向电机供电。各轴静止，可检查画面和曲线是否存在预设的假运动。'],
 open96:['断开   ·   电机小齿轮','撤去电机端 22 齿轮。转子空转，减速组、摆臂与球架均保持静止。',78,'LM0  ·  pinion  ·  22T'],
 open98:['断开   ·   动力蜗杆','撤去动力蜗杆的齿面接触。电机和减速组能转，横轴及摆臂保持静止。',13,'TR  ·  power worm 1S'],
 open01:['断开   ·   穿板轮','撤去穿板 40 齿轮。摆臂仍可随横轴转动，D05、D07 及球架不再获得输入。',66,'S  ·  40T'],
 half_dt:['步长验证   ·   9 600 Hz','步长缩短至一半。与 4 800 Hz 的标称行程比较两端到达时刻。'],
 quarter_dt:['步长验证   ·   19 200 Hz','步长缩短至四分之一。角度与到达时刻收敛不代表瞬时冲击力已收敛。']
}
const q=new URLSearchParams(location.search)
let key=Object.hasOwn(trials,q.get('run'))?q.get('run'):'nominal'
let cam=scenes.find(s=>s[0]===Number(q.get('view')??-1))||scenes[0]
let stamp=Number(q.get('t')||9),playing=false,speed=1,last=0,track='angle',request=0,changed=true
let meta,engine,src,stage,sceneGroups,vectors,current,total,row,idx,config={},highlight=-1
const col=['#efbe7c','#76ced0','#c0b0ee']
const chart=$('plot'),bg=document.createElement('canvas')
let x0=44,x1=0,y0=13,y1=0,ratio=1,w=0,h=0
const ceil=(x,unit)=>Math.ceil(x/unit)*unit
const num=(x,n=2)=>Math.abs(x)<.5*10**-n?(0).toFixed(n):x.toFixed(n)
const plus=(x,n=2)=>(x>=.5*10**-n?'+':'')+num(x,n)
const drawText=(id,text)=>{if($(id).textContent!==text)$(id).textContent=text}
const at=(v,k)=>v[idx[k]]
function labels(){
 if(track==='diff')return [['球架 − 摆臂',1],['极轴 − 摆臂/16',2]]
 if(track==='drive')return [['电枢电流 · mA',0],['电压 · V（虚线，纵轴读数 ÷ 10）',1]]
 return [['摆臂',0],['球架',1],['极轴 ×16',2]]
}
function series(v){
 let g=v[idx.G]*RAD,t=v[idx.T]*RAD,p=v[idx.P]*RAD
 if(track==='diff')return [g-t,p-t/16]
 if(track==='drive')return [v[2]*1000,v[1]]
 return [t,g,p*16]
}
let ranges=[]
function point(z,i){let [a,b]=ranges[i];return y1-(y1-y0)*(z-a)/(b-a)}
function graphBase(){
 if(!meta)return
 const rect=chart.getBoundingClientRect()
 w=rect.width;h=rect.height;ratio=Math.min(2,window.devicePixelRatio||1)
 if(w<1||h<1)return
 for(let el of [chart,bg]){el.width=Math.ceil(w*ratio);el.height=Math.ceil(h*ratio)}
 const lines=labels()
 $('legend').innerHTML=lines.map(([s,i])=>'<span><i style="background:'+col[i]+'"></i>'+s+'</span>').join('')
 for(let b of document.querySelectorAll('[data-mode]')){b.classList.toggle('active',b.dataset.mode===track);b.setAttribute('aria-pressed',b.dataset.mode===track)}
 const c=bg.getContext('2d');c.scale(ratio,ratio);x1=w-13;y1=h-23
 const mapX=t=>x0+(x1-x0)*t/total
 const pick=t=>vectors.subarray(t,t+meta.columns.length)
 let values=[],pmax=0,qmax=0
 for(let j=0;j<row.count;j++){
  const seq=series(pick((row.start+j)*meta.columns.length));values.push(seq)
  pmax=Math.max(pmax,...seq);qmax=Math.max(qmax,...seq.map(Math.abs))
 }
 let top=track==='angle'?Math.max(20,ceil(pmax+.5,20)):track==='drive'?150:Math.max(3,Math.ceil(qmax))
 let min=track==='angle'?0:-top
 ranges=lines.map((_,i)=>track==='drive'&&i===1?[-15,15]:[min,top])
 c.lineWidth=1
 for(let [a,b,color]of [[1.5,current.t_out_s>0?current.t_out_s:current.reverse_s,'#edbc750c'],[current.reverse_s,current.t_home_s>0?current.t_home_s:total,'#78ced10b']]){
   if(current.voltage_V>0){c.fillStyle=color;c.fillRect(mapX(a),y0,mapX(b)-mapX(a),y1-y0)}
 }
 const rule=(x,y,u,v,color)=>{c.strokeStyle=color;c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke()}
 c.font='11px Consolas,monospace';c.textAlign='right';c.textBaseline='middle'
 const grids=w<480||h<105?2:4
 for(let j=0;j<=grids;j++){
  let value=min+(top-min)*j/grids,y=point(value,0)
  rule(x0,y,x1,y,value===0?'#41515b':'#28343d')
  c.fillStyle='#9dabb7';c.fillText((value%1?value.toFixed(1):value)+(track==='drive'?'':'°'),x0-8,y)
 }
 c.textAlign='center'
 const count=Math.max(2,Math.floor((w-53)/86)),dt=[1,2,4,5,8,10,12,15,16,20,25,30,32].find(a=>a>=total/count)||32
 for(let j=0;j<=total;j+=dt){
  const x=mapX(j);rule(x,y0,x,y1,'#25313a');c.fillStyle='#9aa9b4'
  c.fillText(j+'s',x,h-9)
 }
 c.setLineDash([3,4])
 for(const t of [1.5,current.t_out_s,current.reverse_s,current.t_home_s])if(t>0)rule(mapX(t),y0,mapX(t),y1,'#879bac85')
 c.setLineDash([]);c.lineWidth=1.7;c.lineJoin='round'
 for(let j=0;j<lines.length;j++){
  c.beginPath();c.strokeStyle=col[lines[j][1]]
  if(track==='drive'&&j===1)c.setLineDash([4,4])
  values.forEach((v,i)=>{const x=mapX(i/60),y=point(v[j],j);if(!i)c.moveTo(x,y);else c.lineTo(x,y)})
  c.stroke()
 }
}
function graph(v){
 const c=chart.getContext('2d');c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,chart.width,chart.height);c.drawImage(bg,0,0)
 c.setTransform(ratio,0,0,ratio,0,0)
 let x=x0+(x1-x0)*stamp/total
 c.fillStyle='#e5e9ec';c.fillRect(x-.5,y0-6,1,y1-y0+12)
 const lines=labels()
 series(v).forEach((z,j)=>{
  c.beginPath();c.arc(x,point(z,j),3.1,0,Math.PI*2);c.fillStyle=col[lines[j][1]];c.fill();c.strokeStyle='#122135';c.stroke()
 })
}
function shown(){
 const caption=$('where').lastElementChild
 caption.textContent=locate($('where').firstElementChild,stage.locate(),false)
 $('part').hidden=stage.active===-1
 if(stage.active!==-1)drawText('part',src.nodes[stage.active].n)
}
function tick(){
 const v=engine.pose(key,stamp)
 engine.set(config,v,key)
 const T=at(v,'T')*RAD,G=at(v,'G')*RAD,P=at(v,'P')*RAD
 drawText('rpm',num(v[3]*30/Math.PI,1));drawText('current',num(v[2]*1000,1))
 drawText('tval',num(T)+'°');drawText('gval',num(G)+'°');drawText('pval',num(P,3)+'°')
 drawText('gdiff',plus(G-T)+'°');drawText('pdiff',plus(P-T/16,3)+'°')
 drawText('preset','预设 '+current.limit_deg+'°')
 const mode=Math.sign(v[1]);$('pwm').dataset.phase=mode
 drawText('volts',plus(v[1],0)+' V')
 drawText('state',mode===1?'正向通电':mode===-1?'反向通电':current.voltage_V===0?'无供电':stamp<=1.5?'待机':stamp<current.reverse_s?'到达限位':'摆臂回零')
 $('clock').innerHTML=num(stamp)+' <small>/ '+total.toFixed(0)+' s</small>'
 $('scrub').value=stamp
 graph(v)
 if(stage){stage.draw(1,true);shown()}
}
function pause(flag=true){
 playing=!flag;last=0
 $('playPath').setAttribute('d',playing?'M6 4h3v16H6zM15 4h3v16h-3z':'M6 4L20 12 6 20Z')
 $('play').setAttribute('aria-pressed',String(playing))
 if(playing&&stamp>=total-.0001)stamp=0
 if(playing)ask()
}
function loop(t){
 request=0
 if(playing&&last)stamp=limit(stamp+Math.max(0,(t-last)*.001)*speed,0,total)
 last=t
 if(playing&&stamp>=total)pause()
 if(changed||playing||stamp>=total){changed=false;tick()}else if(stage){stage.draw(1,false);shown()}
 if(playing)ask()
}
function ask(update=false){changed||=update;if(!request&&meta)request=requestAnimationFrame(loop)}
function time(t){pause();stamp=limit(t,0,total);ask(true)}
function view(s){
 if(!s)throw Error('无此工位')
 cam=s;config.View=s[0]
 if(stage)stage.select(-1)
 drawText('name',s[1]);drawText('desc',s[2]);drawText('viewNo','ИНК-2С   /   '+pad(s[0]))
 for(const b of $('views').children){
  let on=+b.dataset.view===s[0];b.classList.toggle('active',on);b.setAttribute('aria-pressed',on)
  if(on&&b.offsetWidth){
   let p=b.parentElement
   if(b.offsetLeft<p.scrollLeft||b.offsetLeft+b.offsetWidth>p.scrollLeft+p.clientWidth)p.scrollLeft=b.offsetLeft-p.clientWidth/2+b.offsetWidth/2
  }
 }
 ask(true)
}
function setCase(newKey,first=false){
 pause()
 key=newKey
 let s=trials[key];row=meta.index[key];total=(row.count-1)/60;current=row.test
 if(!first)stamp=0
 stamp=limit(Number.isFinite(stamp)?stamp:9,0,total)
 $('case').value=key;drawText('story',s[1]);drawText('freq',current.Hz.toLocaleString('en-US')+' Hz')
 $('scrub').max=total
 let events=[['接通',current.voltage_V?1.5:-1],['触及上限',current.t_out_s],['换向',current.voltage_V?current.reverse_s:-1],['摆臂回零',current.t_home_s]]
 $('events').replaceChildren()
 for(let [label,t]of events){
  const b=document.createElement('button')
  b.disabled=t<0;b.innerHTML='<span>'+label+'</span><small>'+(t<0?'—':num(t,3)+' s　›')+'</small>'
  if(t>0)b.onclick=()=>time(Math.min(total,t+.018))
  $('events').appendChild(b)
 }
 if(stage){
  const skip=s[3]?src.nodes.findIndex(n=>n.n===s[3]):-1
  if(s[3]&&skip===-1)throw Error('无法识别断开轮件')
  for(let j=0;j<sceneGroups.length;j++)stage.solver.members[j]=skip<0?sceneGroups[j]:sceneGroups[j].filter(n=>n!==skip)
  if(!first)stage.restore()
 }
 if(s[2]&&(!first||!q.has('view')))cam=scenes.find(x=>x[0]===s[2])
 view(cam);graphBase();ask(true)
}
function wire(){
 $('play').onclick=()=>pause(playing)
 $('case').onchange=e=>setCase(e.target.value)
 $('scrub').oninput=e=>time(+e.target.value)
 $('restart').onclick=()=>time(0)
 $('speed').onchange=e=>speed=+e.target.value
 $('home').onclick=()=>{stage?.select(-1);stage?.home()}
 $('in').onclick=()=>stage?.zoom(1.25);$('out').onclick=()=>stage?.zoom(.8)
 $('where').onclick=()=>view(scenes.find(x=>x[0]===1))
 $('help').onclick=()=>{pause();$('guide').showModal()}
 $('close').onclick=()=>$('guide').close()
 for(let s of scenes){
  const b=document.createElement('button')
  b.dataset.view=s[0];b.textContent=s[3];b.onclick=()=>view(s)
  $('views').appendChild(b)
 }
 for(let [k,e]of Object.entries(trials))$('case').add(new Option(e[0],k))
 for(let b of document.querySelectorAll('[data-mode]'))b.onclick=()=>{track=b.dataset.mode;graphBase();ask(true)}
 addEventListener('keydown',e=>{
  if(!meta||$('guide').open||e.target.matches('input,select')||e.ctrlKey||e.metaKey||e.altKey)return
  if(e.code==='Space'&&!e.target.matches('button')){e.preventDefault();pause(playing)}
  if(e.key==='f'||e.key==='F')stage?.home()
  if(e.key==='Escape')stage?.select(-1)
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();time(stamp+(e.key==='ArrowRight'?1:-1)*(e.shiftKey?1:1/60))}
 })
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
 new ResizeObserver(()=>{stage?.resize();if(meta&&row)graphBase();ask(true)}).observe($('chart'))
}
function mouse(canvas){
 let origin=null
 canvas.addEventListener('pointerdown',e=>{if(e.isPrimary&&e.button===0)origin=[e.clientX,e.clientY]})
 canvas.addEventListener('pointerup',e=>{
  if(origin&&Math.hypot(origin[0]-e.clientX,origin[1]-e.clientY)<4){
   stage.select(stage.pick(e.clientX,e.clientY,e.shiftKey));ask()
  }
  origin=null
 })
 canvas.addEventListener('pointercancel',()=>origin=null)
 canvas.addEventListener('dblclick',()=>{if(stage.active>=0)stage.center(stage.active)})
}
async function start(){
 let host=$('live'),renderer
 for(let n of document.querySelectorAll('main button, main select,main input'))n.disabled=true
 wire()
 $('case').value=key
 const bar=z=>{$('status').style.setProperty('--p',100*z+'%');drawText('progress','正在载入装配 · '+Math.round(z*100)+'%')}
 try{
  renderer=new WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'})
  host.appendChild(renderer.domElement)
 }catch(e){console.warn('WebGL 2 unavailable',e)}
 vectors=new Float32Array(await data('landing'))
 let mesh=null
 if(renderer){
  try{mesh=await load(bar,renderer.capabilities)}
  catch(err){console.warn('Viewer failed, trace available',err)}
 }
 meta=globalThis.AtlasBench
 src=mesh?.src
 if(src){
  Object.assign(config,src.motion.init,{View:cam[0],Manual:true})
  stage=model(host,renderer,src,mesh.packs,mesh.textures,config,()=>ask())
  sceneGroups=stage.solver.members.slice()
  mouse(renderer.domElement);if(q.get('lite')==='1')stage.quality(true)
  $('status').hidden=true
 }else{
  // The traces can also be read on systems without WebGL 2.
  src={motion:{meters:{G:0,North:1},jointVars:Object.fromEntries([...meta.joints,'Travel arm ↻'].map((k,j)=>[k,j+2]))}}
  $('status').innerHTML='<div>未能启动三维视图，仍可查看曲线和读数。<br><a href="../assets/13.jpg">查看电机静帧 ↗</a></div>'
 }
 engine=setup(meta,vectors,src);idx=engine.map
 for(let n of document.querySelectorAll('main button,main select,main input'))n.disabled=false
 setCase(key,true)
 if(q.get('test')==='1'){
  globalThis.benchTest={stage,config,setCase,go:time,show:id=>view(scenes.find(x=>x[0]===id)),read:()=>({key,stamp,playing,total,view:config.View,n:stage?.visible.size,meter:$('gval').textContent,case:current})}
 }
}
start().catch(e=>{$('status').hidden=false;drawText('progress','数据加载失败，请保留完整的 Viewer 目录。');console.error(e)})
