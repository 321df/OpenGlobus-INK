"""A shared slider, local to one fitting at a time. Withdraw loaded fastenings first."""
flt(cfg,'Fit_sep',1.,0.,1.,'仅在工位 50、51、52、56 拆装键、轮、销与连接套。0 为装配。')
def move_fitted_hubs():
 for idx,(rim,hb,pin,key,ang) in enumerate(hub_pairs):
  now=camera_value('Key%d'%idx,'(min(1,max(0,g)) if m==%d else 0)'%(50+idx),g=val(cfg,'Fit_sep'),m=varg)
  s=1 if idx else -1
  slide(pin,2,s*(63.2 if idx else 24.15),ease('Dowel%d'%idx,now,0.,.22))
  slide(rim,2,s*(55.5 if idx else 16.37),ease('Rim%d'%idx,now,.22,.55))
  slide(hb,2,s*(46.86 if idx else 7.267),ease('Sleeve%d'%idx,now,.55,.82))
  end=ease('Keyway%d'%idx,now,.82,1.)
  for j1,dist in enumerate(xy(4.864,ang)):slide(key,j1,dist,end)
 now=camera_value('Coupling','min(1,max(0,g)) if m==52 else 0',g=val(cfg,'Fit_sep'),m=varg)
 a=ease('Pull pins',now,0.,.31)
 for i,(pin,ang) in enumerate(coupling_pins):
  for j1,dz in enumerate(xy(7.784*(-1 if i else 1),ang)):slide(pin,j1,dz,a)
 slide(arm,2,19.983,ease('Withdraw arm',now,.31,.681))
 e=ease('Withdraw connector',now,.681,1.)
 for name in ['TR  ·  split collet','TR  ·  clamp band']:slide(name,2,9.711,e)
move_fitted_hubs()
carrierstage=camera_value('Pinion link','min(1,max(0,g)) if m==56 else 0',g=val(cfg,'Fit_sep'),m=varg)
slide(overrun,2,-11.043,ease('Separate drive shoulders',carrierstage,0.,1.))
