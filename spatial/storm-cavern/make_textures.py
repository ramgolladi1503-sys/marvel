"""Create original seamless rock, sediment and water PBR maps."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
out=Path(__file__).resolve().parent/'textures';out.mkdir(exist_ok=True)
N=512;rng=np.random.default_rng(384)
y,x=np.mgrid[0:N,0:N]*2*np.pi/N
fine=rng.normal(0,1,(N,N))
def blur(s):
 a=gaussian_filter(fine,s,mode='wrap');return a/a.std()
cloud=blur(18);medium=blur(4);grain=blur(.7)
strata=np.sin(19*y+2*np.sin(3*x)+1.5*cloud)
rock=.30*cloud+.22*medium+.16*grain+.32*strata
silt=.55*cloud+.23*medium+.18*grain
water=.35*np.sin(14*x+3*np.sin(5*y))+.22*np.sin(21*y+np.sin(7*x))+.08*medium
for name,base,h,strength in [('basalt',(82,87,86),rock,.16),('sediment',(104,91,73),silt,.10),('water',(57,87,91),water,.06)]:
 rgb=np.array(base)[None,None,:]*(1+strength*h[:,:,None])
 Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(out/(name+'-color.png'))
 dx=(np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*.5
 dy=(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*.5
 n=np.stack((-dx,-dy,np.ones_like(h)),axis=2);n/=np.linalg.norm(n,axis=2)[:,:,None]
 Image.fromarray(np.uint8(np.clip((n*.5+.5)*255,0,255))).save(out/(name+'-normal.png'))
