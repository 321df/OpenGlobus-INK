'use strict'
// Rotations arrive as SI coordinates in the local +Z convention. The carrier
// moves R1...P; they are relative rotations. IN is G, OUT is G + R1.
// D09 senses those input shafts, not the polar gear after the final bevel.
function setup(meta,vectors,src){
 let k=src.motion.jointVars
 let width=meta.columns.length
 let ids=meta.joints.map(n=>k[n]),stop=k['Travel arm ↻']
 let G=src.motion.meters.G,N=src.motion.meters.North
 if(![...ids,stop,G,N].every(Number.isInteger))throw Error('关节索引与模型不一致')
 if(meta.index.nominal.count!==3841||meta.index.nominal.test.Hz!==4800)throw Error('缺少标称台架数据')
 let map={};meta.columns.forEach((s,j)=>map[s]=j)
 function pose(key,t,precise=false){
   const entry=meta.index[key],p=Math.max(0,Math.min(t*60,entry.count-1))
   const a=Math.floor(p),b=Math.min(a+1,entry.count-1),r=p-a
   let v=new Float64Array(width)
   let from=width*(entry.start+a),to=width*(entry.start+b)
   for(let j=0;j<width;j++)v[j]=vectors[from+j]*(1-r)+vectors[to+j]*r
   for(const j of [0,1])v[j]=j?vectors[from+j]:p/60
   return v
 }
 function set(cfg,v,key){
   let d=cfg.Dynamic||(cfg.Dynamic={})
   cfg.Manual=true;cfg.Explode=0;cfg.Auto_strip=false;cfg.Set_deg=meta.index[key].test.limit_deg;cfg.Travel_deg=v[map.T]*180/Math.PI
   cfg.Orbit_deg=cfg.Earth_deg=cfg.Add_steps=0
   for(let j=0;j<ids.length;j++)d[ids[j]]=v[5+j]
   d[stop]=v[map.T]-2*Math.PI;d[G]=v[map.G];d[N]=-v[map.R1]/2
 }
 return {pose,set,map}
}
module.exports={setup}
