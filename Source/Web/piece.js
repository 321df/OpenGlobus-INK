import {$,all,pad,icon,escape,show} from './common.js'
import {stations,refs} from './catalog.js'
export const inline=k=>'<button class="textbtn" data-ref="'+k+'">'+k+'</button>'
const tokens=q=>[...new Set((q||'').match(/[OME]\d\d/g)||[])].filter(k=>refs[k]&&k!=='O21')
const joinText=q=>q.split('|')[0].trim()
export function partFinder(source,scene){
 const {nodes,strings}=source
 const field=(i,k)=>strings[nodes[i][k]]||''
 const ref=new Map(nodes.flatMap((a,i)=>a.i&&!a.sub?[[a.i,i]]:[]))
 const clean=x=>x.toLowerCase().replace(/[\s⋅·•︱/↻_-]+/g,'')
 const index=[...ref.entries()].sort((a,b)=>a[0].localeCompare(b[0])).map(([id,i])=>[id,i,clean([id,nodes[i].n,...[...'arbdkeu'].map(k=>field(i,k))].join(' '))])
 function member(i){
  let z=nodes[i].i
  for(let a of scene.visible)if(nodes[a].i===z)return a
  return -1
 }
 function best(i){
  return field(i,'v').split(' ').map(Number).filter(k=>![2,8,16,47,50,51,52,56].includes(k)).sort((a,b)=>scene.solver.members[a].length-scene.solver.members[b].length)[0]??0
 }
 function listing(q){
  let cleanQ=clean(q)
  let hits=cleanQ?index.filter(x=>x[2].includes(cleanQ)):index.filter(x=>scene.visible.has(x[1]))
  if(!cleanQ&&hits.length>35)hits=hits.sort((a,b)=>(+(nodes[b[1]].nt!=null))-(+(nodes[a[1]].nt!=null)))
  $('items').innerHTML='<div class="row footnote" style="padding:7px 0 11px"><span>'+(cleanQ?'检索结果':'视图内实件')+' · '+hits.length+'</span><span>'+(hits.length>50?'前 50 项':'')+'</span></div>'+hits.slice(0,50).map(([id,i])=>'<button class="item" data-find="'+id+'"><span>'+id+'</span>'+escape(nodes[i].n)+'</button>').join('')+(hits.length?'':'<p class="dim">换一个编号或名称试试。</p>')
 }
 function result(i){
  const n=nodes[i],get=k=>field(i,k),degree=joinText(get('b')),near=get('u').match(/P[0-9]{4}/g)||[],ids=tokens(get('e'))
  const views=get('v').split(' ').map(Number).sort((a,b)=>scene.solver.members[a].length-scene.solver.members[b].length)
  const seat=source.seats?.[n.i]
  const names={train:'直齿轮',spur:'直齿轮',bevel:'锥齿轮',arc:'球面轮',carry:'进位轮',spline:'滑移传动',worm:'蜗杆副',intermittent:'间歇进位',dwell:'停歇锁定',cam:'凸轮接触',pulse:'脉冲推进',detent:'止逆',clutch:'滑摩',roller:'滚轮',rack:'齿条',slot:'销槽',preload:'预紧',selector:'选挡',thrust:'止推'}
  const links=seat?.[5]||[]
  const precis=x=>Number(x.toFixed(6)).toString()
  const info=links.map(row=>{
   const [k,t,r,c,band,id]=row
   if(!ref.has(k))return ''
   let desc=row.length===3?escape(strings[r]):'配对轮 / 本轮　'+precis(r)+(c?'　中心距 '+Number(c.toFixed(3))+' mm':'')+(band?'　K3 挡位 '+escape(band):'')
   return '<div class="meshLink"><button data-find="'+k+'">'+k+'　'+escape(nodes[ref.get(k)].n)+'</button><small>'+(id?'#'+id+'　':'')+(names[t]||t)+'　'+desc+'</small></div>'
  }).join('')
  const coord=j=>seat&&strings[seat[j]]?strings[seat[j]].split(',').map(v=>Number(v).toFixed(3)).join('　'):''
  const ratios=near.filter(k=>ref.has(k)).map(k=>'<button data-find="'+k+'">'+k+'　'+escape(nodes[ref.get(k)].n)+'</button>').join('<br>')
  const dt=(k,v)=>v?'<dt>'+k+'</dt><dd>'+v+'</dd>':''
  const materials=n.m?.map(k=>source.mats[k].n.split('•').at(-1).trim())??['漆包线']
  return '<div id="infoPanel" class="section"><div class="row"><span class="num">'+n.i+(n.sub?'　剖面替身':'')+'</span><button class="iconbtn" data-action="deselect" aria-label="取消选择">'+icon('x')+'</button></div>'+
  '<h2>'+escape(n.sub||n.n)+'</h2><div class="mini"><button data-action="focus">居中</button><button data-action="isolate">'+(scene.isolate===i?'退出独显':'仅显示此件')+'</button><button data-action="hide" '+(scene.visible.size<2?'disabled':'')+'>隐藏</button></div>'+
  '<p>'+escape(get('d'))+'</p><dl>'+
  dt('资料等级','<span class="grade">'+escape(degree)+'</span>　'+escape(get('b').split('|').slice(1).join('|').trim()))+
  dt('组件与用途',escape(get('a'))+(get('r')?'<br>'+escape(get('r')):''))+
  dt('安装父级',escape(nodes[n.p]?.n||'机架'))+
  dt('运动关系',escape(get('k')))+
  dt('齿形参数',n.nt?(n.rim?n.rim+' 齿 · 整圆等效 ':'')+n.nt+' 齿'+(n.mod?'　m '+Number(n.mod).toFixed(4)+' mm':''):'')+
  dt('传动与接触',info+(links.some(row=>row.length>3)?'<small>角比取同一参考架，方向按各轴的局部正向。换挡与进位仅在接通区间适用。</small>':'')||ratios||escape(get('u')))+
  dt('配合方式',seat?escape(strings[seat[4]]):'')+
  dt('装配原点 · XYZ / mm',coord(0))+
  dt('首个运动体的原点 · mm',coord(2))+
  dt('首个转轴方向 · XYZ',coord(3))+
  dt('参考状态',seat?'第 1 帧装配坐标。坐标按模型列出，精度不代表实物测量误差。':'')+
  dt('材质',escape(materials.join(' · ')))+
  dt('依据',ids.map(inline).join(' ')+(get('e')?'<div class="footnote">'+escape(get('e'))+'</div>':''))+
  dt('出现位置',views.slice(0,6).map(j=>'<button data-reveal="'+j+'" data-id="'+n.i+'">'+pad(j)+'　'+stations[j][1]+'</button>').join('<br>'))+'</dl></div>'
 }
 function refresh(){
  let i=scene.active
  $('part').innerHTML=(i<0?'<div class="section"><h3>选择一个零件</h3><p>点选模型，查看安装关系、传动对象与证据。按住 Shift 可选透明罩。</p><div class="mini"><button data-go="66">穿板轮组</button><button data-go="57">查看轴座</button><button data-go="17">限位</button></div></div>':result(i))+
  '<label class="search">'+icon('search')+'<input type="search" placeholder="编号、名称、组件或用途" autocomplete="off" id="findPiece" aria-label="搜索零件"></label>'+
  '<div id="items"></div><div class="mini"><a href="../Checks/Parts.csv" download>零件总表</a><a href="../Checks/Pairs.csv" download>传动副清单</a><a href="../Checks/Contact_links.csv" download>接触关系</a></div>'
  $('part').scrollTop=0
  $('findPiece').addEventListener('input',e=>listing(e.target.value))
  listing('')
 }
 return {refresh,member,best,ref}
}
