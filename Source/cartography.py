"""Draw a new Russian physical globe from gridded elevation and vectors.
The user does not need this script to open the project. No reference photograph
is projected on the globe. Designed for a 127 mm sphere with a 3.3 mm steel equator.
Run relief_data.py first. CPython, NumPy, SciPy, OpenCV, PyShp, Pillow. Optional local Windows fonts.
"""
from pathlib import Path
import sys,os,zipfile,shutil,math,hashlib,collections,csv
from math import sin,cos,radians,pi
from relief_data import CACHE,HERE,ds,verify
verify()
import cv2 as cv,numpy as np,shapefile
from scipy.io import netcdf_file
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
cv.setNumThreads(3)
PX=24;W=360*PX;H=180*PX
DEST=Path(os.environ.get('INK_PRINT',CACHE/'print'))
DEST.mkdir(exist_ok=True,parents=True)
FONTS=Path(os.environ.get('INK_FONTS',Path(os.environ.get('WINDIR','Windows'))/'Fonts'))
def path(x,y):return int(round((x+180)*PX)),int(round((90-y)*PX))
def features(key):
 with shapefile.Reader(str(CACHE/('ne_50m_'+key+'.zip')))as rr:
  for rec in rr.iterShapeRecords():
   sh=rec.shape
   a=np.array(sh.points)
   if not len(a):continue
   a=((a+[180,-90])*[PX,-PX]).round().astype(np.int32)
   ps=[a[i:j] for i,j in zip(sh.parts,list(sh.parts[1:])+[len(a)])]
   yield rec.record.as_dict(),ps
def topo():
 cache=CACHE/'isohypses.npy'
 if cache.exists():return np.load(cache)
 nc=CACHE/'relief.nc'
 with zipfile.ZipFile(CACHE/ds)as zp, zp.open('ETOPO2v2g_f4.nc')as fi,nc.open('wb')as fo:shutil.copyfileobj(fi,fo,1<<20)
 with netcdf_file(str(nc),'r',mmap=True)as f:
  assert np.allclose(f.variables['x'][[0,-1]],[-180,180])
  assert np.allclose(f.variables['y'][[0,-1]],[-90,90])
  z=f.variables['z']
  assert z.shape==(5401,10801)
  # Average over the footprint of the printed contours, excluding negative seabed.
  low=np.zeros((1080,2160),np.float32)
  for j in range(0,1080,30):
   b=z[j*5:(j+30)*5,:-1].astype(np.float32).reshape(30,5,2160,5)
   low[j:j+30]=np.maximum(0,b).mean((1,3))
  del z
 low=gaussian_filter(low[::-1],1.695)
 np.save(cache,low)
 nc.unlink()
 return low
def xyshape(col,mask):
 ar=cv.findContours(mask,cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)[0]
 result=[]
 # Reduce the number of isolated bumps below the print limit.
 for a in ar:
  if cv.contourArea(a)<7:continue
  aa=cv.approxPolyDP(a,.469,True).reshape(-1,2)
  if len(aa)<3:continue
  for j in range(2):
   h=np.roll(aa,-1,axis=0);aa=np.stack((.75*aa+.25*h,.25*aa+.75*h),axis=1).reshape(-1,2)
  result.append(np.rint(4*aa+2).astype(np.int32))
 return result
def relief():
 pal=[(205,214,147),(240,218,156),(225,140,83),(208,103,56),(168,69,46)]
 im=np.empty((H,W,3),np.uint8);im[:]=pal[0]
 z=topo()
 for t,shade in zip([220,1000,3000,4200],pal[1:]):
  contours=xyshape(shade,(z>=t).astype(np.uint8))
  cv.fillPoly(im,contours,shade,lineType=cv.LINE_AA);cv.polylines(im,contours,True,(135,89,51) if t!=220 else (130,133,74),1 if t!=1000 else 2,cv.LINE_AA)
 im[path(0,-63)[1]:]=[224,224,213]
 # Contemporary DEM provides relief only. Terrain is not a claim about the boundaries or the precise plate date.
 land=np.zeros((H,W),np.uint8)
 coasts=[]
 for rr,rings in features('land'):
  if not rings or cv.contourArea(rings[0])<8:continue
  rings=[cv.approxPolyDP(q,1.485,True)for q in rings if len(q)>3]
  if not rings:continue
  cv.fillPoly(land,rings,255);coasts.extend(rings)
 im[land==0]=(127,173,196)
 cv.polylines(im,coasts,True,(53,65,55),2,cv.LINE_AA)
 for rr,ps in features('rivers_lake_centerlines'):
  rank=rr.get('scalerank') or 0
  if rank>4:continue
  for a in ps:
   if len(a)>1 and cv.arcLength(a,False)>10:
    q=cv.approxPolyDP(a,1.31,False)
    cv.polylines(im,[q],False,(47,104,128),2 if rank<=2 else 1,cv.LINE_AA)
 for rr,ps in features('lakes'):
  if len(ps[0])<3 or cv.contourArea(ps[0])<54:continue
  qq=[cv.approxPolyDP(q,1.03,True)for q in ps if len(q)>2]
  cv.fillPoly(im,qq,(112,161,190),lineType=cv.LINE_AA);cv.polylines(im,qq,True,(43,72,82),1,cv.LINE_AA)
 # The Aral Sea on the instrument pre-dates modern shrinkage.
 a=np.array([path(*p) for p in [(58.54,45.39),(58.27,44.05),(58.4,43.91),(59.23,43.61),(59.82,43.92),(60.84,43.82),(60.78,44.55),(61.43,45.59),(60.42,45.72),(61.46,46.56),(61.11,46.81),(60.05,46.52),(59.36,46.67),(59.22,46.12),(58.53,45.94)]])
 cv.fillPoly(im,[a.astype(np.int32)],(109,162,190));cv.polylines(im,[a.astype(np.int32)],True,(46,65,67),2,cv.LINE_AA)
 return im
basefile=CACHE/'land-ink-5.png'
if 'rebuild' in sys.argv or not basefile.exists():
 plate=relief();cv.imwrite(str(basefile),plate,[cv.IMWRITE_PNG_COMPRESSION,2])
else:plate=cv.imread(str(basefile))
def stroke(seq,c,w=2,closed=False):
 pts=np.asarray([path(*p) for p in seq],np.int32)
 cv.polylines(plate,[pts],closed,c,w,cv.LINE_AA)
# Photo-visible maroon lines, traced schematically in geographical coordinates. This is a historical prop.
def frontier(pts):
 # RU5 specifies red, violet and black. Borders are abbreviated lines on a historical instrument.
 if pts[0][0]<0:shade,centre=(39,35,38),(53,47,45)
 elif pts[0][0]==19.3 or pts[0][0]==109.8 or (pts[0][0]==74.95 and pts[1][0]>75):shade,centre=(90,38,72),(143,61,91)
 else:shade,centre=(105,30,44),(161,47,47)
 stroke(pts,shade,9);stroke(pts,centre,4)
frontier([(30,70),(29,68.6),(30,66),(30.4,64),(31.5,62.8),(28,60.8),(27.9,59.8),(28.6,59.3),(24.4,59),(20,55.3),(16,54.4),(14.4,54.1),(13,54.4),(10.8,53.8),(11.7,52.3),(10.7,50.5),(12.4,50.2),(13,49.1),(14.8,48.7),(16.9,48.1),(16.1,47.5),(16.8,46.7),(13.8,46.6),(13.8,45.7)])
frontier([(19.3,41.8),(21,41.2),(22.76,41.35),(26.4,41.7),(26.3,42),(28.2,42.1)])
for seg in [[(41.5,41.5),(43.5,40.9),(44,40),(45,39.3),(46,38.8),(47.5,39.4),(48.5,38.5),(49,38.9)],[(54,37.1),(56,38.1),(57.4,37.9),(59.7,37.2),(60.6,36.8),(61.2,35.7),(63.1,36),(64.2,37.2),(66.4,37.4),(68,37.1),(69.7,37.4),(71,36.9),(71.9,37.9),(73.85,37.3),(75,37.56)],[(74.95,37.33),(77.56,35.5),(79.31,34.6),(79.21,32.42),(81.3,30.37),(83,29.49),(85.7,28.46),(88.01,27.97),(88.9,27.38),(90.45,28.32),(92.56,27.79),(94.63,29),(97.53,28.31),(98.64,25.9),(97.92,24.09),(98.8,24.17),(99.28,22.3),(100,21.44),(101.02,21.05),(101.85,22.06),(102.1,21.33),(102.96,19.5),(104.07,18.15),(105,17.03),(105.5,16.63),(105.86,15.13),(105.53,14.3),(105,13.6),(103.3,14.45),(102.35,13.51),(102.8,12.31),(103.15,10.5)],[(109.8,18.13),(110.2,20.32),(112.61,21.67),(114.23,22.7),(116.9,23.31),(119.3,25.06),(121.8,28.71),(121.44,31.38),(120.62,33.26),(119.37,35.04),(122.37,37.18),(119.58,37.99),(122.41,40.65),(124.18,39.91),(125.32,38.33),(126.57,37.78),(128.18,38.63)],[(74.95,37.33),(73.4,38.46),(73.8,39.54),(76.16,40.42),(77.71,41.01),(79.84,42.14),(80.4,43.45),(80.08,44.78),(82.31,45.24),(83.2,46.89),(85.65,47.15),(87.31,49.05),(87.99,48.17),(89.52,47.72),(91.1,45.56),(90.88,44.15),(94.33,44.21),(96.28,42.88),(98.87,42.68),(103.72,41.75),(106.91,42.39),(111.28,43.65),(114.72,44.58),(115.99,47.25),(119.22,47.78),(120.11,49.25),(119.88,50.39),(121.47,52.85),(123.6,53.5),(126.3,52.66),(127.53,50.05),(130,48.89),(133.14,48.1),(134.79,47.81),(133.36,45.58),(131.44,44.89),(131.06,43.34),(130.53,42.31)]]:
 frontier(seg)
frontier([(-124.7,49),(-99,49),(-95,49),(-90.2,48.3),(-84.6,46.7),(-82.5,45.45),(-82.7,42.19),(-80.55,42.4),(-79,43.31),(-76.91,44.03),(-74.8,45.02),(-70.92,45.06),(-69.17,47.4),(-67.8,47.05),(-67.35,45.34)])
frontier([(-117.14,32.52),(-114.65,32.5),(-111.01,31.36),(-108.18,31.38),(-106.59,31.82),(-104.41,29.61),(-102.78,28.99),(-100.66,29.44),(-99.44,26.61),(-97.56,25.94)])
# Graticule M00, M04, O03, O24. Longitude every 15°, latitude every 10°.
c=(26,37,44)
for rr,parts in features('geographic_lines'):
 if rr.get('name') in ('Tropic of Capricorn','Tropic of Cancer','Arctic Circle','Antarctic Circle'):
  y=parts[0][0,1]
  for x in range(0,W,36):cv.line(plate,(x,y),(x+21,y),(50,57,64),2,cv.LINE_AA)
for x in range(-180,180,15):
 stroke([(x,-90),(x,90)],c,3 if x%30==0 else 2)
 for y in (-20,20,-60,60):
  for k in range(1,15):
   xk=x+k;sz=.954 if k%5==0 else .518
   stroke([(xk,y),(xk,y+sz)],c,2)
 for k in range(15):
  sz=.89 if k%5==0 else .54
  for sg in [-1,1]:stroke([(x+k,sg*1.45),(x+k,sg*(1.45+sz))],c,3 if k%5==0 else 2)
for y in range(-80,81,10):
 stroke([(-180,y),(180,y)],c,3 if abs(y)in(20,60) else 2)
 for x in range(-180,180,30):
  for k in (1,2,3,4,5,6,7,8,9):
   m=.821 if k==5 else .362
   stroke([(x,y+k),(x+m,y+k)],c,2)
im=Image.fromarray(plate);del plate
ink='#171e22';paper='#eee2c9';sepia='#57392a';sea='#273952'
d=ImageDraw.Draw(im)
@lru_cache(None)
def ft(n,w='arialbd'):
 face=FONTS/(w+'.ttf')
 if not face.is_file():
  variant='Regular' if w=='arialn' else 'Bold'
  face=HERE.parent/'third_party'/('LiberationSans-'+variant+'.ttf')
 return ImageFont.truetype(str(face),n)
def label(x,y,string,n=24,col=ink,w='arialbd',anchor='mm'):
 d.text(path(x,y),string,font=ft(n,w),fill=col,anchor=anchor)
def disk0(x,y,rad,fill,outl,th,ell=True):
 px,py=path(x,y);ry=rad;rx=round(rad/max(.44,cos(radians(y))))if ell else rad
 d.ellipse((px-rx,py-ry,px+rx,py+ry),fill=fill,outline=outl,width=th)
for x in range(-180,180,15):
 for y in (20,-20,60,-60):
  if abs(y)==20 or x%30==0:label(x+1.428,y+1.08,str(x%360),43,ink,'arialnb')
  if x%30==0:label(x+1.09,y-.918,str(abs(y)),39,ink,'arialnb')
for y in [-60,-40,-20,20,40,60]:
 for x in [-150,-60,30,120]:
  disk0(x,y,29,paper,'#352720',3)
  label(x,y,str(abs(y)),35,ink,'arialnb')
for y in (-70,-50,-40,-30,-10,10,30,40,50,70):
 for x in range(-180,180,30):
  if abs(y)==40 and x in (-150,-60,30,120):continue
  label(x+1.07,y-.866,str(abs(y)),31,ink,'arialn')
# Independent occupied-label mask used for the fine Cyrillic hydrography and towns.
reserved=[]
def vacant(box,pad=4):
 a,b,c0,d0=box
 if a<1 or c0>W-1 or b<1 or d0>H-1:return False
 return not any(a<r+pad and l<c0+pad and b<bt+pad and t<d0+pad for l,t,r,bt in reserved)
def pinpoint(x,y,sz):
 a,b=path(x,y)
 reserved.append((a-sz,b-sz,a+sz,b+sz))
for x in range(-180,180,15):
 for y in [20,-20,60,-60]:pinpoint(x+1.41,y+1.042,31)
for x in range(-180,180,30):
 for y in range(-70,71,10):
  if y!=0:pinpoint(x+1.06,y-.861,24)
 for y in (-60,-40,-20,20,40,60):
  if x in (-150,-60,30,120):pinpoint(x,y,32)
# Eight numbered Soviet sites are discussed by Shirriff. O24 also shows a 9 above Mexico.
# No claim is made here as to the precise assignment of the latter mark or individual radio circuits.
sites=[(158.9,53.7,1),(44.7,42.5,2),(82.5,56.2,3),(104.2,52.65,4),(131.4,44.8,5),(33.9,45.85,6),(63.35,45.99,7),(-55.3,46.4,8),(-98.34,18.69,9)]
for x,y,k in sites:
 r=round(2*PX*180/pi/63.6)
 disk0(x,y,r,'#f4f0de','#72554a',2)
 # 4 mm station disks compensate for the longitudinal foreshortening of the sphere.
 p,q=path(x,y);rx=round(r/max(.44,cos(radians(y))))
 thumb=Image.new('L',(72,96),0);u=ImageDraw.Draw(thumb)
 u.text((36,48),str(k),font=ft(66),anchor='mm',fill=255)
 thumb=thumb.resize((round(72*rx/r),96),Image.Resampling.LANCZOS)
 im.paste(ink,(p-thumb.width//2,q-48,p-thumb.width//2+thumb.width,q+48),thumb)
 reserved.append((p-rx-3,q-r-3,p+rx+3,q+r+3))
# Red spots and white tabs seen on the photographed example. Coordinates are approximate.
marks=[(-116.8,35.28,'GDS',-1),(-80.7,28.47,'MIL',1),(-64.75,32.28,'BDA',1),(-53.05,47.34,'NFL',1),(-78.49,-2.32,'QUI',-1),(-70.71,-33.5,'AGO',-1),(-14.4,-7.93,'ACN',1),(-15.64,27.79,'CYI',-1),(-4.24,40.47,'MAD',1),(47.54,-19.04,'TAN',1),(144.79,13.57,'',1),(-158.23,21.36,'',1)]
for x,y,k,sg in marks:
 disk0(x,y,29,'#b54732','#fbdfc0',5);pinpoint(x,y,32)
 if k:
  px,py=path(x+sg*3.07,y-1.72);bb=(px-36,py-19,px+36,py+19)
  d.rectangle(bb,fill='#ecdec9',outline=ink,width=2)
  d.text((px,py),k,font=ft(28),fill=ink,anchor='mm');reserved.append(bb)
# Representative details, not an exact facsimile of the historical print. Historical toponyms where legible.
towns="""
37.62 55.75 Москва
30.3 59.92 Ленинград
60.6 56.84 Свердловск
82.9 55 Новосибирск
104.28 52.29 Иркутск
113.49 52.04 Чита
135.1 48.47 Хабаровск
131.89 43.11 Владивосток
158.6 53.04 Петропавловск
129.71 62.03 Якутск
86.2 69.4 Норильск
65.5 57.16 Тюмень
44.0 56.3 Горький
50.12 53.2 Куйбышев
44.5 48.71 Волгоград
48.05 46.35 Астрахань
49.86 40.41 Баку
44.83 41.72 Тбилиси
69.27 41.31 Ташкент
76.91 43.24 Алма-Ата
74.59 42.9 Фрунзе
58.38 37.96 Ашхабад
30.52 50.45 Киев
27.56 53.9 Минск
30.73 46.47 Одесса
32.4 55.1 Смоленск
20.51 54.71 Калининград
33.1 68.97 Мурманск
40.54 64.54 Архангельск
37.6 47.95 Донецк
73.37 54.99 Омск
92.88 56.02 Красноярск
106.9 47.91 Улан-Батор
116.39 39.91 Пекин
87.61 43.84 Урумчи
121.47 31.23 Шанхай
106.54 29.57 Чунцин
113.26 23.13 Гуанчжоу
114.16 22.28 Гонконг
121.56 25.04 Тайбэй
91.13 29.65 Лхаса
126.65 45.76 Харбин
126.98 37.56 Сеул
125.74 39.04 Пхеньян
139.71 35.68 Токио
135.51 34.68 Осака
141.35 43.06 Саппоро
77.21 28.61 Дели
72.84 18.94 Бомбей
80.27 13.08 Мадрас
90.41 23.71 Дакка
85.31 27.71 Катманду
67.01 24.87 Карачи
69.17 34.53 Кабул
51.39 35.68 Тегеран
44.42 33.32 Багдад
46.68 24.7 Эр-Рияд
51.53 25.29 Доха
58.4 23.6 Маскат
45.04 12.8 Аден
79.84 6.92 Коломбо
96.16 16.8 Рангун
100.5 13.75 Бангкок
105.85 21.03 Ханой
106.7 10.78 Сайгон
104.93 11.56 Пномпень
101.69 3.14 Куала-Лумпур
103.85 1.29 Сингапур
106.84 -6.19 Джакарта
112.75 -7.25 Сурабая
147.17 -9.44 Порт-Морсби
130.84 -12.46 Дарвин
115.87 -31.95 Перт
151.21 -33.87 Сидней
144.96 -37.81 Мельбурн
153.03 -27.47 Брисбен
174.75 -36.84 Окленд
2.35 48.86 Париж
-0.13 51.51 Лондон
-6.26 53.35 Дублин
-9.14 38.73 Лиссабон
-3.7 40.41 Мадрид
12.49 41.89 Рим
13.39 52.52 Берлин
21.01 52.23 Варшава
14.43 50.09 Прага
16.37 48.21 Вена
19.04 47.5 Будапешт
26.1 44.43 Бухарест
23.32 42.69 София
23.72 37.98 Афины
28.97 41.01 Стамбул
32.86 39.92 Анкара
33.37 35.17 Никосия
35.21 31.77 Иерусалим
10.75 59.91 Осло
18.07 59.33 Стокгольм
24.94 60.17 Хельсинки
12.56 55.68 Копенгаген
-21.94 64.15 Рейкьявик
31.24 30.04 Каир
29.91 31.21 Александрия
13.19 32.89 Триполи
10.18 36.81 Тунис
3.05 36.75 Алжир
-7.62 33.59 Касабланка
-17.46 14.69 Дакар
-8 12.64 Бамако
-4.03 5.35 Абиджан
3.38 6.45 Лагос
15.32 -4.33 Киншаса
32.55 15.5 Хартум
38.76 9.04 Аддис-Абеба
36.82 -1.29 Найроби
45.32 2.04 Могадишо
39.28 -6.82 Дар-эс-Салам
13.24 -8.84 Луанда
28.04 -26.21 Йоханнесбург
18.42 -33.93 Кейптаун
47.51 -18.88 Тананариве
-149.9 61.22 Анкоридж
-114.07 51.05 Калгари
-97.13 49.91 Виннипег
-75.7 45.42 Оттава
-73.57 45.5 Монреаль
-79.38 43.65 Торонто
-74.01 40.71 Нью-Йорк
-77.04 38.9 Вашингтон
-71.06 42.36 Бостон
-87.63 41.88 Чикаго
-104.99 39.74 Денвер
-95.37 29.76 Хьюстон
-90.07 29.95 Новый Орлеан
-80.19 25.77 Майами
-122.33 47.61 Сиэтл
-122.41 37.77 Сан-Франциско
-118.24 34.05 Лос-Анджелес
-99.13 19.43 Мехико
-82.37 23.13 Гавана
-69.9 18.47 Санто-Доминго
-90.51 14.64 Гватемала
-79.52 8.98 Панама
-66.9 10.48 Каракас
-74.08 4.61 Богота
-78.49 -0.2 Кито
-77.04 -12.05 Лима
-68.15 -16.5 Ла-Пас
-70.67 -33.45 Сантьяго
-58.38 -34.6 Буэнос-Айрес
-56.16 -34.9 Монтевидео
-46.63 -23.55 Сан-Паулу
-43.2 -22.91 Рио-де-Жанейро
-47.88 -15.79 Бразилиа
-38.51 -12.97 Салвадор
-34.88 -8.05 Ресифи
-48.48 -1.45 Белен
-60.02 -3.1 Манаус
-157.86 21.31 Гонолулу
"""
# Towns read on O03/M00 and a small sample of period-appropriate
# port/river names. Geographic positions rounded; not transcriptions
# of every lettering on the original. Preserve an inventory below.
towns+="""
66.61 66.54 Салехард
86.58 67.47 Игарка
80.53 73.51 Диксон
48.28 30.34 Абадан
49.66 58.60 Киров
161.30 68.75 Черский
150.81 59.56 Магадан
123.94 47.34 Цицикар
96.10 21.96 Мандалай
108.33 22.82 Наньнин
125.61 7.07 Давао
110.35 20.03 Хайкоу
115.22 -8.66 Денпасар
130.40 33.59 Фукуока
121.57 29.87 Нинбо
118.78 32.07 Нанкин
74.34 31.54 Лахор
69.59 42.32 Чимкент
74.87 31.63 Амритсар
58.97 53.41 Магнитогорск
140.72 41.77 Хакодате
98.34 7.88 Пхукет
147.33 -42.88 Хобарт
166.45 -22.27 Нумеа
178.44 -18.14 Сува
-171.75 -13.83 Апиа
-149.57 -17.54 Папеэте
144.75 13.48 Аганья
159.95 -9.43 Хониара
134.48 7.34 Корор
-165.40 64.50 Ном
-135.06 60.72 Уайтхорс
-86.25 12.14 Манагуа
-84.08 9.94 Сан-Хосе
-77.35 25.04 Нассау
-61.52 10.66 Порт-оф-Спейн
-64.19 -31.42 Кордова
-73.25 -3.75 Икитос
-35.21 -5.80 Натал
-51.23 -30.03 Порту-Алегри
-71.57 -16.40 Арекипа
-69.22 -51.62 Рио-Гальегос
-68.30 -54.81 Ушуая
-51.74 64.18 Готхоб
-8.61 41.15 Порту
-1.52 12.37 Уагадугу
-13.58 9.51 Конакри
-10.78 6.31 Монровия
-0.19 5.56 Аккра
32.56 0.35 Кампала
32.58 -25.96 Лоренсу-Маркиш
39.66 -4.05 Момбаса
31.05 -29.86 Дурбан
15.29 -4.27 Браззавиль
18.56 4.37 Банги
2.11 13.51 Ниамей
5.32 60.39 Берген
18.95 69.65 Тромсё
"""
places=[]
placed=[];seen=set()
for row in towns.strip().splitlines():
 if not row.strip():continue
 a,b,name=row.split(' ',2);a=float(a);b=float(b)
 if name in seen:continue
 seen.add(name)
 px,py=path(a,b)
 # RU5 short-wave contact towns. The adhesive VHF dots can cover the underlying city symbol.
 if name in ('Москва','Киев','Алма-Ата','Новосибирск','Хабаровск') and vacant((px-13,py-13,px+13,py+13),1):disk0(a,b,15,paper,'#674637',3)
 if name=='Москва':
  for t in (0.,1.257,2.514,3.771,5.028):
   d.line((px+17*sin(t),py-17*cos(t),px+17*sin(t+2.514),py-17*cos(t+2.514)),fill='#823930',width=4)
 elif vacant((px-6,py-6,px+6,py+6),1):disk0(a,b,8,paper,ink,3)
 places.append((px,py,name));pinpoint(a,b,19 if name in ('Москва','Киев','Алма-Ата','Новосибирск','Хабаровск') else 10)
printed=0
for x,y,text in places:
 done=False
 pinned=text in ('Москва','Алма-Ата','Киев','Хабаровск','Новосибирск')
 sticky=text in ('Новосибирск','Иркутск','Петропавловск','Тбилиси','Владивосток')
 more=[(sg*w,h,('lm'if sg==1 else'rm'))for h in (16,-20,32,41,-38,53)for sg in(1,-1) for w in (18,32,54,78)]
 for n in ([39,36,33,29] if pinned else [35,32,29,26]):
  f=ft(n,'arialnb')
  d0=26 if pinned else 16
  for sx,sy,anchor in [(d0,-3,'lm'),(d0,18,'lm'),(-d0,-4,'rm'),(-d0,19,'rm'),(0,-29,'mm'),(0,29,'mm'),(d0,-23,'lm'),(-d0,-23,'rm')]+(more if sticky or pinned else more[:19]):
   p=(x+sx,y+sy)
   bb=d.textbbox(p,text,font=f,anchor=anchor)
   if not vacant(bb,3):continue
   d.text(p,text,anchor=anchor,font=f,fill=ink,stroke_width=1,stroke_fill='#ddc6a4')
   reserved.append(bb);placed.append([text,x/PX-180,90-y/PX,round(p[0]/PX-180,3),round(90-p[1]/PX,3),anchor,n]);printed+=1;done=True;break
  if done:break
 if not done:print('No room for',text)
print('Typeset',printed,len(places),flush=True)
with (DEST/'Typeset.csv').open('w',encoding='utf-8-sig',newline='') as log:
 record=csv.writer(log);record.writerow(['name','East','North','label_E','label_N','anchor','size_px']);record.writerows(placed)
def broad(x,y,label0,n,colour0,font0):
 xx,yy=path(x,y)
 for radius in (0,21,38,53,66,82,103,128):
  for dx,dy in [(0,1),(0,-1),(1,0),(-1,0),(.69,1),(-.69,1)] :
   p=(xx+round(radius*dx),yy+round(radius*dy));font=ft(n,font0);bb=d.textbbox(p,label0,font=font,anchor='mm')
   if vacant(bb,4):
    d.text(p,label0,font=font,anchor='mm',fill=colour0,stroke_width=1,stroke_fill='#d1a27f' if font0=='timesbi' else '#91b3cb');reserved.append(bb);return True
 return False
# Finer terrain and ocean captions.
shapes="""
-147 37 Т   И   Х   И   Й
-147 25 О   К   Е   А   Н
-117 -13 Т  И  Х  И  Й
-111 -25 О  К  Е  А  Н
155 21 Т   И   Х   И   Й
157 11 О   К   Е   А   Н
160 -15 Т   И   Х   И   Й
151 -20 О К Е А Н
-37 36 А Т Л А Н Т И Ч Е С К И Й
-34 25 О  К  Е  А  Н
-19 -18 А Т Л А Н Т И Ч Е С К И Й
-21 -27 О  К  Е  А  Н
72 -18 И Н Д И Й С К И Й
72 -28 О К Е А Н
20 -74 А  Н  Т  А  Р  К  Т  И  Д  А
-10 82 С Е В Е Р Н Ы Й   Л Е Д О В И Т Ы Й  О К Е А Н
"""
for row in shapes.strip().splitlines():
 a,b,t=row.split(' ',2);broad(float(a),float(b),t,40,'#243a4b','timesbd')
minor="""
52 25.35 Персидский залив
56 16.5 Аравийское
55 15 море
88 14.84 Бенгальский
88 13.55 залив
114.7 14.82 Южно-Китайское
114.95 13.11 море
123.6 27.9 Восточно-Китайское
125.15 26.46 море
134 40 Японское м.
149 51 Охотское море
162 58 п-ов Камчатка
128 17 Филиппинское
129 15.5 море
118.7 -10 Тиморское м.
112 -5 Яванское море
101.09 -0.52 Суматра
114.24 0 Калимантан
137.35 -4.68 Н о в а я   Г в и н е я
82.75 6.6 о. Цейлон
50.8 -19.7 о. Мадагаскар
157 -19.31 Коралловое море
162.42 -38 Тасманово море
130 -1.73 Серам
177 58 Берингово м.
35.3 43.2 Чёрное море
51 43.2 Каспийское м.
61.5 45.25 Аральское м.
16.85 35.25 Средиземное море
-24 67 Датский пролив
-177 -25 Тонга
-176 55 Алеутские о-ва
-144 56 залив Аляска
-91 58 Гудзонов залив
-90 24 Мексиканский залив
-75.8 15.7 Карибское море
-63.94 29 Саргассово море
-75.6 22.43 Куба
-153.32 18.1 Гавайские о-ва
-90.5 -2.38 Галапагосские о-ва
-60 -49 Фолклендские о-ва
73.1 4.81 Мальдивские о-ва
-28.58 38 Азорские о-ва
0 1 Гвинейский залив
82 60.2 Обь
59.74 63 Урал
117.2 61.42 Лена
87.4 63.8 Енисей
39.46 47.02 Дон
81 25.03 Ганг
71.2 27.76 Инд
112.25 30.69 Янцзы
127.31 51.52 Амур
105.05 4.39 Малакка
101.36 10.77 Сиамский залив
151.31 5.45 Каролинские о-ва
146.7 18.14 Марианские о-ва
127.91 24.08 о-ва Рюкю
155.52 47.67 Курильские о-ва
111 -7.49 Ява
114.3 4.38 Бруней
46.78 68.11 Баренцево море
78.42 76 Карское море
129.23 76 море Лаптевых
172.45 69.83 Восточно-Сибирское м.
-23.6 16.2 о-ва Зелёного Мыса
-64.23 6.45 Ориноко
-51.13 -17.21 Бразильское плоскогорье
-167 -14.30 о-ва Самоа
-140.61 -10.72 Маркизские о-ва
"""
for row in minor.strip().splitlines():
 a,b,t=row.split(' ',2);p=path(float(a),float(b));f=ft(27,'arialnb');bb=d.textbbox(p,t,font=f,anchor='mm')
 if vacant(bb,1):
  d.text(p,t,font=f,fill=sea,anchor='mm');reserved.append(bb)
for a,b,t in [(94,33.67,'Т И Б Е Т'),(88.54,47.9,'А л т а й'),(109,43,'Г О Б И'),(32,65,'Карелия'),(86,64,'З А П.  С И Б И Р Ь'),(116,64,'С Р Е Д Н Я Я  С И Б И Р Ь'),(127,57,'Алдан'),(65,29,'Белуджистан'),(78,24,'И Н Д О С Т А Н'),(10,24,'С А Х А Р А'),(21,-21,'К А Л А Х А Р И'),(-5,30,'А т л а с'),(-66,-5,'А М А З О Н К А'),(-74,-10,'А Н Д Ы'),(-108,40,'К о р д и л ь е р ы'),(134,-25,'А В С Т Р А Л И Я'),(-41,73,'Г Р Е Н Л А Н Д И Я'),(-116,66,'Маккензи')]:
 broad(a,b,t,25,'#573525','timesbi')
# Inventory records include uncertainty about the registration of a numbered dot.
with (DEST/'Marks.csv').open('w',encoding='utf-8-sig',newline='') as w:
 writer=csv.writer(w);writer.writerow(['East','North','circle_or_label','class'])
 writer.writerows([(x,y,k,'按照片估位，台站身份未另核')for x,y,k in sites]);writer.writerows([(x,y,k,'按照片估位，缩写及位置不作为史证')for x,y,k,sg in marks])
im.save(DEST/'Globus_relief.jpg',quality=97,subsampling=0)
print(W,H,DEST)
