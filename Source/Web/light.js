import * as T from 'three'
function desktop(r){
 // Rectangular studio panels in linear luminance. Generated locally.
 const w=512,h=256,pix=new Float32Array(w*h*4),p=new T.Vector3(),up=new T.Vector3(0,1,0)
 const strips=[
  [[-1.12,1.21,.8],.65,.43,[5.2,4.89,4.3]],
  [[1.02,.52,-.93],.23,1.1,[4.2,5.16,6.3]],
  [[-.1,1.4,-.4],.97,.18,[2.56,2.59,2.78]],
  [[.85,-.34,1.02],.28,.7,[2.45,2.35,2.13]],
  [[-.66,-.51,-1],.58,.38,[1.41,1.26,1.02]],
  [[-1.3,-.18,.02],.07,.82,[2.17,2.45,2.82]],
 ].map(([d,W,H,c])=>{
  let a=new T.Vector3(...d).normalize(),b=new T.Vector3().crossVectors(a,up).normalize(),t=new T.Vector3().crossVectors(b,a)
  return {a,b,t,W,H,c}
 })
 for(let i=0;i<h;i++)for(let j=0;j<w;j++){
  let phi=((i+.5)/h-.5)*Math.PI,th=((j+.5)/w-.5)*Math.PI*2,off=(i*w+j)*4
  p.set(Math.cos(phi)*Math.cos(th),Math.sin(phi),Math.cos(phi)*Math.sin(th))
  let term=.085+(.5+.5*p.y)*.145
  pix[off]=term*.98;pix[off+1]=term;pix[off+2]=term*1.07;pix[off+3]=1
  for(let {a,b,t,W,H,c} of strips){
   let f=p.dot(a)
   if(f<.39)continue
   let l=Math.max(Math.abs(p.dot(b)/(W*f)),Math.abs(p.dot(t)/(H*f)))
   if(l>1)continue
   let power=Math.min(1,(1-l)*10)*(.68+.32*p.dot(a))
   for(let k=0;k<3;k++)pix[off+k]+=power*c[k]
  }
 }
 let env=new T.DataTexture(pix,w,h,T.RGBAFormat,T.FloatType)
 env.mapping=T.EquirectangularReflectionMapping;env.needsUpdate=true
 let g=new T.PMREMGenerator(r)
 let m=g.fromEquirectangular(env)
 g.dispose();env.dispose()
 return m
}
export function surface(m,textures){
 const clear=m.n.includes('PMMA')
 const a=new T.MeshStandardMaterial({
  color:m.map!=null?0xffffff:new T.Color(...m.c),
  metalness:clear?.055:m.m, roughness:clear?.15:m.m>.7?Math.max(.218,m.r*.81):m.r,
  map:m.map==null?null:textures[m.map],
  side:T.FrontSide,envMapIntensity:clear?.45:1,
  transparent:clear,depthWrite:!clear,opacity:clear?(m.n.includes('windows')?.13:.092):1
 })
 if(clear)a.color.setRGB(.26,.33,.395)
 if(m.map!=null){a.roughness=.54;a.metalness=.022}
 a.name=m.n
 return a
}
export function studio(renderer,scene){
 renderer.outputColorSpace=T.SRGBColorSpace
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.02
 const env=desktop(renderer)
 scene.environment=env.texture
 scene.environmentIntensity=.82
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false
 function sun(color,intensity){
  let l=new T.DirectionalLight(color,intensity)
  scene.add(l,l.target)
  return l
 }
 let key=sun(0xfff3df,1.79),rim=sun(0xc6dffe,1.32),fill=sun(0xdfeafa,.47)
 key.castShadow=true
 key.shadow.mapSize.setScalar(Math.min(2048,renderer.capabilities.maxTextureSize))
 const up=new T.Vector3(),right=up.clone(),z=up.clone()
 function refresh(cam,focus,size,dirty){
  cam.updateMatrixWorld()
  right.setFromMatrixColumn(cam.matrixWorld,0);up.setFromMatrixColumn(cam.matrixWorld,1);z.setFromMatrixColumn(cam.matrixWorld,2)
  function orient(light,a,b,c){
   light.target.position.copy(focus)
   light.position.copy(focus).addScaledVector(right,310*a).addScaledVector(up,310*b).addScaledVector(z,310*c)
  }
  orient(key,-.72,1.1,.88);orient(rim,.82,.39,-.75);orient(fill,.56,-.48,.745)
  let d=Math.max(9,size)*.652,sc=key.shadow.camera
  Object.assign(sc,{left:-d,right:d,top:d,bottom:-d,near:24,far:1018})
  sc.updateProjectionMatrix()
  key.shadow.bias=-.000008*size/71
  key.shadow.normalBias=.00073*size
  if(dirty)renderer.shadowMap.needsUpdate=true
 }
 return {refresh}
}
