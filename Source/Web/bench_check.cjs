const fs=require('fs'),path=require('path'),z=require('zlib')
const scratch=path.resolve(process.env.ASCRATCH||path.join(__dirname,'../../Temp'))
const folder=path.resolve(__dirname,'../../Viewer/data')
let a=null
globalThis.GA_chunk=(_,s)=>{a=new Uint8Array(z.gunzipSync(Buffer.from(s,'base64'))).buffer}
function read(name){require(path.join(folder,name+'.js'));let r=a;a=null;return r}
const source=JSON.parse(new TextDecoder().decode(read('table')))
require(path.join(folder,'motion.js'))
const v=new Float32Array(read('landing')),meta=globalThis.AtlasBench
const engine=require('./bench.cjs').setup(meta,v,source)
let packs=[]
for(let [[i,p],n]of source.motion.curves)packs[i]||=read('pack'+('0'+i).slice(-2))
const solver=require('./kinetic.cjs').graph(source,packs)
const reg=path.resolve(__dirname,'../../Checks')
const ref=JSON.parse(fs.readFileSync(path.join(scratch,'Web_dynamics.json'),'utf8'))
const lookup=new Map(source.nodes.map((n,j)=>[n.n,j]))
const pos=ref.parts.map(n=>lookup.get(n))
const cfg={...source.motion.init,View:0,Manual:true}
if(pos.length!==solver.members[0].length||pos.some(k=>k==null))throw Error('Invalid mapping')
let maxTranslation=0,maxRotation=0,worst=null,total=0
for(let [f,rows] of ref.poses){
 const q=engine.pose('nominal',f/60);engine.set(cfg,q,'nominal')
 let mat=solver.solve(cfg,1)
 for(let i=0;i<rows.length;i++){
  let w=mat[pos[i]],r=rows[i];total++
  for(let y=0;y<3;y++)for(let x=0;x<4;x++){
   const delta=Math.abs(r[4*y+x]-w[4*x+y])
   if(!Number.isFinite(delta))throw Error('Non-finite '+ref.parts[i])
   if(x===3){
    if(delta>maxTranslation){maxTranslation=delta;worst=[f,ref.parts[i],x,y,r[4*y+x],w[4*x+y]]}
   }else maxRotation=Math.max(maxRotation,delta)
  }
 }
}
let table={}
for(let [key,test]of Object.entries(meta.index)){
 const r=test.test;let t=engine.pose(key,r.reverse_s),u=engine.pose(key,test.count/60)
 let error=0
 for(let [q,s]of [[t,'at_reverse'],[u,'end']]){
  engine.set(cfg,q,key);solver.solve(cfg,1)
  for(let [a,b]of [['T','arm'],['G','carrier'],['P','pole']])error=Math.max(error,Math.abs(q[engine.map[a]]*180/Math.PI-r[b+'_'+s+'_deg']))
 }
 if(error>.0002)throw Error('Incorrect endpoints '+key+' '+error)
 table[key]=error
}
let info={file_sha256:meta.sha,n:pos.length,poses:ref.poses.length,total,maxTranslation,maxRotation,worst,endpoint_max_deg:table}
fs.writeFileSync(path.join(reg,'Viewer_bench.json'),JSON.stringify(info,null,2))
console.log('DYNAMICS',total,maxTranslation,maxRotation,worst)
if(maxTranslation>.002||maxRotation>.00012)throw Error('Browser disagrees with Blender')
