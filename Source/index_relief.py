"""Interrupted index sector, taking relief off the two outside corners only.
The pinion is parked outside the 36 degree transfer phase.
Polygons are in the frame of the drive wheel. Millimetres.
"""
import math
from shapely.geometry import Polygon,Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.affinity import translate,rotate
def relieved(drive,pin):
 cutter=translate(rotate(Polygon(pin.exterior),180,origin=(0,0)),xoff=6.46)
 # Only the teeth inside the driver envelope can cut the segment. Subtract at
 # closely spaced positions then offset more than the arc between positions.
 p=cutter&Point(0.,0.).buffer(3.5,quad_segs=80)
 span=37.
 # An 0.08° grid at r=3.5 mm has a nearest-sample error < 0.00245 mm.
 n=math.ceil(span/.08)
 swept=unary_union([rotate(p,sg*(18.+span*j/n),origin=(0.,0.)) for sg in (-1.,1.) for j in range(n+1)])
 new=drive.difference(swept.buffer(.0137,quad_segs=10))
 assert new.is_valid and new.geom_type=='Polygon' and len(new.interiors)==len(drive.interiors)
 # Preserve the bore and the complete rim below the two relieved teeth.
 simplified=Polygon(Polygon(new.exterior).simplify(.00042,preserve_topology=True).exterior,drive.interiors)
 assert 0<drive.area-simplified.area<.11
 return orient(simplified,1)
