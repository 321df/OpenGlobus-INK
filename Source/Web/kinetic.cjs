'use strict'
// Column-major frames, parent before children. Rotating channels in this model
// are strictly about the local Z axis after the bearing orientations.
function local(v){
 const [x,y,z,i,j,k,w,a,b,c]=v;
 return new Float64Array([
  (1-2*(j*j+k*k))*a, 2*(i*j+k*w)*a, 2*(i*k-j*w)*a,0,
  2*(i*j-k*w)*b, (1-2*(i*i+k*k))*b, 2*(j*k+i*w)*b,0,
  2*(i*k+j*w)*c, 2*(j*k-i*w)*c, (1-2*(i*i+j*j))*c,0,x,y,z,1])
}
function mul(a,b,r){
 for(let h=0;h<16;h+=4){
  let x=b[h],y=b[h+1],z=b[h+2],u=b[h+3]
  r[h]=x*a[0]+y*a[4]+z*a[8]+u*a[12]
  r[h+1]=x*a[1]+y*a[5]+z*a[9]+u*a[13]
  r[h+2]=x*a[2]+y*a[6]+z*a[10]+u*a[14]
 }
}
function law(curves){
 return function(i,f){
  let r=curves[i],n=r.length>>1
  if(f<=r[0])return r[n]
  if(f>=r[n-1])return r[2*n-1]
  let l=0,h=n-1
  while(h-l>1){let m=(l+h)>>1;if(r[m]>f)h=m;else l=m}
  return r[l+n]+(r[h+n]-r[l+n])*(f-r[l])/(r[h]-r[l])
 }
}
function graph(source,packs) {
 const {nodes,motion}=source;
 let curves=motion.curves.map(([[i,p],n])=>new Float32Array(packs[i],p,2*n))
 let lerp=law(curves)
 let x=new Float64Array(motion.vars)
 let rest=nodes.map(n=>local(n.t)),mat=rest.map(m=>m.slice()),world=rest.map(m=>m.slice())
 let links=nodes.map(n=>n.p),members=source.stations.map(()=>[])
 nodes.forEach((n,i)=>{if(n.v!=null)for(let k of source.strings[n.v].split(' '))members[+k].push(i)})
 let moving=motion.tracks,weights={},read={}
 for(let [i,m,a,r,v] of moving)if(v.length)weights[i]=new Float32Array(v.length)
 function solve(cfg,f){
  globalThis.GA_motion(cfg,f,x,lerp)
  for(let key in motion.meters)read[key]=x[motion.meters[key]]
  for(let j=0;j<moving.length;j++){
   const [i,moves,rot,initial,b]=moving[j]
   const r=rest[i],q=mat[i]
   if(rot.length){
    let z=-initial
    for(let k of rot)z+=x[k]
    let c=Math.cos(z),s=Math.sin(z)
    for(let l=0;l<12;l+=4){
     q[l]=c*r[l]-s*r[l+1]; q[l+1]=s*r[l]+c*r[l+1]
    }
   }
   for(let [idx,k]of moves)q[idx+12]=x[k]
   for(let l=0;l<b.length;l++)weights[i][l]=x[b[l]]
  }
  for(let i=0;i<mat.length;i++){
   const p=links[i];if(p<0)world[i].set(mat[i]);else mul(world[p],mat[i],world[i])
  }
  return world
 }
 return {x,solve,read,world,weights,members}
}
module.exports={graph,law}
