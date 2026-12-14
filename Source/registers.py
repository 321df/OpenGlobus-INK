"""Independent orbital and Earth calibration inputs; their connection to D04 and D06 follows M02."""
manualblock=assembly('87  •  ORBIT   /   TRIM','M20 M00 M02 | H','同心校准旋钮及两套独立直齿、锥齿转向输入。')
K61=O['K6 • control ↻'];K62=O['Daily correction ↻']
bind(K61,'-Hand*30/88')
bind(K62,'-East*54/44+Hand*30/88')
remove('Arbor.011')
for cap in ('Orbital clutch','Legend disc'):
 machine(O[cap],ring('Mill',1.586,31.,steel,(0,0,5.34),K61,be=0,n=64))
turn('К6  ·  orbit socket',[(1.516,-11.589),(2.71,-11.589),(2.71,-9.86),(3.04,-9.82),(3.178,-9.698),(3.178,-7.044),(3.656,-6.98),(4.392,-6.71),(4.392,2.917),(1.516,2.917)],steel,K61)
turn('К6  ·  inner spindle',[(0,-14.107),(1.37,-14.107),(1.478,-13.961),(1.478,14.01),(0,14.01)],nickel,K62)
triminfo={}
for code,kn,n0,dist,z0,ang,sg in [('M4',K61,35,14.,-10.731,'Hand*30/88',-1),('M6',K62,40,16.,-13.079,'East*54/44',1)]:
 yp,zp=network.r[code].p
 xx=39+sqrt(dist**2-(yp+55)**2)
 az=atan2(yp+55,xx-39)
 a0=(2*az+pi-pi/n0)%(tau/n0)
 # The two input wheels stay behind the bridge as the controls slide out through their bores.
 # Do not pull the rear 40T through the front transfer pinion or the front bearing plate.
 sleeve_in=bind(localrot(code+' · removable coupling',manualblock,(39.,-55.,0.)),'-Hand*30/88' if code=='M4' else '-East*54/44')
 b0=ingr(code+' · hand input',brass if sg<0 else nickel,sleeve_in,z0,n0,.4,1.099,2.76 if sg<0 else 1.52,0,6)
 hand=bind(localrot(code+' · adjuster',manualblock,(xx,yp,zp)),ang)
 # Two right angle, equal-size bevel pairs, with a common pitch apex per pair.
 face=group(code+' · mitre back',(0,0,xx),rotors[code],INV if sg<0 else I)
 v0=bevel(face,20,4.68,pi/4,1.058,steel,0,code+' · take-off')
 v1=bevel(hand,20,4.68,pi/4,.949,champ,pi/20,code+' · hand mitre')
 b1=ingr(code+' · transfer wheel',champ,hand,z0-zp,n0,.4,1.132,1.697,a0,5)
 tot=-zp-7.13
 turn(code+'  ·  stem',[(0,.61),(.77,.61),(.91,.779),(.91,tot-.19),(.821,tot),(0,tot)],steel,hand)
 flanged(code+' · pressed bush',hand,z0-zp,1.132,1.678,.935,cu,.339,.313)
 if tot>20:
  shoulder(code+'  ·  long bush',5.29,tot-8.1,1.187,hand,champ,.947)
  for u in [5.47,tot-8.49]:shoulder(code+'  ·  groove',u,u+.182,1.243,hand,iron,1.206,.019)
 triminfo[code]=(xx,yp,zp)
 # Triangular lightened escutcheons behind the panel, with a short bridge counter-bearing.
 p1=(xx,yp);p0=(39,-55)
 ap=slot(p0,p1,3.65)-disk(*p0,3.293)-disk(*p1,1.688)
 if code=='M6':ap-=disk(*p0,3.301)
 ap-=slot(tuple(p0[t]+(p1[t]-p0[t])*.393 for t in range(2)),tuple(p0[t]+(p1[t]-p0[t])*.615 for t in range(2)),1.395)
 if code=='M4':sectionP=ap
 else:sectionP=sectionP|ap
 shoulder0=group(code+'  ·  journal',(xx,yp,0),manualblock)
 tube(code+'  ·  flanged race',1.651,.94,-9.33,-6.132,cu,shoulder0,be=.103)
 tube(code+'  ·  front retainer',2.071,1.695,-7.11,-6.683,iron,shoulder0)
 shoulder(code+'  ·  ring',tot-2.455,tot-2.261,1.197,hand,nickel,.942)
plank('K6  ·  floating bridge',clean(sectionP,.071),1.113,dural,(0,0,-7.831),manualblock,be=.079)
# Extend the former daily witness quill into the new gear. Preserve two visible motion indicators.
e4=O['E4 • day output ↻'];e2=O['Earth • half hour ↻']
for k in ['Daily hand','Pip.001','Input disk','Pip']:
 O[k].location.z+=2.567
turn('E4  ·  tubular coupling',[(1.535,10.966),(1.877,10.966),(1.877,11.68),(1.484,11.68),(1.484,14.038),(.86,14.038),(.86,11.636),(1.535,11.636)],champ,e4)
shoulder('E2  ·  pilot',11.646,14.035,.751,e2)
# Extend the output pinion to the drive-side support through the existing bushing.
or0=O['Orbit • reducer ↻']
shoulder('OR · extension',-11.05,-6.59,1.384,or0)
snap('OR · catch',or0,-11.197,1.103,t=.19)
potbase=assembly('88  •  FEEDBACK   /   TRACK','M23 E13 M02 | H','轨道角电位器。输入来自 D5。内部集电环、滑触臂和绕线为功能推定。',(27.456,*network.r['P3'].p),B,Q(Y,-pi/2))
potro=bind(localrot('PT · wiper',potbase),'-G')
# Stepped shell, slip track, contact-supported rotor, peripheral winding and a removable cover.
profile('PT · housing',[(1.823,.024),(9.414,.024),(9.967,.514),(10.206,.514),(10.206,.846),(11.83,.846),(11.943,1.027),(11.943,1.462),(11.728,1.561),(11.728,4.752),(11.973,4.808),(11.973,5.18),(11.693,5.21),(11.693,7.316),(11.485,7.503),(10.955,7.503),(10.955,3.062),(1.823,3.062)],dural,potbase,n=120)
shoulder('PT · guide',-.272,3.503,1.787,potbase,cu,1.081)
shoulder('PT · mica base',3.115,3.828,10.825,potbase,lam,1.882)
shoulder('PT · carbon ring',3.858,4.332,9.654,potbase,blueblack,7.332)
shoulder('PT · return ring',3.858,4.302,5.934,potbase,cu,4.76)
shoulder('PT · peripheral varnish',1.576,4.659,11.97,potbase,lam,11.754)
for i0 in range(9):toroid('PT · resistance band',potbase,(0,0,1.772+i0*.333),12.105,.116,cu if i0 not in (0,8) else oxide,nn=112,m=12)
shoulder('PT · collet',3.888,6.639,2.04,potro,steel,1.063)
for yoff in (-.59,.59):
 pp=slot((1.9,yoff),(8.67,yoff),.421)-disk(0,0,2.052)
 plank('PT · sprung finger',pp,.266,cu,(0,0,5.553),potro,be=.061)
 for rr0,height in [(8.658,4.358),(5.36,4.334)]:
  ring('PT · contact',.326,5.371-height,nickel,(rr0,yoff,(5.371+height)/2),potro,be=.089)
shoulder('PT · cap',6.885,7.411,10.838,potbase,oxide,2.317)
shoulder('PT · retaining bezel',7.536,7.739,11.288,potbase,nickel,10.354)
ctx=group('PT · cover bolts',N,potbase)
for a0 in [0,pi,pi/2,-pi/2]:
 pos=xy(8.,a0)
 ring('PT · button',.74,.26,nickel,(*pos,7.571),ctx,be=.113)
 block('PT · driver slot',(.91,.127,.011),iron,(*pos,7.707),ctx,rz(a0+.34),.003)
terminal=rect(12.4,3.161,.63,0,12.1)-disk(0,0,12.393,128)
for x in [-4,0,4]:terminal-=disk(x,12.98,.374)
plank('PT · phenolic strip',terminal,1.216,lam,(0,0,3.638),potbase,be=.062)
for x in [-4,0,4]:
 ring('PT · tap',.324,2.38,nickel,(x,12.98,3.761),potbase,be=.064)
 ring('PT · solder eye',.592,.35,brass,(x,12.98,5.161),potbase,ri=.26,be=.052)
