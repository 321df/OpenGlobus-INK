"""Generate the public UV calibration chart. No geographic data is required."""
from pathlib import Path
import math
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
W,H=5760,2880
paper=(143,191,211); mark=(45,81,99); major=(28,64,93);minor=(92,144,166);ref=(157,55,33)
canvas=Image.new('RGB',(W,H),paper)
draw=ImageDraw.Draw(canvas)
def font(sz):
 return ImageFont.truetype(str(root/'third_party'/'LiberationSans-Bold.ttf'),sz)
def xy(lon,lat):return round(W*(lon+180)/360),round(H*(90-lat)/180)
def line(x,y,a,b,col,width):draw.line([xy(x,y),xy(a,b)],fill=col,width=width)
for lat in range(-90,91,5):
 line(-180,lat,180,lat,major if lat==0 else mark if lat%10==0 else minor,5 if lat==0 else 2 if lat%10==0 else 1)
for lon in range(-180,181,5):
 line(lon,-90,lon,90,ref if lon==0 else mark if lon%15==0 else minor,6 if lon==0 else 2 if lon%15==0 else 1)
for lon in range(-180,181):
 scale=1.5 if lon%5==0 else .6
 line(lon,-scale,lon,scale,major,3)
for lat in range(-80,81,10):
 for lon in range(-165,166,15):
  x,y=xy(lon,lat)
  if lat and lon and abs(lat)<75:draw.ellipse((x-4,y-4,x+4,y+4),fill=major)
  if lat%20==0 and lon%45==0 and lat:
   draw.text((x+10,y-9),str(abs(lat))+'°'+('N' if lat>0 else 'S'),fill=major,font=font(27),anchor='ls')
  if lat==0:
   draw.text((x,y+43),str(abs(lon))+'°'+('E' if lon>0 else 'W' if lon<0 else ''),fill=major,font=font(31),anchor='mm')
for lon in range(-180,181,30):
 for lat in [-51.6,51.6]:
  for j in range(0,30,2):line(lon+j,lat,lon+j+1,lat,ref,3)
for lon in range(-165,180,90):
 for lat in [-30,30]:
  x,y=xy(lon,lat);draw.ellipse((x-12,y-12,x+12,y+12),fill=ref,outline=(234,225,202),width=4)
(root/'build').mkdir(exist_ok=True)
canvas.save(root/'build'/'UV-test.jpg',quality=96,subsampling=0)
