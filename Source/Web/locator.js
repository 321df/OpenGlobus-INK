// A fixed axonometric diagram in original assembly coordinates. The main view
// can be upside down or seen from the rear without changing this reference.
export function location(canvas,loc,expanded){
 const c=canvas.getContext('2d'),edge='#697d8c',front='#93acbc'
 const proj=([x,y,z])=>[148+.66*x-.342*(z+52),93-.686*y+.116*x+.25*(z+52)]
 const stroke=(p,color,w=1.5,close=false,fill=null)=>{
  c.beginPath()
  for(let [i,a] of p.entries())c[i?'lineTo':'moveTo'](...proj(a))
  if(close)c.closePath()
  if(fill){c.fillStyle=fill;c.fill()}
  c.strokeStyle=color;c.lineWidth=w;c.stroke()
 }
 const plate=(z)=>[[-140,82,z],[140,82,z],[140,-82,z],[-140,-82,z]]
 const line=(x,y,a,b,z=-5,color=front)=>stroke([[x,y,z],[a,b,z]],color)
 const ring=(x,y,r,z=-4,color=front)=>stroke(Array.from({length:52},(_,i)=>[x+r*Math.cos(i*Math.PI/26),y+r*Math.sin(i*Math.PI/26),z]),color,1.5,true)
 c.clearRect(0,0,canvas.width,canvas.height)
 c.lineCap='round';c.lineJoin='round'
 const a=plate(-130),b=plate(-6)
 c.setLineDash([4,5]);stroke(a,edge,1.1,true)
 for(let i of [3])stroke([a[i],b[i]],edge,1.2)
 c.setLineDash([])
 stroke([a[0],a[1],b[1],b[0]],edge,1.45,true,'#23334096')
 stroke([a[1],a[2],b[2],b[1]],edge,1.4,true,'#1b2a3588')
 stroke(b,front,1.72,true,'#10202b66');ring(-46,-3,57);ring(-46,-3,51)
 line(-104,-2,12,-2);line(-46,-60,-46,54)
 for(let y of [56,-21,-53]){
  stroke([[77,y-5,-4],[110,y-5,-4],[110,y+5,-4],[77,y+5,-4]],front,1.5,true,'#48596d61')
 }
 ring(49,-55,12);ring(105,18,10);ring(46,50,7)
 if(expanded||!loc){
  stroke(b,'#e0b682',2,true)
  return expanded?'装配位置':'正面基准'
 }
 let [p,r]=loc
 const mark=[p.x,p.y,p.z]
 const [x,y]=proj(mark),q=[p.x,p.y,-6]
 c.setLineDash([4,5]);stroke([[p.x,82,p.z],mark,q],'#efbc79',1.75);c.setLineDash([])
 const size=Math.max(7,Math.min(r*.65,43))
 c.beginPath();c.arc(x,y,size,0,Math.PI*2)
 c.fillStyle='#efb56826';c.fill()
 c.strokeStyle='#edc08a';c.lineWidth=1.8;c.stroke()
 c.fillStyle='#ffe1a8';c.beginPath();c.arc(x,y,4.3,0,Math.PI*2);c.fill()
 return (p.x<-22?'左':p.x>23?'右':'中')+(p.y<-28?'下':p.y>28?'上':'部')+' · '+(p.z<-85?'后侧':p.z>-28?'面板侧':'机架内')
}
