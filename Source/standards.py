"""Operating points, SI seconds/degrees. See References/Calibration.md.
Section 5 specifies characteristics for an INK family. The actual cone,
intermediate tooth counts and details of our photographed serial remain unknown.
"""
from fractions import Fraction
INC=51+46/60
DAY=23*3600+35*60+52
DAY_PAIRS=((15,74),(16,98),(20,120),(21,164))
DAY_CENTRES=(15.75,15.75,14.,14.)
DAY_STEPS=[60]
for small,large in DAY_PAIRS:DAY_STEPS.append(DAY_STEPS[-1]*Fraction(large,small))
assert DAY_STEPS==[60,296,1813,10878,84952]
assert DAY==DAY_STEPS[-1]
DAY_SCALE=[(-1)**j*DAY/s for j,s in enumerate(DAY_STEPS)]
INCL_SOURCE='RU5 | ИНК • 51°46′, 23h35m52s | family setting, individual serial unknown'
