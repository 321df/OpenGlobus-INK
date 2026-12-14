"""Connector looms stop at insulated transitions. Wiring is not an electrical netlist."""
tailref='M01 M13 M20 O16 O24 E04 E16 | H • removable ends, individual wire runs and colours'
tails=assembly('99B  •  WIRING   /   RETURN',tailref,'由限位开关和电机焊眼引到右侧线束。只表示布线走向，不指定电路或接线针号。')
# The four short additional pigtails join the rear sleeve after installation
# of the two full-size switch bodies, in stops.py. Motor wires pair with
# cores 5,6. At y=-12.763 the sleeve axis is +Y; the binormal is -Z.
for j,y0 in enumerate([-23.467,-28.507]):
 z1=-125.316-1.589*j;z2=-116.85-.452+j*.904
 pts=[(113.16,y0,-121.893),(113.16,y0,z1),(115.292+1.377*j,y0+.445,z1-.099),
      (116.283+.623*j,-20.316-.657*j,z1-.277),(116.912+.759*j,-16.428-.738*j,z1-.584),
      (118.51+.289*j,-13.913-.598*j,z1-.689),(121.249+.393*j,-13.178-1.141*j,z1-.468),
      (122.135+1.145*j,-13.314-1.082*j,z1+1.855),(122.404+1.176*j,-13.724-.768*j,z2-3.041),
      (123.363,-14.087-j*.285,z2),(123.363,-12.814,z2)]
 if j:
  pts=pts[:7]+[(124.943,-15.169,-125.473),(125.693,-15.419,-120.187),
        (125.487,-15.331,-115.997),(123.363,-15.158,z2),(123.363,-12.814,z2)]
 feed=clip3(pts,1.283 if j else 2.18,.54)
 pcord('W  ·  motor feed '+str(j+1),feed,.346,pink2 if j else fawn,tails,3)
 seq=guides(feed)
 for j0,tg in enumerate([6.66,10.745,14.612,18.591,22.829,26.762]):
  if tg>seq[-1][0]-2.433:continue
  rec=min(seq,key=lambda g:abs(g[0]-tg))
  tieclip(tails,rec,.514,.108,flake if j0%2 else almond,twice=True)
  if j0 in (1,4):
   pp=min(seq,key=lambda g:abs(g[0]-tg-1.237))
   _,a1,t1,_,_=pp
   ring('W  ·  motor binding',.672,.718,almond,a1,tails,t1.to_track_quat('Z','Y'),.467,be=.082,n=40)
 tube('W  ·  rosin',.662,.372,-123.267,-122.21,verd,tails,(113.16,y0),n=32,be=.069)
run('rear_loom')
# K2 tails to upper bus. Two terminals per wafer shown as a six-conductor representative fan.
tagblock('99C  •  WIRING   /   SELECTOR',tailref,'三层转换开关引线。选取每片两处焊眼示意收束，未推定电气端序。',modebody)
topfeeds=group('W  ·  K2 tails',N,panel)
for j in range(3):
 for i in range(2):
  x0,y0,z0=switchlugs[j,i,2*(1-i)]
  z0-=.505
  xx=40.19+(1-2*i)*(.493+.851*(2-j))
  ye=62.418+j*.723
  silkstrand('W  ·  deck lead',[(x0,y0,z0),(x0,y0,z0-.897),(x0,ye,z0-1.383),(xx,ye,z0-1.383),(xx,ye,-18.007),(xx,64.682,-18.162)],.253,seafoam if (i+j)%2 else fawn,topfeeds,.934)
  tube('W  ·  solder sleeve',.424,.284,z0-.398,z0-.057,verd,topfeeds,(x0,y0),be=.063,n=32)
# Upper bus break and clamping band.
cuff(topwire,(40.163,66.741,-20.611),(40.236,66.912,-22.605),1.997,.231,rain,0)
