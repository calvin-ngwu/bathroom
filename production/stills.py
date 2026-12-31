import os
import numpy as np
from math import cos, sin

from gpu import cube, render

os.makedirs('output', exist_ok=True)
cube(0.)
angle, tilt, distance = 2.32, .88, 8.85
center = np.array([1.35, 1.60, 1.03])
eye = center + distance * np.array([sin(angle)*cos(tilt), -cos(angle)*cos(tilt), sin(tilt)])
render('fplan', eye, angle, -tilt, 35, 1350, 1510, plan=True)
for n,eye,yaw,pitch,angle in [
 ('room',[3.25,1.48,1.31],1.381,-.07,100),
 ('vanity',[1.869,1.28,1.30],0,-.127,83),
 ('bath',[1.81,2.05,1.30],1.39,-.30,88),
 ('shower',[1.976,1.616,1.36],2.077,-.153,90),
 ('entry',[2.617,1.43,1.38],1.33,-.15,108),
 ('toilet',[1.495,1.89,1.37],3.08,-.18,86)]:
 render('f'+n,eye,yaw,pitch,angle,1660 if n=='room' else 1250,1160 if n=='room' else 960,cut=n=='room')
cube(1.)
render('fdusk',[3.25,1.48,1.31],1.381,-.07,100,1550,1100,1,True)
