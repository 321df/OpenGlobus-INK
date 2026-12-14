/** Run after export. Compare the browser's numeric driver graph to Blender's saved transforms. */
const fs=require('fs'),path=require('path'),z=require('zlib');
const scratch=path.resolve(process.env.ASCRATCH||path.join(__dirname,'../../Temp'));
const quick=process.argv.includes('quick');
const folder=path.resolve(quick?scratch+'/tiny':__dirname+'/../../Viewer/data');
const readJSON=n=>JSON.parse(fs.readFileSync(path.join(scratch,n),'utf8'))
let a=null;
globalThis.GA_chunk=(_,s)=>{let bytes=z.gunzipSync(Buffer.from(s,'base64'));a=new Uint8Array(bytes).buffer}
function read(name){require(path.join(folder,name+'.js'));let r=a;a=null;return r}
const source=JSON.parse(new TextDecoder().decode(read('table')));
const data=source.motion,ref=readJSON('Viewer_validation.json');
require(path.join(folder,'motion.js'))
let packs=[];
let curves=data.curves.map(([[i,p],n])=>[new Float32Array(packs[i]||=read('pack'+('0'+i).slice(-2)),p,2*n),n])
function lerp(i,f){
 let [r,n]=curves[i];
 if(f<=r[0])return r[n]
 if(f>=r[n-1])return r[2*n-1]
 let l=0,h=n-1
 while(h-l>1){let m=(l+h)>>1;if(r[m]>f)h=m;else l=m}
 return r[l+n]+(r[h+n]-r[l+n])*(f-r[l])/(r[h]-r[l])
}
let mx=0,rot=0,length=0,sk=0;
let vals=new Map(),max=0,recs=0;
for(let [f,c,values]of ref.checks){
 let x=new Float64Array(data.vars)
 GA_motion(c,f,x,lerp)
 for(let j=0;j<values.length;++j){
  let d=Math.abs(x[j]-values[j]);let [name,key]=ref.keys[j]
  if(!Number.isFinite(d))throw Error('Bad '+ref.keys[j]+': '+x[j])
  if(d>(vals.get(j)?.d||0))vals.set(j,{d,name,key,f,expected:values[j],actual:x[j]})
  if(key.includes('rotation_euler'))rot=Math.max(rot,d)
  if(key.includes('location'))length=Math.max(length,d)
  if(key.includes('key_blocks'))sk=Math.max(sk,d)
  mx=Math.max(mx,d);recs++
 }
}
let worst=[...vals.values()].sort((a,b)=>b.d-a.d).slice(0,20)
const info={passes:ref.checks.length,vars:data.vars,recs,rot_max_rad:rot,translation_max_mm:length,morph_max:sk,max:mx,worst}
console.log('Evaluations',recs,'peak error',mx,'rad',rot,'mm',length,'shape keys',sk,worst.slice(0,3))
fs.writeFileSync(path.join(quick?scratch:__dirname+'/../../Checks','Viewer_test.json'),JSON.stringify(info,null,2))
if(rot>.00015||length>.0002||sk>.0001)throw Error('Transforms differ')
if(!quick){
 const {point,size,norms}=require('./points.cjs'),crypto=require('node:crypto')
 const hash=u=>crypto.createHash('sha256').update(u).digest('hex')
 function pack(j){return packs[j]||=read(source.chunks[j][0])}
 let nShapes=0,nVertex=0,nIdx=0
 for(const g of source.geos){
  let {o:[j,at],v:n,f,p,uv,morph,verify}=g
  let ab=pack(j),x=point(ab,n,at,p)
  if(hash(x)!==verify[0])throw Error('Local vertex bytes differ at '+g.o)
  at+=size(n,p)+norms(n,p)+(uv?8*n:0)
  let Type=n<=65535?Uint16Array:Uint32Array,delta=new Type(ab,at,f*3),idx=new Type(f*3),prev=0
  for(let i=0;i<idx.length;i++){
   idx[i]=prev+delta[i];prev=idx[i]
   if(prev>=n)throw Error('Triangle range '+g.o)
  }
  if(hash(idx)!==verify[1])throw Error('Triangle bytes differ at '+g.o)
  at+=idx.byteLength;nVertex+=n;nIdx+=f
  for(let m=0;m<(morph?.length||0);m++){
   let code=morph[m]
   if(hash(point(ab,n,at,code))!==verify[m+2])throw Error('Shape displacement bytes differ at '+g.o)
   at+=size(n,code);nShapes++
  }
 }
 let c=source.coil
 if(hash(point(pack(c.o[0]),c.n,c.o[1],c.p))!==c.verify)throw Error('Wire centre line differs')
 info.float32={meshes:source.geos.length,vertices:nVertex,triangles:nIdx,shapes:nShapes,coil_centres:c.n,sha256_failures:0}
 console.log('Float arrays',info.float32)
}
const solver=require('./kinetic.cjs').graph(source,packs)
if(ref.world){
 let md=0,ma=0,number=0,worst=null,samples=0
 for(let [f,c,objects] of ref.world){
  let w=solver.solve(c,f)
  const visible=new Set(solver.members[c.View])
  if(visible.size!=objects.length)throw Error('visibility count at '+c.View)
  samples++
  for(let row of objects){
   let k=row[0];if(!visible.has(k))throw Error('incorrect station membership '+source.nodes[k].n)
   let a=w[k];number++
   for(let r=0;r<3;r++)for(let s=0;s<4;s++){
    let v1=a[s*4+r],v2=row[r*4+s+1],d=Math.abs(v1-v2)
    if(!Number.isFinite(d))throw Error('non-finite motion')
    if(s===3){if(d>md){md=d;worst=[source.nodes[k].n,f,c.View,r,v1,v2]}}
    else if(d>ma)ma=d
   }
  }
 }
 info.worlds={number,positions:samples,translation_component_mm:md,basis_component:ma,worst}
 fs.writeFileSync(path.join(__dirname+'/../../Checks','Viewer_test.json'),JSON.stringify(info,null,2))
 console.log('MATRICES',info.worlds)
 if(md>.001||ma>.00012)throw Error('Worlds differ')
}
