"""Structural returns for the motor and the two sight ports."""
ap='M13 O24 O01 M20 | B/H • concealed clamps and fasteners'
mounts=assembly('86  •  SUPPORTS   /   LANDING',ap,'双孔梁翻边、铝座、行程侧板及电机抱箍支座。支架背面为包络推定。')
# Left flange joins the twin-port web, bearing frame and motor mounting tray.
pt=Ls
poly=rect(23.9,23.85,1.39,110.31,-50.29)
poly-=yzdisc(pt,2.892)
poly-=yzdisc(network.r["S"].p,2.56)
poly-=rect(6.75,6.107,.791,99.732,-39.32)
poly-=rect(6.45,6.77,1.25,117.89,-52.175)
poly-=rect(8.01,6.853,1.33,105.3,-43.176)
for p in lugs:poly-=yzdisc(p,.84)
yzplate('LM • folded return',poly,2.226,alu,63.298,mounts,.104)
for p in lugs:
 tapping((64.432,*p),mounts,4.12,1.078,RX)
# Right cheek with four shoulder pads aligned on the stop base. Slot passes the power coupling.
pbase=rect(34.69,31.79,2.21,104.85,-51.16)|rect(10.6,19.02,.97,97.27,-31.12)
pbase-=yzdisc(pt,3.045)
pbase-=rect(7.02,14.,1.79,96.32,-51.2)
pbase-=yzdisc((-43.2,-112.36),3.095)
# Relief behind the starboard inspection opening on the beam. It is not a journal.
pbase-=yzdisc((-54.765,-113.1),3.727)
pbase-=rect(4.47,13.47,1.28,117.5,-50.91)
pbase-=yzdisc((-29.86,-97.56),2.905)
# The lower chassis tie supports the far end of the stop carrier (O01, inferred bend).
pbase|=yzslot((-63.08,-106.812),(-81.334,-106.656),3.101)
pbase-=yzslot((-69.284,-106.59),(-76.32,-106.661),1.238)
for n in ['Standoff.004','Standoff.005','Standoff.006','Standoff.007']:
 xx,yy,zz=O[n].location
 pbase-=yzdisc((Ls[0]+yy,Ls[1]-xx),.743)
yzplate('LM • stop side bracket',clean(pbase,.38),1.54,oxide,117.126,mounts,.101)
# Upper tie and web edge; visibility channel deliberately leaves the shaft uncovered in the middle.
block('LM • cap return',(15.91,2.38,3.047),dural,(105.236,-59.08,-118.181),mounts,be=.17)
block('LM • cheek return',(3.045,5.755,5.635),dural,(114.76,-58.481,-119.416),mounts,be=.21)
# Lower lug under the vertical web on the terminal side.
block('LM • terminal foot',(1.173,4.74,2.73),alu,(115.709,-39.2,-120.896),mounts,be=.13)
# Motor clamp is carried by a contoured bridge, with a lightening window and counterbored seats.
strap=rect(51.76,23.99,2.27,90.363,-19.001)|rect(14.31,28.5,3.04,108.0,-21.86)
strap-=disk(MX+1.79,MY+3.1,8.39,76)
strap-=disk(73.14,-23.98,4.26)
strap-=slot((105.62,-23.5),(110.78,-23.5),2.156)
strap-=rect(11.36,9.47,1.97,67.77,-4.995)
lobe=[]
for px in (MX-15.47,MX+18.11):
 pp=(px,MY+4.97);lobe.append(pp)
 strap-=disk(*pp,1.081)
for pp in [(68.,-14.14),(68.,-27.06),(111.,-31.39)]:
 strap-=disk(*pp,.794)
plank('LM • clamp deck',clean(strap,.196),1.53,champ,(0,0,-102.174),mounts,be=.102)
for px,py in lobe:
 ring('LM • clamp land',2.04,.147,dural,(px,py,-103.036),mounts,ri=1.171,be=.031)
 fasten('LM • block screw',(px,py,-101.39),mounts,1.66,1.338)
for px,py in [(68.,-14.14),(68.,-27.06),(111.,-31.39)]:
 fasten('LM • tray bolt',(px,py,-102.962),mounts,3.25,1.08,INV)
 foot=rect(6.34,5.08,.64,px,py)-disk(px,py,.774)
 plank('LM • fixing tab',foot,2.004,alu,(0,0,-100.387),mounts,be=.069)
# Rib tying the left pair of bridge feet to the back of the bearing plate.
rimf=rect(3.352,17.25,.46,99.709,-20.56)-yzdisc(network.r['K'].p,2.452)
yzplate('LM • left web rib',rimf,2.591,champ,63.5,mounts,be=.113)
block('LM • right web rib',(2.125,4.34,3.139),champ,(115.256,-31.341,-99.803),mounts,be=.152)
# A load-spreading closure on the central motor bearing and a fork visible through the slot.
# Bearing plate meets a lip behind the window, not in the drilled screw bosses.
block('LM • lip',(4.91,1.822,.662),alu,(MX-8.94,MY-27.448,MZ-5.805),mounts,be=.091)
block('LM • cap lug',(2.76,2.008,.241),dural,(MX-14.26,MY-41.642,MZ-6.081),mounts,be=.071)
# Precision split bush which supports the cross-shaft close to the main frame.
xring('TR • inner bearing',Ls,62.672,63.99,1.967,1.506,cu,mounts)
xring('TR • outer bearing ring',Ls,62.672,64.36,2.485,1.99,nickel,mounts)
