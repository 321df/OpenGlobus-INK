'use strict'
// Byte-plane transpose only. Keep original float32 positions even for small
// contacts (e.g. the four roller tracks) and keep normals independently packed.
function point(ab,n,pos,v){
 if(v==='f32'){
  let lanes=new Uint8Array(ab,pos,n*12)
  let b=new Float32Array(n*3),raw=new Uint8Array(b.buffer)
  for(let j=0;j<12;j++)for(let k=j,i=j*n,end=i+n;i<end;k+=12)raw[k]=lanes[i++]
  return b
 }
 let a=new Int16Array(ab,pos,n*3),b=new Float32Array(n*3)
 for(let d=0;d<3;++d){
  let c=v[d],s=v[d+3],j=d*n
  for(let i=0;i<n;i++)b[i*3+d]=c+s*a[j+i]
 }
 return b
}
const size=(n,v)=>n*(v==='f32'?12:6)
const norms=(n,v)=>v==='f32'?(6*n+3)&~3:6*n
module.exports={point,size,norms}
