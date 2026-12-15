"""Make visual transition specifications from board captures, never simulated WebGL."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
import json
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction';D=O/'transitions';D.mkdir(exist_ok=True)
spec=json.loads((O/'TRANSITIONS.json').read_text())
def fit(path,size):
 with Image.open(path) as src:
  im=src.convert('RGB');im.thumbnail(size)
  out=Image.new('RGB',size,(7,17,30));out.paste(im,((size[0]-im.width)//2,(size[1]-im.height)//2));return out
for e in spec:
 e['strips']={}
 for device,w,h in [('desktop',480,300),('mobile',195,422)]:
  a=fit(O/f"screens/{e['source']}/{device}.png",(w,h));b=fit(O/f"screens/{e['destination']}/{device}.png",(w,h))
  mid=a.copy();mid.paste(b.crop((w//2,0,w,h)),(w//2,0))
  d=ImageDraw.Draw(mid);d.line((w//2,0,w//2,h),fill=(226,184,103),width=2)
  gap=12;out=Image.new('RGB',(3*w+4*gap,h+68),(7,17,30));draw=ImageDraw.Draw(out)
  for k,(im,label) in enumerate([(a,'START '+e['source']),(mid,'CHANGE / A-B COMPARISON'),(b,'HOLD '+e['destination'])]):
   x=gap+k*(w+gap);out.paste(im,(x,34));draw.text((x,12),label,fill=(226,184,103))
  draw.text((gap,h+43),f"{e['id']}  {e['mode']}  {e['duration_ms']}ms  |  Proposed UI strip",fill=(150,231,206))
  rel=f"transitions/{e['id']}-{device}.png";out.save(O/rel,optimize=True);e['strips'][device]=rel
(O/'TRANSITIONS.json').write_text(json.dumps(spec,indent=2))
print('Created',len(spec)*2,'proposed transition strips')
