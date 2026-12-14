import * as T from 'three'
const slots=new Map()
globalThis.GA_chunk=(name,data)=>{
 let b=atob(data),raw=new Uint8Array(b.length)
 for(let i=0;i<b.length;++i)raw[i]=b.charCodeAt(i)
 slots.set(name,raw)
}
function script(name){
 return new Promise((resolve,reject)=>{
  const elem=document.createElement('script')
  elem.src='./data/'+name+'.js'+(location.protocol!=='file:' && (name==='table'||name.startsWith('img'))?'?v=091':'')
  elem.onload=()=>{resolve(slots.get(name));slots.delete(name);elem.remove()}
  elem.onerror=()=>reject(new Error('无法载入 '+name+'，请保留 Viewer/data 目录'))
  document.head.appendChild(elem)
 })
}
export async function data(name){
 const raw=await script(name)
 return await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
async function picture(name,maxdim,anis){
 const raw=await script(name),url=URL.createObjectURL(new Blob([raw],{type:raw[0]===255&&raw[1]===216?'image/jpeg':'image/png'})),im=new Image()
 try{
  im.src=url;await im.decode()
  let a=im
  if(im.width>maxdim){
    let c=document.createElement('canvas')
    c.width=maxdim;c.height=Math.round(im.height*maxdim/im.width)
    c.getContext('2d').drawImage(im,0,0,c.width,c.height);a=c
  }
  let tex=new T.Texture(a)
  tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=anis
  tex.wrapS=T.RepeatWrapping;tex.wrapT=T.ClampToEdgeWrapping
  tex.needsUpdate=true
  return tex
 }finally{URL.revokeObjectURL(url)}
}
export async function load(progress,cap){
 progress(.02)
 const src=JSON.parse(new TextDecoder().decode(await data('table')))
 await script('motion')
 let parts=src.chunks,packs=new Array(parts.length),textures=[]
 let finished=0
 progress(.07)
 let next=0
 async function work(){
  for(;;){
   let i=next++
   if(i>=parts.length+src.images.length)return
   if(i<parts.length){
    const [name,n]=parts[i],ab=await data(name)
    if(ab.byteLength!==n)throw Error('数据长度不符 '+name)
    packs[i]=ab
   }else{
    const k=i-parts.length
    const reduced=new URLSearchParams(location.search).get('lite')==='1'||matchMedia('(max-width: 760px)').matches
    const limit=reduced?Math.min(4096,cap.maxTextureSize):cap.maxTextureSize
    textures[k]=await picture(src.images[k][0],limit,Math.min(8,cap.getMaxAnisotropy()))
   }
   progress(.07+.8*++finished/(parts.length+src.images.length))
  }
 }
 await Promise.all([work(),work(),work()])
 return {src,packs,textures}
}
import {point, size, norms} from './points.cjs'
function reorder(a,n,d){
 let b=new a.constructor(a.length)
 for(let k=0;k<d;++k)for(let i=0;i<n;++i)b[i*d+k]=a[k*n+i]
 return b
}
export function mesh(desc,packs){
 let {v:n,o:[pack,pos],p,uv,f,morph,groups}=desc,ab=packs[pack]
 let g=new T.BufferGeometry()
 g.setAttribute('position',new T.BufferAttribute(point(ab,n,pos,p),3));pos+=size(n,p)
 g.setAttribute('normal',new T.BufferAttribute(reorder(new Int16Array(ab,pos,3*n),n,3),3,true));pos+=norms(n,p)
 if(uv){
  g.setAttribute('uv',new T.BufferAttribute(reorder(new Float32Array(ab,pos,2*n),n,2),2))
  pos+=8*n
 }
 let Wide=n<=65535?Uint16Array:Uint32Array,delta=new Wide(ab,pos,f*3),index=new Wide(f*3),ix=0
 for(let i=0;i<delta.length;i++){index[i]=ix+delta[i];ix=index[i]}
 g.setIndex(new T.BufferAttribute(index,1));pos+=delta.byteLength
 if(groups){
  let a=0
  for(let [mat,count]of groups){g.addGroup(a,count,mat);a+=count}
 }
 if(morph){
  g.morphTargetsRelative=true
  g.morphAttributes.position=morph.map(k=>{
   let a=point(ab,n,pos,k);pos+=size(n,k)
   return new T.BufferAttribute(a,3)
  })
 }
 g.computeBoundingBox();g.computeBoundingSphere()
 return g
}
// Reuse actual turns from the Blender control polyline. Transport the normal along
// the tangent. Only edges bearing the relevant mask generate triangle indices.
export function winding(q,packs,mode){
 const {n,o:[i,p],r}=q,b=packs[i],points=point(b,n,p,q.p)
 const mask=new Uint8Array(b,p+size(n,q.p),n)
 const sides=mode===0?10:mode===1?10:8
 let edges=0,rings=0,prev=false
 for(let j=0;j<n;++j){
  let curr=j<n-1&&(!mode||(mask[j]&mode))
  if(curr)edges++
  if(prev||curr)rings++
  prev=curr
 }
 const v=new Float32Array(rings*3*sides),norm=new Int16Array(v.length),idx=new Uint32Array(sides*6*edges)
 const t=new T.Vector3(),x=new T.Vector3(1,0,0),y=new T.Vector3(),ct=[],st=[]
 for(let k=0;k<sides;k++){ct.push(Math.cos(2*Math.PI*k/sides));st.push(Math.sin(2*Math.PI*k/sides))}
 let u=0,h=0
 prev=false
 for(let j=0;j<n;++j){
  let curr=j<n-1&&(!mode||(mask[j]&mode))
  if(!prev&&!curr)continue
  let a=Math.max(0,j-1)*3,b=Math.min(n-1,j+1)*3
  t.set(points[b]-points[a],points[b+1]-points[a+1],points[b+2]-points[a+2]).normalize()
  if(Math.abs(t.dot(x))>.9995)x.set(0,1,0)
  y.crossVectors(t,x).normalize();x.crossVectors(y,t).normalize()
  for(let k=0;k<sides;k++){
   let a=ct[k],b=st[k],l=x.x*a+y.x*b,m=x.y*a+y.y*b,o=x.z*a+y.z*b
   let s=(u+k)*3
   v[s]=points[3*j]+l*r;v[s+1]=points[3*j+1]+m*r;v[s+2]=points[3*j+2]+o*r
   norm[s]=l*32767;norm[s+1]=m*32767;norm[s+2]=o*32767
   if(curr){
    let g=u+k,f=u+(k+1)%sides
    idx[h++]=g;idx[h++]=f;idx[h++]=g+sides
    idx[h++]=f;idx[h++]=f+sides;idx[h++]=g+sides
   }
  }
  prev=curr;u+=sides
 }
 if(h!==idx.length||u*3!==v.length)throw Error('漆包线解码异常')
 let g=new T.BufferGeometry()
 g.setAttribute('position',new T.BufferAttribute(v,3))
 g.setAttribute('normal',new T.BufferAttribute(norm,3,true))
 g.setIndex(new T.BufferAttribute(idx,1))
 g.computeBoundingBox();g.computeBoundingSphere()
 return g
}
