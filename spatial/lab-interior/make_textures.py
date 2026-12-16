"""Generate original periodic PBR texture maps. Requires numpy, Pillow, scipy."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
out=Path(__file__).resolve().parent/'textures';out.mkdir(exist_ok=True)
N=512
rng=np.random.default_rng(187)
y,x=np.mgrid[0:N,0:N]*2*np.pi/N
fine=rng.normal(0,1,(N,N))
cloud=gaussian_filter(fine,18,mode='wrap');cloud/=cloud.std()
grain=gaussian_filter(fine,(.7,5),mode='wrap');grain/=grain.std()
vein=np.sin(7*x+3*y+1.7*cloud+np.sin(3*y))
stone=np.clip(vein**14*.65+cloud*.12,-1,1)
wood=np.sin(24*x+2*np.sin(3*y)+1.8*cloud)+.5*np.sin(53*x+2*np.sin(2*y))
cloth=.55*np.sin(180*x)*np.sin(180*y)+.22*fine
for name,base,height,amount in [
 ('ceramic',(155,165,162),cloud,.025),('wall',(171,181,181),cloud,.025),
 ('rubber',(62,78,80),cloth,.05),('steel',(113,128,131),grain,.025)]:
 rgb=np.clip(np.array(base)[None,None,:]*(1+amount*height[:,:,None]),0,255).astype('uint8')
 Image.fromarray(rgb).save(out/(name+'-color.png'))
 dx=(np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*.18
 dy=(np.roll(height,-1,axis=0)-np.roll(height,1,axis=0))*.18
 n=np.stack((-dx,-dy,np.ones_like(dx)),axis=2);n/=np.linalg.norm(n,axis=2)[:,:,None]
 Image.fromarray(np.uint8(np.clip((n*.5+.5)*255,0,255))).save(out/(name+'-normal.png'))
