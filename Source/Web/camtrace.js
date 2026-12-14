/* Axial displacement in mm. Curves show the design laws. Markers use
   the two live outputs from the same solver that drives the assembly. */
const y=f=>53-12*f
const tau=2*Math.PI
function laws(a){
 const c=Math.cos(a),s=Math.sin(a),inc=(51+46/60)*tau/360,b=Math.cos(inc)
 return [3.5*Math.asin(Math.sin(inc)*s),4.5*Math.atan2((b-1)*s*c,c*c+b*s*s)]
}
export function tracePanel(){
 const x=i=>24+i*62.5
 const draw=j=>Array.from({length:361},(_,i)=>[x(i/90).toFixed(2),y(laws(i*tau/360)[j]).toFixed(2)].join(',')).join(' ')
 const grid=Array.from({length:5},(_,i)=>'<path d="M'+x(i)+' 10v86"/><text x="'+x(i)+'" y="111" text-anchor="middle">'+(90*i)+'°</text>').join('')
 return '<div id="camtrace"><div class="row"><strong>齿条位移 · mm</strong><output id="traceAng"></output></div>'+
 '<svg viewBox="0 0 294 119" role="img" aria-label="纬度齿条每轨往复一次，经度修正齿条每轨往复两次。标记随公转轴移动。">'+
 '<g class="camgrid">'+grid+[3,0,-3].map(v=>'<path d="M24 '+y(v)+'h250"/><text x="17" y="'+(y(v)+4)+'" text-anchor="end">'+v+'</text>').join('')+'</g>'+
 '<polyline class="lat" points="'+draw(0)+'"/><polyline class="lon" points="'+draw(1)+'"/>'+
 '<g id="camHere"><path d="M0 10v86" stroke="#f0f2f5" opacity=".6"/><circle r="3.8" id="camLat" class="lat"/><circle r="3.2" id="camLon" class="lon"/></g></svg>'+
 '<div class="row"><span class="lat">纬度 <output id="phaseLat"></output></span><span class="lon">经度修正 <output id="phaseLon"></output></span></div></div>'
}
export function trackCam(v){
 const id=x=>document.getElementById(x)
 const m=id('camHere')
 if(!m||!Number.isFinite(v.G))return
 const a=v.G/tau
 let f=a-Math.floor(a)
 if(a>=.995&&f<.000002)f=1
 m.setAttribute('transform','translate('+(24+250*f)+' 0)')
 for(const [k,n] of [['Lat',3.5*v.Phi],['Lon',4.5*v.Corr]]){
  id('cam'+k).setAttribute('cy',y(n))
  id('phase'+k).textContent=(Math.abs(n)<.0005?0:n).toFixed(3)
 }
 id('traceAng').textContent='公转 '+(360*f).toFixed(1)+'°'
}
