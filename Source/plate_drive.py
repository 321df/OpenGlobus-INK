"""New T-S assembly. Axial thickness and separation are estimated in the joint M13/O24 fit.
The third bearing bridge solves the free end without running the shaft through the K-52 disc.
All details of the attachment and recess remain design hypotheses.
"""
def rimwork():
 ref='M13 O24 | H • visible dot, recessed web and the end cleat are interpretations'
 tagblock('81S  •  RETURN   /   STAND',ref,'钢轮取力轴的内侧支座。由柱脚和压紧螺钉连接 P1。实物只见伸出轴及轮缘，隐藏端座按传力与装配约束推定。',mounts)
 steelpt=network.r['S'].p
 tie1=(-49.348,-94.473);tie2=(-42.137,-90.483)
 bar=yzslot(steelpt,tie1,2.061)|yzslot(steelpt,tie2,2.083)|yzdisc(steelpt,3.872)
 bar|=yzslot(tie1,tie2,1.651)
 bar=clean(bar,.512)-yzdisc(steelpt,1.962,96)
 for ctr in [tie1,tie2]:bar-=yzdisc(ctr,.831,64)
 yzplate('S • bearing fork',bar,1.29,champ,42.868,mounts,.098)
 bush=group('S • back support',(0,*steelpt),mounts,RX)
 turn('S • pinion journal',[(1.126,41.644),(2.073,41.644),(2.188,41.767),(2.188,42.033),(2.302,42.082),(2.302,42.177),(1.93,42.177),(1.93,44.024),(1.815,44.185),(1.126,44.185)],cu,bush,n=96)
 st=random.getstate()
 p1=O['P1  ·  drilled sideplate']
 for j,ctr in enumerate((tie1,tie2)):
  # The mating bores are part of the P1 profile. See frames.py.
  parent=group('S • bridge posts',(0,*ctr),mounts,RX)
  turn('S • tie pillar',[(.812,43.548),(1.773,43.548),(1.851,43.633),(1.851,44.19),(1.772,44.273),(1.507,44.273),(1.436,44.4),(1.436,59.339),(1.542,59.453),(1.793,59.453),(1.847,59.526),(1.847,60.029),(1.779,60.099),(.812,60.099)],oxide,parent,n=64)
  fasten('S • tie bolt',(0,0,42.196),parent,4.236,1.113,INV,champ)
  fasten('S • tie bolt',(0,0,62.19),parent,4.441,1.108,I,steel)
 random.setstate(st)
 # Set the visible stud over a radial clearance bore without invading the key seat.
 collar=O['TR  ·  end collar'];collar.data.materials[0]=brass
 tagblock('81T  •  RETURN   /   BOSS',ref,'穿板轮端面可见小圆斑。这里以定位紧钉解释，连接细节推定。',cross)
 q=rz(.196)@RX
 axis=q@V((0.,0.,1.))
 pos=V((0.,0.,53.541))
 machine(collar,ring('_radial',.392,2.694,steel,pos+axis*1.899,cross,q,be=0,n=54))
 machine(collar,ring('_relief',.571,1.061,steel,pos+axis*2.588,cross,q,be=0,n=64))
 rd=group('T • grub screw',pos,cross,q)
 tip=turn('T • projected head',[(0,1.488),(.214,1.488),(.365,1.63),(.365,2.101),(.511,2.101),(.557,2.141),(.557,2.419),(.507,2.474),(0,2.474)],steel,rd,n=68)
 machine(tip,block('_slot',(1.32,.171,.366),steel,(0,0,2.488),rd,rz(-.536),0));rounded(tip,.017,2)
 attr(tip,'M13 轮毂的圆形标记。按紧钉建模，暂不作为主传力件。',ref,'H | 圆斑不能证明紧钉')
 # A dark rim is visible inside the teeth. Turn an actual recess on the near face.
 cog=O['T  ·  40T'];zfront=56.036-1.46
 mill=turn('_web recess',[(2.784,zfront-.34),(5.424,zfront-.34),(5.424,zfront+1.493),(5.387,zfront+1.556),(5.292,zfront+1.608),(2.91,zfront+1.608),(2.826,zfront+1.566),(2.784,zfront+1.472)],nickel,cross,n=160)
 machine(cog,mill)
 for o0 in [cog,collar,O['T  ·  boss']]:
  o0['Ref']='M13 O24 | H • machined package. See Checks/Rims.json.'
  o0.data.materials[0]=brass
rimwork()
def backing_seat():
 # M13: there is a shallow bright arc and a darker interior immediately behind the
 # gear at the P1 plane. Interpret the bright arc as a replaceable bearing seat.
 sr='M13 O24 | H • annulus and inset; cross-section conditional'
 tagblock('81U  •  RETURN   /   PLATE BORE',sr,'穿板轮后可见一圈亮边和暗部。内台阶及支承按可拆衬圈解释，照片未见其背面。',mounts)
 seat=group('T • seat datum',(0,*Ls),mounts,RX)
 shell=turn('P1  ·  T / drawn seat',[(6.783,57.986),(6.986,57.986),(7.091,58.126),(7.091,59.825),(7.146,59.965),(7.146,62.014),(7.049,62.124),(6.325,62.124),(6.325,61.351),(6.598,61.351),(6.598,58.185)],nickel,seat,n=160)
 back=turn('P1  ·  T / backing shoulder',[(2.315,57.916),(2.614,57.916),(2.777,58.097),(2.777,58.541),(2.939,58.681),(5.939,58.681),(6.144,58.491),(6.144,58.307),(6.488,58.307),(6.568,58.418),(6.568,61.313),(6.277,61.313),(6.277,62.125),(2.32,62.125)],blueblack,seat,n=160)
 for part in [shell,back]:
  attr(part,'穿板齿轮后方的支承座。实物仅见亮边，套座结构未知。',sr,'H | 与中心衬套同轴，可拆卸')
backing_seat()
