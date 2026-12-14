// Each value below is a controller input. All attachment points, gear phases,
// spring deformations and meter readings come from the exported Blender graph.
const ease=(t)=>t<=0?0:t>=1?1:t*t*t*(10+t*(-15+6*t))
const windowAt=(t,a,b)=>ease((t-a)/(b-a))
const paths={
 'cams':{title:'双凸轮 · 一圈',first:101,seconds:26,n:5511,m:91,a:8,b:5,count:48,desc:'左端取纬度，右端取经度修正。切换视角可在同一时刻对照。',views:[106,100,107,102,72,104,101,108,103,73,105,26,27]},
 'carry':{title:'计数器进位',first:25,seconds:6.4,n:541,m:90,a:1,b:1,count:99,desc:'541 个脉冲  ·  009,9 → 010,0',views:[25,75,76,77,42]},
 'orbit':{title:'一圈 · 91.85 min',first:5,seconds:34,n:5511,m:91,a:8,b:5,count:48,desc:'5,511 个整秒脉冲  ·  公转一周，日转继续',views:[5,0,3,6,7,9,10,11,19,20,25,26,27,40,74,88,89,97,99]},
 'locks':{title:'单向止逆',first:98,seconds:15,n:154,m:90,a:1,b:1,count:48,desc:'整分支路  ·  观察棘爪抬起与复位',views:[98,21,90,93,89,97,99,20,19]},
 'select':{title:'选挡与调数',first:81,seconds:17,n:0,m:90,a:7,b:4,count:48,desc:'90.74 → 91.85 分  ·  每挡各调一格',views:[81,80,82,83,84,85,24,19,74]}
}
export function demonstration(k){
 const p=paths[k]
 if(!p)throw Error('unknown example')
 const initial={Manual:true,Minutes:p.m,Tenths:p.a,Fine:p.b,Add_steps:0,Count_start:p.count,Band:p.n?3:1,Explode:0,Auto_strip:false,Fit_sep:0,Travel_deg:0,Orbit_deg:0,Earth_deg:0,Set_deg:74}
 return {...p,key:k,initial,time:0,apply(cfg){
  const t=this.time
  let title=this.title
  if(p.n){
   const u=Math.min(1,Math.max(0,(t-.55)/(p.seconds-1.2)))
   cfg.Add_steps=Math.floor(p.n*u+1e-8)
  }else{
   // Each transition begins at rest, with the selected drum on a complete
   // index. No position changes while the six sliding pinions are in transit.
   cfg.Minutes=90+windowAt(t,1,4)
   cfg.Band=1+windowAt(t,4.65,6.4)+windowAt(t,10.35,12.1)
   cfg.Tenths=7+windowAt(t,6.85,9.85)
   cfg.Fine=4+windowAt(t,12.65,15.65)
   title=t<4.65?'整分 · 90 → 91':t<6.4?'外翼 · 换到第 2 挡':t<10.35?'十分位 · 7 → 8':t<12.1?'外翼 · 换到第 3 挡':'百分位 · 4 → 5'
  }
  this.label=title;this.progress=t/p.seconds
 }}
}
