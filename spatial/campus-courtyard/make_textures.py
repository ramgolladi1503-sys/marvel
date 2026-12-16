"""Generate original, seamless color and normal maps for the campus study."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
out=Path(__file__).resolve().parent/'textures';out.mkdir(exist_ok=True)
N=512;rng=np.random.default_rng(772)
y,x=np.mgrid[0:N,0:N];grain=rng.normal(0,1,(N,N))
cloud=gaussian_filter(grain,12,mode='wrap');cloud/=cloud.std()
def save(name,rgb,height):
 Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(out/(name+'-color.png'))
 dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.45
 dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.45
 n=np.stack((-dx,-dy,np.ones_like(dx)),axis=2);n/=np.linalg.norm(n,axis=2)[:,:,None]
 Image.fromarray(np.uint8(np.clip((n*.5+.5)*255,0,255))).save(out/(name+'-normal.png'))
# Eight courses, four bricks per course, with staggered joints.
row=y//64;xx=(x+(row%2)*64)%128;yy=y%64
mortar=(xx<4)|(yy<4)
variation=rng.uniform(.88,1.10,(8,4))[row,(x+(row%2)*64)//128%4]
h=np.where(mortar,0,1)+grain*.025+cloud*.04
rgb=np.array([145,81,56])[None,None,:]*variation[:,:,None]*(1+.035*grain[:,:,None]+.035*cloud[:,:,None])
rgb[mortar]=np.array([134,117,94])*(1+.035*grain[mortar,None])
save('brick',rgb,h)
for name,base,scale in [('limestone',(178,159,127),.035),('paving',(132,124,105),.055),('slate',(59,70,72),.055),('wood',(100,68,40),.08)]:
 h=cloud*.4+grain*.1
 if name=='wood':h+=np.sin(x*np.pi*2/512*35+np.sin(y*np.pi*2/512*3))*.4
 save(name,np.array(base)[None,None,:]*(1+scale*h[:,:,None]),h*.35)
