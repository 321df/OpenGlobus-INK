import {$,all,pad,icon,limit,progress,deg,raw,show,active,toast} from './common.js'
import {stations} from './catalog.js'
import {paths} from './notes.js'
import {tracePanel,trackCam} from './camtrace.js'
const traceTitle={106:'双路定位',100:'纬度凸轮',107:'左滚轮',102:'左夹爪',72:'左齿条',104:'左剖面',101:'经度凸轮',108:'右滚轮',103:'右夹爪',73:'右齿条',105:'右剖面',26:'经度合成',27:'纬度读数'}
const slides={
 Bench_deg:['离机滚筒刻度',98,101,.001,v=>('00'+v.toFixed(3)).slice(-7)],
 Explode:['分层拆装',0,1,.001,v=>Math.round(v*100)+'%'],
 Fit_sep:['局部拆装',0,1,.001,v=>Math.round(v*100)+'%'],
 Set_deg:['预设落点角',36,74,.05,v=>raw(v,2)+'°'],
 Travel_deg:['推动摆臂',0,74,.05,v=>raw(v,2)+'°'],
 Orbit_deg:['公转校准',-360,360,.1,v=>raw(v,1)+'°'],
 Earth_deg:['日转校准',-180,180,.1,v=>raw(v,1)+'°'],
 Add_steps:['增量脉冲',0,5811,1,v=>pad(v,4)+' s'],
 Band:['外翼选挡',1,3,.01,v=>Number.isInteger(v)?'第 '+v+' 挡':'换挡中'],
 Minutes:['整分',86,96,.01,v=>raw(v,v%1===0?0:2)+' min'],
 Tenths:['十分位',0,9,.01,v=>raw(v*.1,v%1===0?1:3)+' min'],
 Fine:['百分位',0,9,.01,v=>raw(v*.01,v%1===0?2:4)+' min'],
 Shadow_pct:['阴影占比',0,50,.25,v=>raw(v,2)+'%'],
 Light_phase_deg:['明暗相位',-180,180,.1,v=>raw(v,1)+'°']
}
export function slider(cfg,k){
 let [t,a,b,s,fn]=slides[k]
 return '<div class="slider"><div class="row"><label for="sl'+k+'">'+t+'</label><output id="val'+k+'">'+fn(cfg[k])+'</output></div><input type="range" id="sl'+k+'" data-prop="'+k+'" min="'+a+'" max="'+b+'" step="'+s+'" value="'+cfg[k]+'"></div>'
}
function check(cfg,k,title){return '<label class="check"><input type="checkbox" data-prop="'+k+'" '+(cfg[k]?'checked':'')+'>'+title+'</label>'}
export function syncSliders(cfg,auto){
 for(let elem of all('[data-prop]')){
  let k=elem.dataset.prop,v=k==='Explode'?auto:cfg[k]
  if(elem.type==='checkbox'){elem.checked=cfg[k];continue}
  if(k==='Travel_deg')elem.max=cfg.Set_deg
  let j=['Minutes','Tenths','Fine'].indexOf(k)+1
  if(j||k==='Band'){
   let lock=!!cfg.Add_steps||!!j&&cfg.Band!==j
   elem.disabled=lock;elem.closest('.slider').classList.toggle('muted',lock)
  }
  $('val'+k).textContent=slides[k][4](v)
  progress(elem,v)
 }
 const pc=$('periodRead')
 if(pc){
  let v=cfg.Minutes+cfg.Tenths/10+cfg.Fine/100,mode=cfg.Band
  let between=!Number.isInteger(mode)
  let ok=(v>=86.84999&&v<=96.85001)
  pc.textContent=raw(v,Math.abs(v*100-Math.round(v*100))<.00001?2:4)+' min'
  $('shiftHint').textContent=cfg.Add_steps?'先将增量脉冲归零，再换挡。':between?'正在换挡，内芯已锁定。':('转动内芯调节'+['整分','十分位','百分位'][mode-1]+'。运行时按最近整格取值。')
  $('rangeHint').hidden=ok
  for(let j=1;j<=3;j++){
   const btn=$('gear'+j);btn.disabled=!!cfg.Add_steps;btn.classList.toggle('active',mode===j)
  }
 }
 const start=$('startCount')
 if(start&&start!==document.activeElement)start.value=(cfg.Count_start/10).toFixed(1)
}
export function panel(cfg,route,lesson=null){
 const f=cfg.Manual,sl=k=>slider(cfg,k),film=['开始调角','脉冲开始','电机正转','落点到位','反转复位','回到轨道']
 const examples='<div class="section examples"><h3>传动演示</h3><div class="mini">'+[['cams','双凸轮'],['select','选挡调数'],['locks','棘爪止逆'],['orbit','公转一圈'],['carry','圈数进位']].map(([k,n])=>'<button data-example="'+k+'" class="'+(lesson?.key===k?'active':'')+'">'+n+'</button>').join('')+'</div><div id="lessonViews" '+(lesson?'':'hidden')+'>'+(lesson?'<p>'+lesson.desc+'</p>'+(lesson.key==='cams'?tracePanel():'')+'<div class="mini">'+lesson.views.map(v=>'<button data-go="'+v+'" title="'+stations[v][1]+'">'+pad(v)+' '+(lesson.key==='cams'&&traceTitle[v]||stations[v][1].split(/[·／]/)[0].trim())+'</button>').join('')+'</div><button data-action="dismissExample" class="textbtn">结束演示</button>':'')+'</div></div>'
 const a=f?
 '<div class="section"><div class="row"><h3>落点机构</h3><button class="textbtn" data-action="land">推到限位</button></div>'+sl('Set_deg')+sl('Travel_deg')+'<div class="mini"><button data-go="60">限位开关</button><button data-go="66">横轴取力</button><button data-go="68">两路输出</button></div></div>'+
 '<div class="section"><h3>地球仪与计数</h3>'+sl('Orbit_deg')+sl('Earth_deg')+sl('Add_steps')+'<div class="mini"><button data-action="minusPulse">−1 s</button><button data-action="plusPulse">+1 s</button><button data-action="clearPulse">归零</button></div>'+
 '<div class="bigstep"><label for="startCount">初值（圈）</label><input id="startCount" type="number" value="'+(cfg.Count_start/10).toFixed(1)+'" min="0" max="999.9" step="0.1"></div>'+
 '<div class="mini"><button data-action="carry">9.9 → 10.0 圈</button><button data-go="6">球仪剖面</button></div><p>末位是 0.1 圈。每走完一圈，最右边的滚筒恰好转一周。调姿和落点预报不增加圈数。</p></div>'+
 '<div class="section"><div class="row"><h3>轨道周期</h3><output id="periodRead"></output></div><div class="mini bands">'+['整分','十分位','百分位'].map((s,i)=>'<button id="gear'+(i+1)+'" data-action="band'+(i+1)+'">'+s+'</button>').join('')+'</div>'+sl('Band')+sl('Minutes')+sl('Tenths')+sl('Fine')+'<p id="shiftHint"></p><p id="rangeHint" hidden>当前在 ИНК 系列资料的 86.85–96.85 分钟标定段之外。仅供观察机械行程。</p><div class="mini"><button data-go="80">面板</button><button data-go="81">槽鼓</button><button data-go="82">滑套</button><button data-go="83">丝杠</button><button data-go="89">止逆</button></div></div>'+
 '<div class="section"><h3>明暗盘</h3>'+sl('Shadow_pct')+sl('Light_phase_deg')+'</div>':
 '<div class="section"><h3>查看运行节点</h3><div id="samples">'+[1,181,271,515,1201,1425].map((k,i)=>'<button data-stamp="'+k+'">'+film[i]+'<output>'+raw((k-1)/60,2)+' s</output></button>').join('')+'</div>'+check(cfg,'Auto_strip','到位停留时自动拆装整机')+'<p>自动拆装只在整机视图生效。手动驱动可分别改变公转、日转和摆臂角。</p></div>'+
 '<div class="section"><h3>沿机构追踪</h3><div class="mini">'+paths.map(([name,arr],i)=>'<button class="'+(i===route?'active':'')+'" data-path="'+i+'">'+name+'</button>').join('')+'</div><div id="route"></div></div>'
 $('drive').innerHTML='<div class="section"><div class="row"><h3>运行方式</h3><button class="textbtn" data-action="reset">'+icon('reload')+'参数复位</button></div><div class="choice"><button data-action="auto" class="'+(!f?'active':'')+'">自动演示</button><button data-action="manual" class="'+(f?'active':'')+'">手动驱动</button></div></div>'+examples+a+
 '<div class="section"><h3>机构读数</h3><dl class="gauges">'+['公转框','外套','极轴','落点角','纬度角','圈数累计','轨道线圈','日转线圈','落点电机','轨道周期'].map((s,i)=>'<dt>'+s+'</dt><dd id="meter'+i+'"></dd>').join('')+'</dl>'+check(cfg,'EL_power','落点指示灯供电')+
 '<p>'+(f?'手调以角度约束驱动，电流读数停用。':'主线重放等效摆臂与脉冲轨迹。新版 12 V 台架与各轴回差见<a href="./bench.html">传动实验台 ↗</a>。')+'</p></div>'+
 '<div class="section"><label class="check"><input id="economy" type="checkbox">关闭实时阴影</label><p>显存紧张时可切换至摄影图版。</p></div>'
 updatePath(cfg.View,route)
}
export function updatePath(view,k){
 const el=$('route');if(!el)return
 if(k<0){el.innerHTML='';return}
 let [title,a]=paths[k],i=a.indexOf(view)
 el.innerHTML='<div class="route"><button data-go="'+a[(i+a.length-1)%a.length]+'" aria-label="前一处">'+icon('prev')+'</button><span>'+title+'　'+(i+1)+' / '+a.length+'</span><button data-go="'+a[(i+1)%a.length]+'" aria-label="下一处">'+icon('next')+'</button></div>'
}
export function animateLabels(cfg,f,read,playing,e,lesson=null){
 const t=(f-1)/60
 const stages=f<161?'调节预设角':f<181?'预设完成':f<271?'轨道运行':f<515?'正转 · 预报落点':f<1201?'到达落点':f<1425?'反转 · 复位':'轨道运行'
 $('playing').textContent=cfg.Manual?'手动驱动':e>0?'拆装 · '+Math.round(e*100)+'%':f>=2221?'演示结束':stages
 $('time').textContent='00:'+pad(Math.floor(t))+'.'+Math.floor(t*10)%10+' / 00:37'
 let bench=cfg.View===70||cfg.View===71
 if(cfg.Manual&&!bench){$('time').textContent='+'+cfg.Add_steps+' s';if(lesson){$('playing').textContent=lesson.label;$('time').textContent=lesson.n?(cfg.Add_steps+' / '+lesson.n+' s'):raw(cfg.Minutes+cfg.Tenths/10+cfg.Fine/100,2)+' min'}}
 if(bench){
  $('playing').textContent='离机进位检验'
  $('time').textContent=('00'+raw(cfg.Bench_deg,3)).slice(-7)
 }
 if(lesson&&$('lessonViews'))for(const b of all('#lessonViews [data-go]'))active(b,+b.dataset.go===cfg.View)
 progress($('seek'),lesson?1+2220*lesson.progress:bench?1+(cfg.Bench_deg-98)*740:f)
 const a=$('run')
 if(a.dataset.flag!==String(playing)){a.innerHTML=icon(playing?'pause':'play');a.dataset.flag=String(playing);a.title=playing?'暂停 (空格)':'播放自动演示 (空格)';a.setAttribute('aria-label',a.title)}
 if(!read)return
 const r=read
 if(lesson?.key==='cams')trackCam(r)
 $('meters').style.visibility=bench?'hidden':''
 $('target').textContent=pad(Math.round(r.Preset_deg),3)+'°'
 $('sweep').textContent=deg(r.L)
 $('pole').textContent=deg(r.North)
 if($('meter0')&&!$('drive').hidden){
  let rows=[deg(r.G),deg(r.Sleeve),deg(r.North),deg(r.L),deg(r.Phi),raw(((Math.round(cfg.Count_start)/10+r.V/(2*Math.PI))+1000)%1000,4)+' 圈',...['IO','IE','IM'].map(k=>cfg.Manual?'—':raw(r[k]*1000,1)+' mA'),raw(r.Period_min,2)+' min']
  rows.forEach((v,i)=>$('meter'+i).textContent=v)
 }
}
