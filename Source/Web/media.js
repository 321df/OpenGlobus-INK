import {stations,refs} from './catalog.js'
import {families,citations,notes} from './notes.js'
const panels=[['整机与球架',[0,1,2,4,6]],['传动与计时',[12,13,15,24,45]]]
const extra={},map={}
const group=panels.flatMap(p=>p[1])
const pad=i=>String(i).padStart(2,'0')
const svg=k=>'<svg aria-hidden="true"><use href="#'+k+'"/></svg>'
const photo=i=>'../assets/'+pad(i)+'.jpg'
const selectPlate=i=>group.includes(i)?i:families.find(g=>g[1].includes(i))?.[1].find(n=>group.includes(n))??0
const name=i=>(extra[i]||stations[i])[1]
const srcI=i=>map[i]??i
const topics={
 M21:['经度修正 · 双凸轮',101,101,'实物图能辨认两片轮廓不同的凸轮、弧槽、夹爪和一根拉簧。切到 103 号可观察两只滚轮和主臂的输出销。','四条型线均为按目标读数反算。摆臂几何、横槽、滚轮直径和轮毂固定方式为推定。'],
 O09:['回程夹爪与拉簧',103,103,'拉簧跨在两只摆臂之间。两片凸轮分别约束主臂和回程臂，回程臂的法向力矩与主臂相反。','实物可见夹爪。等角摆动、弹簧保持等长和分层滚轮为几何假设，未测预紧力。'],
 M16:['纬度 · 球仪左轴端',100,100,'地球仪侧面的两片凸轮随公转轴转动。与另一侧的经度机构分开。106 号可在公转框上定位两路机构。','按 51°46′ 轨道倾角反算工作轮廓。夹爪中心距、止推垫与轮毂穿销均为推定。'],
 M13:['双孔梁与穿板端',205,12,'铜轮与钢轮各自可辨出 30 和 18 个齿尖。按局部圆周投影求得约 40.6、40.2 齿，模型采用 40 对 40。','长槽后的轴是否刚性连接铜轮、背面小轮与内侧支架如何安装，均需更多视角确认。'],
 E09:['预设轮与摆臂',206,60,'落点旋钮调节的是活动限位。两张照片都可见扇轮的直边。模型保留 36 齿，整圆等效 96 齿。','E09 可辨 34 个齿尖。遮住的两齿、蜗杆头数和反面连接均为推定。'],
 O24:['机壳与传动机架',215,88,'倒置背照有助于判断电机和球架的相对位置。它也为穿板端轮缘的直径比提供了第二个投影。','夹板遮住了大部分传力路径，此角度无法独立读出每一级齿数。'],
 M02:['整机功能关系',11,11,'按功能图组织十组差速器，将公转、日转、落点附加角及经度修正分开核对。','功能图说明信号关系。模型中的支座、中心距、齿形和部分中继轮按空间条件设计。'],
 M17:['球仪与同轴输入',7,7,'公转框带动赤道架，外套相对于框架的运动通过球面轮系传入极轴。','球内隐藏支架、锥轮结构和 20/40 齿数组合依据空间和所需传动比重建。'],
 M08:['轨道电磁铁',45,45,'线圈外的手写资料支持 4,300 匝。模型使用一条连续线材，可在 46 至 48 号视图检查内部。','35 层、0.1366 mm 线径和过渡引线按几何包络反推，缺少原始绕线工艺记录。'],
 M09:['周期修正螺旋锥',20,20,'螺旋锥与三个随动臂共同参与轨道周期校正，三组量级对应分钟、十分位和百分位。','凸轮实际升程与棘轮细节缺少完整尺寸。模型检查了 86.85 至 96.85 分钟间的 1,001 个设定。这个范围来自 ИНК 系列资料。'],
 M00:['仪表正面',213,3,'以 ИНК-2С 的面板比例和俄文位置为准，保留三个数字窗、球罩、十字线和同心调节钮。','球面根据高程数据重绘，地名和台站位置含近似。字形、印刷和表面颜色是近似值。'],
 M11:['补偿机构的后夹板',89,89,'上、中下两个侧向拨片分别服务于整分、十分位与百分位。静止机位可观察三根回簧和大观察孔。','照片能识别三只拨片和补偿关系，具体回程齿形、板下五对轮和弹簧尺寸按装配空间重建。'],
 O06:['周期旋钮',80,80,'外翼选择一位，内芯转动使滚筒和随动臂滑座联动。','整分鼓处于两行之间，不能据此确认标定范围。保留超出标定段的组合供检查。挡距、滑套和卡位并未实测。'],
 O25:['台阶式机壳',214,43,'插座位置、斜角和台阶的方向取自背面照片。','表面字样按可辨轮廓重绘，不能据此认定飞行履历。'],
 O01:['电机侧面出线',218,63,'两根线从同一护套引出，回弯接向棕色小板。尾盖的固定点另见 O24。','轴心受几何约束。尾盖上的手写痕迹不足以定型。内部绕组、接线次序与极性均未知。'],
 O16:['底部线束与横轴',216,35,'线束与机架横向杆件相互遮挡，可从本角度交叉检查走向。','遮挡下的焊接去向为推定。'],
 E03:['继电器板',32,32,'借助板面与焊接面照片区分继电器、二极管、接线柱和线槽。','实物导线大多同色并相互遮挡。图中展示装配关系，不能作为电气接线图。'],
 M20:['底侧与两路输出',217,14,'落点附加角分别送入公转和日转补偿支路。模型去除遮挡板，展示横轴与差速器的相对位置。','差速器的功能有资料支持。中继轮、具体齿数及轴向错层属于工程实现。']
}
const $=id=>document.getElementById(id)
function item(i,active,photoMode){return '<button class="item '+(i===active?'active':'')+'" data-'+(photoMode?'photo':'go')+'="'+i+'"><span>'+pad(i)+'</span>'+name(i)+'</button>'}
export function album(i){
 i=selectPlate(i)
 const details=extra[i]||stations[i],index=group.indexOf(i)
 $('photopane').innerHTML='<a class="viewimg" title="新窗口查看原图" href="'+photo(i)+'" target="_blank" rel="noopener"><img src="'+photo(i)+'" alt="'+name(i)+'"></a><div class="tag">'+pad(i)+'</div><div class="controlstrip"><button data-photo="'+group[(index+group.length-1)%group.length]+'" aria-label="前一张">'+svg('prev')+'</button><button data-photo="'+group[(index+1)%group.length]+'" aria-label="后一张">'+svg('next')+'</button><a href="'+photo(i)+'" target="_blank" rel="noopener" title="查看原图">'+svg('out')+'</a></div>'
 $('photoside').innerHTML='<div class="section intro"><div class="eyebrow">CYCLES　/　'+(index+1)+' OF '+group.length+'</div><h3>'+name(i)+'</h3><div class="mini"><button data-go="'+srcI(i)+'">查看三维</button><a href="'+photo(i)+'" download>保存原图</a></div></div><div class="groups">'+panels.map(([k,ids])=>'<details '+(ids.includes(i)?'open':'')+'><summary>'+svg('next')+k+'<small>'+ids.length+'</small></summary>'+ids.map(j=>item(j,i,true)).join('')+'</details>').join('')+'</div>'
 const list=$('photoside')
 requestAnimationFrame(()=>{let b=list.querySelector('.item.active');if(!b)return;let r=b.getBoundingClientRect(),area=list.getBoundingClientRect();if(r.bottom>area.bottom||r.top<area.top)list.scrollTop+=r.top-area.top-area.height*.55})
 $('words').textContent=extra[i]?extra[i][2]||'使用平行投影检查机壳轮廓、台阶、接口与四周紧固结构。':notes[i]
 $('credit').innerHTML=citations[srcI(i)]+' '+svg('out')
 return srcI(i)
}
export function changePlate(i,d){return group[(group.length+group.indexOf(selectPlate(i))+d)%group.length]}
function fig(url,label,t){return '<figure><a href="'+url+'" target="_blank" rel="noopener"><img src="'+url+'" alt="'+t+'"></a><figcaption><em>'+label+'</em>　'+t+'</figcaption></figure>'}
export function compare(id,view){
 if(!refs[id])id='M13'
 let [file,url]=refs[id]
 let first=citations.indexOf(id)
 let n=citations[view]===id?view:first<0?(id==='M05'?15:id==='O25'?43:id==='E06'?41:id==='E08'?17:id==='O07'?15:id==='M03'?11:id==='M04'?8:id==='O09'?26:id==='O01'?37:id==='M01'?37:id==='E16'?35:1):first
 let [title,render,k,line,limit]=topics[id]||[name(n),n,n,notes[n],'此处对照构件的形状和位置，两个视角不一定相同。被遮挡的配合和实际尺寸仍需实测。']
 $('refpane').innerHTML='<h2>'+title+'</h2><div class="pair">'+fig(photo(selectPlate(k)),'3D','项目图版 · '+name(selectPlate(k)))+'<div style="align-self:center;padding:25px"><p>原始资料 '+id+' · Ken Shirriff</p><a href="'+url+'" target="_blank" rel="noopener noreferrer" style="color:var(--gold,#ffbd6c)">在来源网站查看 ↗</a><p>本页不托管原始照片。图版为模型渲染，可从右侧定位对应机构。</p></div>'+'</div><div class="reading">'+line+'<small>'+limit+'</small></div>'
 $('refside').innerHTML='<div class="section intro"><div class="eyebrow">REFERENCE　/　'+id+'</div><h3>'+title+'</h3><p>点开图像查看原始分辨率。</p><div class="mini"><button data-go="'+k+'">定位三维</button>'+'<a target="_blank" rel="noopener" href="'+url+'">原始来源 '+svg('out')+'</a></div></div><div class="section">'+Object.keys(topics).map(key=>'<button class="item '+(id===key?'active':'')+'" data-ref="'+key+'"><span>'+key+'</span>'+topics[key][0]+'</button>').join('')+'</div><div class="eyebrow">同型号图片索引</div><div class="refindex">'+Object.keys(refs).filter(a=>a!=='O21').map(a=>'<button class="'+(a===id?'on':'')+'" data-ref="'+a+'">'+a+'</button>').join('')+'</div><p class="note">M · 机械　E · 电气　O · 概览</p>'
 $('words').textContent='Ken Shirriff · righto.com　/　实物资料见原始链接。模型采用 ИНК-2С 的机械布局。'
 $('credit').textContent='资料说明'
 return k
}
