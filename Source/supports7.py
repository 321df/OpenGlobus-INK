"""Mount the last two time-reduction bearing centres to the fixed cheek.
Only the photographed axis train is treated as evidence; the stay pattern is H."""
def clock7():
 rnd=random.getstate();random.seed(5898)
 par=O['Earth']
 ref='M19 M08 | H 日轴跨接及止动板隐藏侧无直接视图'
 fn='从日周输出轴的两片轴承板向脉冲侧板传力。避让日轮、进给轮及相邻中继。'
 tagblock('96H  •  Day wheel bearing stays',ref,fn,par)
 pa=group('EM  ·  rigid day bridge',N,par)
 hubs=((0,-31.5),(14,-31.5));outer=((9.978,-16.809),(18.46,-10.198))
 trunk=(5.05,-30.45)
 for name,r,zc,t,holes in [('E3 • lower saddle',2.265,3.58,1.110,(1.55,1.44)),('E4 • outer saddle',2.330,10.19,.99,(1.99,1.48))]:
  ob=O[name]
  bprofile=clean(unary_union([slot(*hubs,r),slot(trunk,outer[0],1.581),slot(hubs[1],outer[0],1.711),
          slot(hubs[1],outer[1],1.387),slot(*outer,1.814),disk(*outer[0],1.989)]),.93)
  for p,h in zip(hubs,holes):bprofile-=disk(*p,h,96)
  for p in outer:bprofile-=disk(*p,.696)
  bprofile-=slot((5.714,-31.52),(9.131,-31.52),.796)
  replace(ob,plank('_bearing',bprofile,t,ob.data.materials[0],(0,0,zc),pa,be=0))
  rounded(ob,.061,2)
  attr(ob,fn,ref,'H | 跨接轮廓、支柱及紧固件据轴线避让')
 ck=O['FR  ·  pulse cheek -1']
 attr(ck,ck.get('Function','')+'；日轮桥座孔 H',ck.get('Ref','')+' + '+ref)
 for p in outer:
  boring7(ck,pa,(*p,0),14.5,17.1,.708)
  post7('EM  ·  day spacer A',pa,p,4.159,9.672,1.424,.699,dural)
  post7('EM  ·  day spacer B',pa,p,10.711,15.068,1.547,.707,dural)
  fasten('EM  ·  day stay',(*p,16.658),pa,13.472,.881,thread=2.531)
 random.setstate(rnd)
clock7()
