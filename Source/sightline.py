"""The north reference of the two skins must match the 100° longitude dial under the crosshair at G=0."""
for m0 in [O['Lithographed shell'],O['Lithographed shell.001']]:
 # The base map is equirectangular. Do not rotate the actual frame, mitres or paper joint at the Equator.
 for u0 in m0.data.uv_layers.active.data:u0.uv.x+=10/360
 m0.data.update()
 attr(m0,'实体铝壳上的地形印刷面。零姿态十字线为 100° E，赤道。','M00 M04 O03 O24 | B/H • graticule, geographical setting and map redrawn from open relief data.')
 m0['Longitude_origin']=100.
