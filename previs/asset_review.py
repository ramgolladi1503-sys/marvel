"""Produce visual inventory sheets and candidate upgrade links for all inherited assets."""
from pathlib import Path
from PIL import Image,ImageDraw
import json
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction';dest=O/'asset-review';dest.mkdir(exist_ok=True)
assets=json.loads((R/'data/R7_asset_manifest.json').read_text())['assets']
upgrades={'asgard':'asgard_arrival_v2','wakanda':'wakanda_valley_v2','new_york_2012':'manhattan_2012_v2',
 'afghanistan_cave':'stark_cave_device_v1','stark_workshop':'stark_workshop_study_v1'}
rows=[]
for start in range(0,len(assets),12):
 sheet=Image.new('RGB',(1440,4*260),(7,17,30));d=ImageDraw.Draw(sheet)
 for j,a in enumerate(assets[start:start+12]):
  x=(j%3)*480;y=(j//3)*260
  for k,angle in enumerate(['0','1.35']):
   p=O/'captures'/f"{a['id']}-{angle}.png"
   with Image.open(p) as im:
    im=im.convert('RGB');im.thumbnail((236,211));sheet.paste(im,(x+k*240,y))
  d.text((x+8,y+218),a['id'],fill=(226,184,103))
  d.text((x+8,y+235),'VISUAL REVIEW REQUIRED',fill=(150,231,206))
  rows.append({'id':a['id'],'sha256':a['sha256'],'studyViews':[f"captures/{a['id']}-0.png",f"captures/{a['id']}-1.35.png"],'candidateUpgrade':upgrades.get(a['id']),'visualStatus':'REVIEW_REQUIRED','requiredReview':['location and continuity','silhouette and scale','materials and lighting','camera clearance','event suitability']})
 sheet.save(dest/f'sheet-{start//12+1:02}.png')
(O/'ASSET_REVIEW_QUEUE.json').write_text(json.dumps(rows,indent=2))
print('Prepared',len(rows),'asset review entries')
