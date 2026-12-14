import * as T from 'three'
// The orthographic depth buffer is linear in millimetres. Reconstruct the local
// tangent from the less discontinuous neighbour on each side. Accumulate contact
// shading at two scales in one pass. No second geometry pass or baked shadows.
const fragment = /* glsl */`
uniform sampler2D colour;
uniform sampler2D depth;
uniform vec2 pixel;
uniform float thickness;
uniform float scale;
uniform float radius;
varying vec2 tex;
float z(vec2 xy){return texture2D(depth,xy).x;}
float noise(vec2 uv){
 return fract(52.982011*fract(dot(uv,vec2(0.06711056,0.00583715))));
}
float grad(vec2 xy,vec2 dir,float z0){
 float a=z0-z(xy+dir);
 float b=z(xy-dir)-z0;
 return (abs(a)<abs(b)?a:b)*thickness;
}
void main(){
 vec4 src=texture2D(colour,tex);
 float d=z(tex);
 if(d<0.99999 && src.a>.04){
  vec3 n=normalize(vec3(-grad(tex,vec2(pixel.x,0.),d),-grad(tex,vec2(0.,pixel.y),d),scale));
  float phi=6.2831853*noise(floor(gl_FragCoord.xy));
  vec2 v=vec2(cos(phi),sin(phi));
  float shade=0.,zoom=radius*scale;
  for (int i=0;i<32;i++){
   float u=(float(i)+.6)/32.;
   float r=2.+radius*u*u;
   vec2 xy=floor(r*v+.5);
   float zb=z(tex+xy*pixel);
   vec3 w=vec3(xy*scale,(d-zb)*thickness);
   float d2=max(1.e-6,dot(w,w));
   float g=max(0.,dot(n,w)*inversesqrt(d2)-.069);
   float near=zoom*zoom;
   shade+=g*near/(near+.91*d2);
   v=mat2(-.7373689,.6754903,-.6754903,-.7373689)*v;
  }
  float ao=exp(-6.85*shade/32.);
  src.rgb*=vec3(.125+.875*ao,.143+.857*ao,.184+.816*ao);
 }
 gl_FragColor=src;
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}
`
export function post(r){
 const size=new T.Vector2(),depth=new T.DepthTexture(1,1,T.UnsignedIntType)
 depth.magFilter=T.NearestFilter;depth.minFilter=T.NearestFilter
 const target=new T.WebGLRenderTarget(2,2,{
  type:r.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,
  colorSpace:T.LinearSRGBColorSpace,depthBuffer:true,depthTexture:depth,
  samples:Math.min(4,r.capabilities.maxSamples),stencilBuffer:false
 })
 const mat=new T.ShaderMaterial({depthWrite:false,depthTest:false,toneMapped:true,
  uniforms:{colour:{value:target.texture},depth:{value:target.depthTexture},pixel:{value:new T.Vector2()},thickness:{value:2399},scale:{value:.3},radius:{value:47}},
  vertexShader:'varying vec2 tex; void main(){tex=uv; gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:fragment})
 const screen=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,0,1)
 screen.add(new T.Mesh(new T.PlaneGeometry(2,2),mat))
 let info=null
 return function draw(scene,camera,simple){
  if(simple){r.render(scene,camera);return {...r.info.render}}
  r.getDrawingBufferSize(size);target.setSize(size.x,size.y)
  const u=mat.uniforms
  u.pixel.value.set(1/size.x,1/size.y)
  u.radius.value=Math.max(23,Math.min(106,Math.min(size.x,size.y)*.083))
  u.thickness.value=camera.far-camera.near
  u.scale.value=(camera.right-camera.left)/(size.x*camera.zoom)
  r.setRenderTarget(target);r.render(scene,camera)
  info={...r.info.render}
  r.setRenderTarget(null);r.render(screen,cam)
  return info
 }
}
