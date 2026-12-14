import {WebGLRenderer} from 'three'
import {demonstration} from './examples.js'
import {load} from './geometry.js'
import {model,fits,separation} from './model.js'
import {families,notes,citations,paths} from './notes.js'
import {stations,refs} from './catalog.js'
import {location as locationDiagram} from './locator.js'
import {album,compare,changePlate} from './media.js'
import {slider,panel,updatePath,syncSliders,animateLabels} from './drives.js'
import {partFinder} from './piece.js'
import {$,all,pad,icon,escape,limit,progress,deg,raw,show,active,toast} from './common.js'
const body=document.body,host=$('live'),q=new URLSearchParams(location.search)
const small=()=>innerWidth<=810
const viewIndex=()=>limit(parseInt(location.hash.slice(1),10)||0,0,stations.length-1)
const cfg={View:viewIndex(),Manual:false,Auto_strip:false,Explode:0,Fit_sep:1}
let lesson=null
let page='live',tab='visit',photoIndex=201,refView=12,refid='M13',route=-1
let stage,finder,src=null,renderer,frame=1,anim=false,last=0,stamp=0
let req=0,dirty=true,bad=false,cheap=false,cut=null,start=null,first=true,wantRefresh=false,teaching=false,savedSep=0
let allIds=families.flatMap(([label,list])=>list)
if(allIds.length!==stations.length||new Set(allIds).size!==stations.length||notes.length!==stations.length||citations.length!==stations.length)throw Error('索引与模型不匹配')
const shortcut=[
 [0,'整机','<path d="M3 6h18v13H3zm0 0 4-3h15l-1 3M15 9h3m-3 4h3m-3 3h3"/><circle cx="9" cy="12.5" r="4.2"/>'],
 [1,'开盖','<path d="M3 8h16v12H3zm0 0 3-4h16v12l-3 4M19 8l3-4"/><circle cx="8" cy="14" r="3.4"/><path d="M13 11v6m3-6v6"/>'],
 [2,'拆装','<path d="m3 4 5 3v14l-5-3zm13 0 5 3v14l-5-3zM10 7l4 2m-4 3 4 2m-4 3 4 2"/>'],
 [6,'剖面','<circle cx="12" cy="12" r="9"/><path d="m12 3v18M13 7l3-3m-3 7 5-5m-5 9 7.5-7.5M13 19l8-8"/>']
]
$('visit').querySelector('.quick').innerHTML=shortcut.map(([i,t,p])=>'<button data-quick="'+i+'"><svg viewBox="0 0 24 24">'+p+'</svg>'+t+'</button>').join('')
function cameraLabel(i){
 let v=stations[i]
 $('plate').textContent=pad(i);$('type').textContent=families.find(([s,ids])=>ids.includes(i))[0]
 $('title').textContent=v[1]
 $('words').textContent=notes[i]
 $('credit').innerHTML=citations[i]+' '+icon('out')
 $('credit').title='查看资料索引'
}
function groups(force=false){
 let q=$('findView').value.toLowerCase().trim()
 let ids=families.map(([name,rows],j)=>[name,rows.filter(i=>[name,pad(i),stations[i][1],stations[i][0],notes[i],citations[i]].some(s=>s.toLowerCase().includes(q)))])
 $('groups').innerHTML=ids.filter(p=>p[1].length).map(([s,list])=>'<details '+(q||list.includes(cfg.View)?'open':'')+'><summary>'+icon('next')+s+'<small>'+pad(list.length)+'</small></summary>'+
 list.map(i=>'<button class="item" data-go="'+i+'"><span>'+pad(i)+'</span>'+escape(stations[i][1])+'</button>').join('')+'</details>').join('')||'<p class="dim">未找到视图。试试“横轴”或“落点”。</p>'
 syncItems(force)
}
function syncItems(scroll){
 let group=$('groups')
 all('[data-quick]').forEach(b=>active(b,+b.dataset.quick===cfg.View))
 all('[data-go]',group).forEach(b=>{
  const current=+b.dataset.go===cfg.View
  active(b,current)
  if(current&&scroll){
   b.parentElement.open=true
   let top=group.getBoundingClientRect().top,r=b.getBoundingClientRect()
   if(r.top<top||r.bottom>top+group.clientHeight-8)group.scrollTop+=r.top-top-group.clientHeight*.46
  }
 })
}
function assembly(){
 let v=cfg.View
 const f=fits.includes(v)
 $('exp').innerHTML=v===70||v===71?slider(cfg,'Bench_deg'):f||v===0||v===2?slider({...cfg,Explode:v===2?1:cfg.Explode},f?'Fit_sep':'Explode'):'<div class="row" style="margin-bottom:14px"><span class="dim">可见对象　'+(stage?.solver.members[v].length||'—')+'</span><button class="textbtn" data-go="0">返回整机 '+icon('prev')+'</button></div>'
 syncSliders(cfg,separation(cfg,frame))
}
function displayPanel(k,open=false){
 tab=k
 for(const a of ['visit','part','drive','photoside','refside'])show(a,page==='live'?k===a:a===(page==='photos'?'photoside':'refside'))
 all('[data-tab]').forEach(btn=>active(btn,btn.dataset.tab===tab))
 if(open&&small())body.classList.add('open')
 if(!stage||page!=='live')return
 if(k==='visit'){assembly();syncItems(true)}
 if(k==='drive'){panel(cfg,route,lesson);$('economy').checked=cheap;syncSliders(cfg,separation(cfg,frame));animateLabels(cfg,frame,stage.solver.read,anim,separation(cfg,frame),lesson)}
 if(k==='part')finder.refresh()
}
function pageGo(k,noChange=false){
 if(k==='live'&&bad){toast('三维载入失败。请检查 WebGL 2 或查看摄影图版。');return}
 let previous=page
 page=k
 body.classList.toggle('media',k!=='live')
 body.classList.remove('open','focus')
 all('[data-page]').forEach(b=>active(b,b.dataset.page===k))
 show('photopane',k==='photos');show('refpane',k==='source')
 show('slice',false)
 if(k!=='live')pause()
 if(k==='photos'){
  if(!noChange)photoIndex=previous==='source'?refView:cfg.View
  photoIndex=refView=album(photoIndex)
 }else if(k==='source'){
  if(!noChange){refView=previous==='photos'?refView:cfg.View;refid=citations[refView]||'M13'}
  refView=compare(refid,refView)
 }else{
  cameraLabel(cfg.View)
  stage?.resize();draw(true)
 }
 displayPanel(tab)
}
function renderLoop(t){
 req=0
 if(page!=='live'||!stage||bad)return
 if(anim){
  const dt=last?Math.min(250,Math.max(0,t-last))*.001*+$('rate').value:0
  last=t
  if(lesson){
   lesson.time=Math.min(lesson.seconds,lesson.time+dt)
   lesson.apply(cfg);dirty=true
   if(t-stamp>56||lesson.time===lesson.seconds)syncSliders(cfg,0)
   if(lesson.time===lesson.seconds)pause()
  }else{
   frame=Math.min(2221,frame+60*dt)
   if(frame>=2221)pause()
  }
 }
 try{
  const hasChanges=dirty
  stage.draw(frame,dirty);dirty=false
  if(first){first=false;show('load',false);body.dataset.ready='true'}
  let e=separation(cfg,frame)
  if(!anim||t-stamp>60||hasChanges&&!lesson){
   stamp=t;animateLabels(cfg,frame,stage.solver.read,anim||teaching,e,lesson)
   if(cfg.Auto_strip&&cfg.View===0)syncSliders(cfg,e)
   const mmPerPixel=(stage.camera.right-stage.camera.left)/(stage.camera.zoom*host.clientWidth)
   let mm=[.1,.2,.5,1,2,5,10,20,50,100,200,500,1000].filter(x=>x<105*mmPerPixel).at(-1)??.1
   document.querySelector('.ruler i').style.width=mm/mmPerPixel+'px'
   document.querySelector('.ruler span').textContent=mm+' mm'
   const sep=e>.001||[8,16].includes(cfg.View)||fits.includes(cfg.View)&&cfg.Fit_sep>0
   $('where').lastElementChild.textContent=locationDiagram($('where').firstElementChild,stage.locate(),sep)
   show('recall',!!stage.excluded||stage.isolate>=0)
  }
 }catch(e){fail(e);return}
 if(anim)draw()
}
function draw(changed=false){
 if(changed)dirty=true
 if(!req&&page==='live'&&!bad)req=requestAnimationFrame(renderLoop)
}
function clearCut(){
 cut=null;active($('cut'),false);show('slice',false);stage?.cut(null)
}
function go(i,close=true,keep=false){
 if(!stations[i])return
 if(bad){photoIndex=i;pageGo('photos',true);return}
 if(page!=='live'){tab='visit';pageGo('live')}
 if(!keep&&tab==='part')displayPanel('visit')
 const changed=cfg.View!==i
 if(changed&&lesson&&!lesson.views.includes(i))endExample()
 cfg.View=i
 if(changed){
  if(i===70||i===71||teaching)pause()
  cfg.Explode=0
  if(fits.includes(i))cfg.Fit_sep=1
  clearCut()
  if(stage)stage.draw(frame,true)
 }else if(!keep){
  if(i===0||i===2)cfg.Explode=i===2?1:0
  stage?.restore()
 }
 if(changed&&location.hash!=='#'+i){
  try{history.replaceState(null,'','#'+i)}catch{}
 }
 if(close)body.classList.remove('open')
 cameraLabel(i)
 if($('findView').value){$('findView').value='';groups(true)}
 assembly();syncItems(true);updatePath(cfg.View,route)
 draw(true)
}
function pause(){teaching=false;anim=false;last=0;draw()}
function runTrial(){
 if(teaching){teaching=false;pause();return}
 teaching=true;last=0;cfg.Bench_deg=98.
 const now=performance.now()
 function step(t){
  if(!teaching||page!=='live'||(cfg.View!==70&&cfg.View!==71)){teaching=false;return}
  let u=limit((t-now)*.000146*Number($('rate').value),0,1)
  cfg.Bench_deg=98+3*u;syncSliders(cfg,0);draw(true)
  if(u<1)requestAnimationFrame(step);else teaching=false
 }
 requestAnimationFrame(step)
}
function run(auto=true){
 if(!stage||bad)return
 if(teaching){pause();return}
 if(cfg.View===70||cfg.View===71){runTrial();return}
 if(page!=='live')pageGo('live')
 if(anim&&auto){pause();return}
 if(lesson){
  if(lesson.time>=lesson.seconds)lesson.time=0
  last=0;anim=true;draw(true);return
 }
 if(cfg.Manual){detent();cfg.Manual=false;frame=1;displayPanel(tab)}
 if(frame>=2221)frame=1
 if([8,16,2].includes(cfg.View)||fits.includes(cfg.View)&&cfg.Fit_sep>.001||cfg.View===0&&cfg.Explode>0&&!cfg.Auto_strip){
  if(cfg.View===2){cfg.Auto_strip=true;go(0)}
  if(cfg.View===8)go(7)
  if(cfg.View===16)go(15)
  if(fits.includes(cfg.View))cfg.Fit_sep=0
  cfg.Explode=0
  syncSliders(cfg,separation(cfg,frame));toast('已恢复装配，开始演示')
 }
 last=0;anim=true;draw(true)
}
function seek(value){
 pause()
 if(lesson){
  lesson.time=lesson.seconds*limit((value-1)/2220,0,1)
  lesson.apply(cfg);syncSliders(cfg,0);draw(true);return
 }
 if(cfg.View===70||cfg.View===71){cfg.Bench_deg=98+(value-1)/740;syncSliders(cfg,0);draw(true);return}
 let was=cfg.Manual;if(was)detent();cfg.Manual=false;frame=limit(value,1,2221)
 if(was)displayPanel(tab)
 draw(true)
}
function manual(on){
 endExample();pause()
 if(on&&!cfg.Manual&&stage){
  let cur=stage.solver.read
  cfg.Set_deg=limit(Math.round(cur.Preset_deg*20)/20,36,74)
  cfg.Travel_deg=limit(Math.round(cur.L*180/Math.PI*20)/20,0,cfg.Set_deg)
 }
 if(!on)detent()
 cfg.Manual=on;frame=1
 displayPanel('drive')
 draw(true)
}

function detent(){
 for(const k of ['Minutes','Tenths','Fine','Band'])cfg[k]=Math.round(cfg[k])
}
function value(k,v){
 if(lesson)endExample()
 if(k==='Explode'){
  if(cfg.View===2){cfg.View=0;cameraLabel(0);syncItems(true);try{history.replaceState(null,'','#0')}catch{}}
  cfg.Auto_strip=false;pause()
 }
 if(k==='Fit_sep'||k==='Bench_deg'||teaching)pause()
 if(k==='Auto_strip'&&v&&cfg.View!==0){go(0,false)}
 cfg[k]=v
 if(k==='Set_deg')cfg.Travel_deg=Math.min(cfg.Travel_deg,v)
 if(k==='Add_steps'&&v>0||k==='Band'){detent();cfg[k]=v}
 if(k==='Auto_strip'&&v)cfg.Explode=0
 syncSliders(cfg,separation(cfg,frame));draw(true)
}
function pick(i){
 if(!stage)return
 stage.select(i)
 if(i!==-1){displayPanel('part',true);pause()}
 else if(tab==='part')finder.refresh()
 draw(true)
}
function reveal(id,j){
 if(!stage)return
 const i=finder.ref.get(id)
 if(i==null)return
 if(j!=null)go(j,false,true)
 if(finder.member(i)<0&&(stage.excluded||stage.isolate!==-1)){stage.restore();stage.draw(frame,true)}
 if(finder.member(i)<0)go(finder.best(i),false,true)
 const k=finder.member(i)
 pick(k)
 if(k!==-1)stage.center(k,1.54)
 else toast('未找到当前视图中的零件')
}
function endExample(){
 if(!lesson)return
 pause();lesson=null
 for(const b of all('[data-example]'))active(b,false)
 if($('lessonViews'))show('lessonViews',false)
}
function startExample(k){
 endExample();pause()
 const item=demonstration(k)
 frame=1;Object.assign(cfg,item.initial)
 go(item.first);clearCut();stage.restore()
 lesson=item;lesson.apply(cfg)
 displayPanel('drive');stage.draw(frame,true)
 if(k==='carry'){
  const cam=stage.camera,ctr=stage.controls.target
  ctr.set(87,-32,-14)
  cam.position.set(81,-30,696);cam.up.set(0,1,0)
  cam.zoom=(cam.right-cam.left)/Math.max(65,35*host.clientWidth/host.clientHeight)
  cam.updateProjectionMatrix();stage.controls.update()
 }
 syncSliders(cfg,0);anim=true;last=0;draw(true);toast(item.desc)
}
function action(k){
 if(!stage)return
 let i=stage.active
 switch(k){
  case 'manual':manual(true);break
  case 'auto':manual(false);break
  case 'reset':{
   let {View,Manual}=cfg
   endExample();pause();Object.assign(cfg,src.motion.init,{View,Manual});frame=1;route=-1
   displayPanel('drive');stage.restore();draw(true);break
  }
  case 'land':value('Travel_deg',cfg.Set_deg);break
  case 'plusPulse':value('Add_steps',Math.min(5811,cfg.Add_steps+1));break
  case 'minusPulse':value('Add_steps',Math.max(0,cfg.Add_steps-1));break
  case 'band1':case 'band2':case 'band3':
   if(cfg.Manual&&!cfg.Add_steps)value('Band',Number(k.slice(-1)))
   break
  case 'clearPulse':value('Add_steps',0);break
  case 'carry':
   startExample('carry');break
  case 'dismissExample':endExample();draw(true);break
  case 'deselect':pick(-1);break
  case 'focus':stage.center(i);body.classList.remove('open');break
  case 'isolate':stage.alone(i);stage.center(i);finder.refresh();body.classList.remove('open');draw(true);break
  case 'hide':stage.conceal(i);pick(-1);body.classList.remove('open');break
 }
}
function clipping(code){
 cut=code
 active($('cut'),true);show('slice',true)
 $('axis').innerHTML=['x','-x','y','-y','z','-z'].map(a=>'<button class="'+(a===code?'active':'')+'" data-axis="'+a+'">'+a.toUpperCase()+'</button>').join('')
 progress($('offset'),0);stage?.cut(cut,0)
}
function focusMode(){body.classList.toggle('focus');body.classList.remove('open');setTimeout(()=>{stage?.resize();draw()},0)}
function resetVisible(){if(!stage)return;clearCut();stage.restore();draw(true);if(tab==='part')finder.refresh()}
function wire(){
 document.addEventListener('click',ev=>{
  const btn=ev.target.closest('button')
  if(!btn)return
  const a=btn.dataset
  if(a.page){pageGo(a.page);return}
  if(a.photo){photoIndex=+a.photo;pageGo('photos',true);return}
  if(a.ref){refid=a.ref;refView=cfg.View;pageGo('source',true);return}
  if(a.go!=null){if($('guide').open)$('guide').close();go(+a.go);return}
  if(a.quick!=null){pause();go(+a.quick);return}
  if(a.tab){displayPanel(a.tab);return}
  if(a.example){startExample(a.example);return}
  if(a.action){action(a.action);return}
  if(a.axis){clipping(a.axis);return}
  if(a.reveal!=null){reveal(a.id,+a.reveal);return}
  if(a.find){reveal(a.find);return}
  if(a.path!=null){route=+a.path;go(paths[route][1][0]);displayPanel('drive');return}
  if(a.stamp!=null){endExample();if(cfg.View===70||cfg.View===71)go(0,false);seek(+a.stamp);body.classList.remove('open');return}
 })
 document.addEventListener('input',ev=>{
  let el=ev.target,k=el.dataset.prop
  if(k!=null){value(k,el.type==='checkbox'?el.checked:+el.value);return}
  if(el.id==='findView')groups()
  if(el.id==='seek')seek(+el.value)
  if(el.id==='offset'){progress(el);stage?.cut(cut,+el.value*.01)}
  if(el.id==='economy'){cheap=el.checked;stage?.quality(cheap)}
  if(el.id==='startCount')value('Count_start',limit(Math.round(+el.value*10),0,9999))
 })
 document.addEventListener('change',e=>{if(e.target.id==='startCount')e.target.value=(cfg.Count_start/10).toFixed(1)})
 $('logo').onclick=e=>{e.preventDefault();pause();tab='visit';go(0);displayPanel(tab)}
 $('menu').onclick=()=>{body.classList.toggle('open');if(body.classList.contains('open'))syncItems(true)}
 $('dismiss').onclick=()=>body.classList.remove('open')
 $('stage').addEventListener('pointerdown',()=>{if(small())body.classList.remove('open')})
 $('help').onclick=guide
 $('guide').querySelector('.exit').onclick=()=>$('guide').close()
 $('guide').onclick=e=>{if(e.target===$('guide'))$('guide').close()}
 $('where').onclick=()=>go([1,5].includes(cfg.View)?0:1)
 $('run').onclick=()=>run()
 $('rewind').onclick=()=>{if(lesson||cfg.View===70||cfg.View===71)seek(1);else if(cfg.Manual){value('Add_steps',0);value('Travel_deg',0)}else seek(1)}
 $('credit').onclick=()=>{if(page==='source')guide();else pageGo('source')}
 $('cut').onclick=()=>cut?clearCut():clipping('x')
 $('cutOff').onclick=clearCut
 $('recall').onclick=resetVisible
 $('homeCam').onclick=()=>stage?.home()
 $('magnify').onclick=()=>stage?.zoom(1.27)
 $('shrink').onclick=()=>stage?.zoom(1/1.27)
 $('full').onclick=focusMode
 document.addEventListener('keydown',ev=>{
  if($('guide').open||ev.metaKey||ev.ctrlKey||ev.altKey)return
  let a=ev.target.tagName
  if(ev.key==='Escape'){
   if(body.classList.contains('open'))body.classList.remove('open')
   else if(body.classList.contains('focus'))focusMode()
   else if(cut)clearCut()
   else if(page!=='live')pageGo('live')
   else resetVisible()
   if(a==='INPUT')ev.target.blur()
   return
  }
  if(a==='INPUT'||a==='SELECT'||ev.key===' '&&a==='BUTTON'&&ev.target.id!=='run')return
  if(ev.key==='ArrowRight'||ev.key==='ArrowLeft'){
   let d=ev.key==='ArrowRight'?1:-1
   if(page==='photos'){photoIndex=changePlate(photoIndex,d);pageGo('photos',true)}
   else if(page==='live')go((cfg.View+d+stations.length)%stations.length)
   ev.preventDefault();return
  }
  if(page!=='live')return
  if(ev.key===' '){ev.preventDefault();run()}
  if(ev.key==='/'){ev.preventDefault();displayPanel('visit',true);$('findView').focus()}
  if(ev.key.toLowerCase()==='f')stage?.home()
  if(ev.key.toLowerCase()==='m')focusMode()
  if(ev.key==='1')go(0)
  if(ev.key==='2')go(1)
  if(ev.key==='3')go(2)
  if(ev.key==='4')go(6)
 })
 document.addEventListener('visibilitychange',()=>{last=0;if(!document.hidden)draw()})
 window.addEventListener('hashchange',()=>go(viewIndex()))
 new ResizeObserver(()=>{if(stage&&!bad){stage.resize();draw()}}).observe(host)
}
function guide(){
 $('guideBody').innerHTML='<div class="eyebrow">ГЛОБУС　/　ИНК-2С</div><h2>如何读这台机械导航仪</h2>'+
 '<p>拖动旋转，右键平移，滚轮缩放。单击查看零件与啮合对象，双击居中。按住 Shift 可以选取透明件。</p>'+
 '<h3>三条观察路线</h3><div class="mini"><button data-go="12">双孔梁与电机</button><button data-go="6">球心剖面</button><button data-go="25">三个计数窗</button></div>'+
 '<ul><li>在驱动面板选手动，可独立调角、推动摆臂、设置公转和日转。自动演示共 37 秒，读取 Blender 的数值轨迹。下方五项传动演示可拖动时间条，也可换角度观察同一时刻。</li><li>在手动模式归零脉冲，点选整分、十分位或百分位。第 81–83 工位可追踪拨叉与丝杠。</li><li>整机下拖动拆装滑块。50、51、52、56 号视图可分别抽出销键或拆开连接套。</li><li>位置小图固定为面板朝前。实体剖面可看 06、57–59、76、77、79、85、87、95、97。自由剖切只裁去可见面。</li></ul>'+
 '<h3>证据与模型边界</h3><p>A 表示实物直接可见或可读，B 表示按比例和装配关系重建，H 表示未直接证实的工程假设。等级针对本件的具体结构。零件数量含独立标字与线束，不能换算成历史还原率。</p>'+
 '<p>主线取早期等效仿真的摆臂行程和脉冲，按新版装配的传动比联动。查看新版齿隙、转速及 12 V 换向，请进入<a href="./bench.html">传动实验台</a>。全机接触力、材料公差和磨损仍未实测。实物资料只附原始来源链接。页面内图片均由项目模型渲染。</p>'+
 '<h3>快捷键</h3><p><kbd>空格</kbd> 演示　<kbd>←</kbd> <kbd>→</kbd> 切换　<kbd>/</kbd> 搜索　<kbd>F</kbd> 复位相机　<kbd>M</kbd> 专注　<kbd>Esc</kbd> 退出或恢复</p>'+
 '<div class="mini"><a href="../Checks/Parts.csv" download>零件表</a><a href="../Checks/Pairs.csv" download>配对表</a><a href="../References/Index.csv" download>参考索引</a><a href="../README.md" target="_blank" rel="noopener">项目说明</a></div>'
 $('guide').showModal()
}
function fail(e){
 console.error(e)
 if(bad)return
 bad=true;anim=false;body.dataset.ready='failed';show('load',false)
 $('help').onclick=guide
 pageGo('photos')
 toast('三维预览不可用，已切换至本地图版。请检查 WebGL 2 和 data 文件夹。')
}
async function boot(){
 wire()
 groups(true);cameraLabel(cfg.View)
 try{
  renderer=new WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'})
  const canvas=renderer.domElement
  host.appendChild(canvas)
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();fail(new Error('显存或 WebGL 上下文异常'))})
  canvas.addEventListener('pointerdown',e=>{if(e.isPrimary&&e.button===0)start=[e.clientX,e.clientY,performance.now()]})
  canvas.addEventListener('pointerup',e=>{
   if(start&&e.isPrimary&&e.button===0&&stage&&Math.hypot(start[0]-e.clientX,start[1]-e.clientY)<4&&performance.now()-start[2]<640){
    const i=stage.pick(e.clientX,e.clientY,e.shiftKey)
    if(i!==-1||stage.active!==-1)pick(i)
   }
   start=null
  })
  canvas.addEventListener('dblclick',()=>{if(stage?.active!==-1)stage?.center(stage.active)})
  canvas.addEventListener('pointercancel',()=>{start=null})
  const bar=v=>{$('ratio').textContent=Math.round(100*v)+'%';$('load').lastElementChild.firstElementChild.style.width=100*v+'%'}
  let result=await load(bar,renderer.capabilities)
  src=result.src
  const v=cfg.View;Object.assign(cfg,src.motion.init,{View:v})
  stage=model(host,renderer,src,result.packs,result.textures,cfg,()=>draw())
  finder=partFinder(src,stage)
  bar(.93);$('load').firstElementChild.textContent='装配零件'
  if(q.get('lite')==='1'){cheap=true;stage.quality(cheap)}
  stage.draw(frame,true)
  if(page==='live')displayPanel(tab)
  if(q.get('test')==='1'){
   globalThis.atlasTest={lesson:()=>lesson,cfg,stage,go,run,pause,seek,pick,draw,action,pageGo,value,showTab:displayPanel,ready:()=>!dirty,source:src,
    read:()=>({view:cfg.View,frame,active:stage.active,objects:stage.visible.size,draw:stage.info.calls,triangles:stage.info.triangles,inputs:{...cfg},read:{...stage.solver.read},page,tab})}
  }
  bar(1);draw(true)
 }catch(e){fail(e)}
}
boot()
