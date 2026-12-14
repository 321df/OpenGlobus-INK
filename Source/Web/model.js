import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {post} from './ao.js'
import {mesh,winding} from './geometry.js'
import {graph} from './kinetic.cjs'
import {studio,surface} from './light.js'
const V=T.Vector3,mat4=new T.Matrix4()
export const fits=[50,51,52,56]
export function separation(o,f){
 if(o.View===2)return 1
 if(o.View!==0)return 0
 return o.Auto_strip&&!o.Manual?Math.max(0,Math.min(1,(f-535)/237,(1170-f)/237)):o.Explode
}
export function model(display,renderer,src,packs,textures,cfg,invalidate){
 const scene=new T.Scene(),body=new T.Group()
 scene.add(body)
 const camera=new T.OrthographicCamera(-1,1,1,-1,1,2400)
 const light=studio(renderer,scene),displayFrame=post(renderer)
 let lastRender={}
 const material=src.mats.map(a=>surface(a,textures)),geos=new Map()
 const solver=graph(src,packs)
 const special=src.coil.id
 const locator=new V(),right=new V(),temp=new V(),axis=new V(),target=new V()
 const plane=new T.Plane(new V(-1,0,0),0)
 const highlight=new T.MeshBasicMaterial({color:0xffb245,transparent:true,opacity:.52,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1.5,polygonOffsetUnits:-1.8,toneMapped:false})
 const layer=new T.Mesh(new T.BufferGeometry(),highlight)
 layer.matrixAutoUpdate=false;layer.frustumCulled=false;layer.renderOrder=31
 scene.add(layer)
 const ray=new T.Raycaster(),mouse=new T.Vector2()
 let split=false,clipping=null,hidden=new Set(),isolate=-1,chosen=-1,view=-1,fully=new Map(),objects=[],active=new Set(),count=0
 let lastHeight=0,initialFit=-1,controls,scale=392,done=null,prev=0,cameraChanged=true,loc=0
 let cachedCoil=null,coilMode=-1,shadow=true,coarse=false
 let state={camera,solver,get controls(){return controls},get visible(){return active},get active(){return chosen},get excluded(){return hidden.size},get isolate(){return isolate},get scale(){return scale/camera.zoom},get info(){return lastRender}}
 function geometry(i){
  if(i!==special){
   const k=src.nodes[i].g
   let a=geos.get(k)
   if(!a){a=mesh(src.geos[k],packs);geos.set(k,a)}
   return a
  }
  const cm=cfg.View===47?0:[46,48].includes(cfg.View)?2:1
  if(cm!==coilMode){
   if(cachedCoil)cachedCoil.dispose()
   cachedCoil=winding(src.coil,packs,cm);coilMode=cm
  }
  return cachedCoil
 }
 function hostFit(ratio){return ratio<.8?1.07:ratio<1.3?1.096:1.126}
 function resize(){
  const width=Math.max(1,display.clientWidth),height=Math.max(1,display.clientHeight),ratio=width/height
  const d=Math.min(coarse?1:1.8,window.devicePixelRatio||1)
  if(Math.abs(renderer.getPixelRatio()-d)>.01)renderer.setPixelRatio(d)
  const canvas=renderer.domElement
  if(Math.floor(width*d)!==canvas.width||Math.floor(height*d)!==canvas.height)renderer.setSize(width,height,false)
  let w=scale*Math.max(1,ratio/1.5)*.5*(document.body.classList.contains('focus')?1:hostFit(ratio))
  camera.left=-w;camera.right=w;camera.top=w/ratio;camera.bottom=-camera.top;camera.updateProjectionMatrix()
  cameraChanged=true
 }
 function pose(amount,reset=true){
  let a=src.stations[view],b=src.stations[2]
  target.fromArray(a[2]);axis.fromArray(a[3]).normalize();scale=a[4]
  if(view===0&&amount){
   const r=Math.min(1,amount*1.31)
   target.lerp(temp.fromArray(b[2]),r)
   axis.lerp(temp.fromArray(b[3]).normalize(),r).normalize()
   scale+=(b[4]-scale)*Math.min(1,amount*1.64)
  }
  if(view===74){
   lastHeight=2*(cfg.Fine-1);target.z+=lastHeight
  }
  if(view===50||view===51){let k=1-Math.min(1,cfg.Fit_sep/.55);target.x+=(view===50?10.66:-30.6)*k;if(view===51)scale-=44*k}
  camera.up.fromArray(a[5]);camera.position.copy(target).addScaledVector(axis,895);camera.zoom=1
  camera.lookAt(target)
  resize()
  if(reset||!controls){
   if(controls)controls.dispose()
   controls=new OrbitControls(camera,renderer.domElement)
   controls.minZoom=.22;controls.maxZoom=106
   controls.enableDamping=false;controls.rotateSpeed=.71;controls.panSpeed=.84
   controls.zoomSpeed=1.23;controls.zoomToCursor=true
   controls.addEventListener('change',()=>{cameraChanged=true;invalidate()})
  }
  controls.target.copy(target);controls.update();cameraChanged=true
 }
 function groups(){
  for(let obj of objects){body.remove(obj);if(obj.isInstancedMesh)obj.dispose()}
  active.clear();objects=[]
  let members=solver.members[view],classes=new Map()
  for(let i of members){
   if(isolate!==-1&&isolate!==i||hidden.has(i))continue
   active.add(i)
   let n=src.nodes[i],k=i===special?'coil':solver.weights[i]?'one'+i:n.g+'/'+n.m.join(',')
   if(!classes.has(k))classes.set(k,[])
   classes.get(k).push(i)
  }
  for(let ids of classes.values()){
   let i=ids[0],n=src.nodes[i]
   let mm=i===special?[material[src.coil.ma]]:n.m.map(k=>material[k])
   let g=geometry(i),m=mm.length===1?mm[0]:mm
   let obj
   if(ids.length>1){
    obj=new T.InstancedMesh(g,m,ids.length)
    obj.instanceMatrix.setUsage(T.DynamicDrawUsage)
    obj.frustumCulled=false
   }else obj=new T.Mesh(g,m)
   obj.matrixAutoUpdate=false;obj.userData.ids=ids
   obj.castShadow=!mm[0].transparent;obj.receiveShadow=!mm[0].transparent
   body.add(obj);objects.push(obj)
  }
  if(!active.has(chosen))chosen=-1
  layer.visible=chosen!==-1
  done=null
 }
 function select(i){
  if(!active.has(i))i=-1
  chosen=i;layer.visible=i!==-1
  if(chosen!==-1){
   layer.geometry=geometry(i);layer.updateMorphTargets();syncLayer()
  }
  invalidate()
 }
 function syncLayer(){
  if(chosen===-1)return
  layer.matrix.fromArray(solver.world[chosen]);layer.matrixWorldNeedsUpdate=true
  if(solver.weights[chosen])layer.morphTargetInfluences=solver.weights[chosen]
 }
 function update(f,force){
  let e=separation(cfg,f),separate=view!==cfg.View
  if(separate){
   view=cfg.View
   hidden.clear();isolate=chosen=-1
   pose(e);groups()
  }else if(e!==prev||initialFit!==cfg.Fit_sep&&fits.includes(view)){
   pose(e,false)
  }
  prev=e;initialFit=cfg.Fit_sep
  if(done===f&&!force)return false
  done=f;let world=solver.solve(cfg,f)
  if(view===74&&Number.isFinite(solver.read.Pitch3)){
   const dz=solver.read.Pitch3-lastHeight
   if(Math.abs(dz)>.00001){
    controls.target.z+=dz;camera.position.z+=dz;lastHeight+=dz;controls.update();cameraChanged=true
   }
  }
  for(let obj of objects){
   const ids=obj.userData.ids
   if(obj.isInstancedMesh){
    let m=obj.instanceMatrix
    for(let k=0;k<ids.length;++k)m.array.set(world[ids[k]],k*16)
    m.needsUpdate=true;obj.boundingSphere=null;obj.boundingBox=null
   }else {
    obj.matrix.fromArray(world[ids[0]])
    obj.matrixWorldNeedsUpdate=true
    if(solver.weights[ids[0]])obj.morphTargetInfluences=solver.weights[ids[0]]
   }
  }
  for(let m of material){
   if(m.name.includes('Blue phosphor')){
    m.emissive.setRGB(.21,.6,.96);m.emissiveIntensity=solver.read.EL_on*1.52
   }
  }
  syncLayer()
  return true
 }
 function draw(f,force){
  const moved=update(f,force)
  if(!display.clientWidth)return
  light.refresh(camera,controls.target,Math.min(1060,scale/camera.zoom),moved||cameraChanged)
  lastRender=displayFrame(scene,camera,coarse);cameraChanged=false
 }
 function spot(i){
  let q=geometry(i),a=mat4.fromArray(solver.world[i])
  let c=q.boundingSphere.center.clone().applyMatrix4(a)
  return [c,q.boundingSphere.radius*a.getMaxScaleOnAxis()]
 }
 function center(i,far=1){
  if(i<0)return
  const [c,r]=spot(i)
  camera.position.sub(controls.target).add(c)
  controls.target.copy(c)
  camera.zoom=Math.max(.22,Math.min(106,scale/(r*3.62*far)))
  camera.updateProjectionMatrix();controls.update();cameraChanged=true
  invalidate()
 }
 function locate(){
  if(chosen!==-1)return spot(chosen)
  if([0,1,2,3,5,35,43].includes(view))return null
  let a=src.stations[view]
  return [new V().fromArray(a[2]),a[4]*.175]
 }
 function pick(x,y,glass=false){
  const rec=renderer.domElement.getBoundingClientRect()
  mouse.set((x-rec.left)/rec.width*2-1,1-(y-rec.top)/rec.height*2)
  ray.setFromCamera(mouse,camera)
  let hits=ray.intersectObjects(objects,false),ok=hits.filter(h=>(!clipping||plane.distanceToPoint(h.point)>=0))
  const hit=glass?ok[0]:ok.find(h=>!h.object.material.transparent)||ok[0]
  return !hit?-1:hit.object.userData.ids[hit.instanceId||0]
 }
 function cut(code,amount=0){
  clipping=code
  if(!code)renderer.clippingPlanes=[]
  else{
   let j=code.at(-1),s=code.includes('-')?1:-1
   plane.normal.set(0,0,0);plane.normal[j]=s
   plane.constant=-s*(src.stations[view][2]['xyz'.indexOf(j)]+amount*scale/2)
   renderer.clippingPlanes=[plane]
  }
  cameraChanged=true;invalidate()
 }
 function conceal(i){
  if(i===-1||active.size<2)return
  hidden.add(i);groups();invalidate()
 }
 function alone(i){
  isolate=isolate===i?-1:i;groups();invalidate()
 }
 function restore(){
  isolate=-1;hidden.clear();select(-1);groups()
  cut(null);pose(prev);invalidate()
 }
 function home(){pose(prev);invalidate()}
 function zoom(a){camera.zoom=Math.max(.22,Math.min(106,camera.zoom*a));camera.updateProjectionMatrix();controls.update();cameraChanged=true;invalidate()}
 function quality(lightweight){
  coarse=lightweight
  renderer.shadowMap.enabled=!coarse
  resize();invalidate()
 }
 return Object.assign(state,{draw,resize,locate,pick,select,center,cut,conceal,alone,restore,home,zoom,quality})
}
