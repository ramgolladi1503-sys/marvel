"""Generate editable private screen compositions and explicit proposed edge specifications."""
from pathlib import Path
import json, html, re, sys, hashlib
from board_components import component
R=Path(__file__).resolve().parents[1]; O=R/'docs/preproduction'; S=O/'screens'
sys.path.insert(0, str(R))
from cinematic.screen_visual_first18 import render as first_boards
from cinematic.screen_visual_last18 import render as last_boards
screens=json.loads((R/'previs/input/screen_work_orders.json').read_text())['screens']
# Study images are captured geometry, never a substitute for the eventual live scene.
art={'02':'universe_stage','06':'universe_stage','07':'asgard','08':'earth_828','09':'asgard','10':'bifrost_observatory','11':'asgard','15':'afghanistan_cave','16':'stark_workshop','17':'arc_reactor','18':'new_york_portal_off','19':'stark_workshop','20':'timeline_tree','23':'timeline_tree','24':'arc_reactor','25':'timeline_tree','28':'stark_workshop','33':'asgard','34':'asgard','35':'asgard'}
# Each composition has a distinct editorial panel treatment.
copy={
'01':['A journey through worlds','Enter the atlas'],
'02':['Worlds in the distance','Select a realm'],
'03':['Welcome back','Start a journey','Resume','Permissions','Browse the atlas'],
'04':['Title permissions','Select titles to reveal','Cancel'],
'05':['Your saved position','Resume journey','Start over'],
'06':['The atlas','Explore realms','Choose a destination'],
'07':['Realm selection','Focus realm','Visit realm'],
'08':['Earth · regions','New York','Malibu','Wakanda'],
'09':['World overview','Orbit','Enter world'],
'10':['Crossing the threshold','Pause','Skip crossing'],
'11':['Explore the place','Inspect landmark','Follow story','Return to atlas'],
'12':['Source library','Search titles','Filter by progress'],
'13':['Story route','Ordered recap','Companion observations'],
'14':['Reveal this title?','Continue','Cancel'],
'15':['Scene arrival','Establish','Inspect focal point'],
'16':['Camera movement','Pause','Replay'],
'17':['Object inspection','Inspect details','Return to scene'],
'18':['Compare states','Before','After'],
'19':['Story sequence','Previous','Current','Next'],
'20':['Relationships','Related record','Permission required'],
'21':['Companion gallery','Separate observations','Return to recap'],
'22':['Character index','Search characters','Select character'],
'23':['Character journey','Variant A','Variant B','Related events'],
'24':['Artifact atlas','Inspect object','History'],
'25':['Parallel histories','Continuity A','Continuity B'],
'26':['Universal search','Stories','Places','People','Objects'],
'27':['Curated routes','Engineering journey','Explore route'],
'28':['Source record','Event ID','Evidence type','Source link'],
'29':['Chapter complete','Review progress','Return to atlas'],
'30':['Journey journal','Recent scenes','Bookmarks','Saved routes'],
'31':['Loading scene','Keep current view','Cancel'],
'32':['Scene unavailable','Source description','Return'],
'33':['Return to previous place','Restore view','Return'],
'34':['Reduced motion','Still view','Read source'],
'35':['Explore the atlas','Open bottom sheet','Inspect','Back'],
'36':['Settings','Motion','Sound','Detail','Permissions','Credits']}
descriptions={
'01':'Explore the places, objects and choices that connect stories.',
'02':'Asgard · Wakanda · New York',
'03':'Choose a starting point for your visit.',
'04':'Only titles you select will reveal their story details.',
'05':'Return to your last saved view and continue exploring.',
'06':'Choose a realm to begin your journey.',
'07':'Focus on a realm to see its available routes.',
'08':'Choose a region to explore its connected stories.',
'09':'Orbit the world or enter to explore its landmarks.',
'10':'Continue to the destination when you are ready.',
'11':'Select a landmark to discover its story.',
'12':'Find a film, special or episode in the indexed library.',
'13':'Follow the ordered recap or browse separate observations.',
'14':'This destination contains story details. Reveal it now?',
'15':'Explore the scene before following the camera.',
'16':'Follow the camera toward the focal point.',
'17':'Inspect the object and follow its recorded history.',
'18':'Switch between the two recorded world states.',
'19':'Move through the permitted beats at your own pace.',
'20':'Follow a labeled connection to another record.',
'21':'Supplementary observations remain separate from the recap.',
'22':'Find a character in your permitted stories.',
'23':'Explore distinct variants and their associated events.',
'24':'Inspect an artifact and follow its history.',
'25':'Compare separate histories on independent rails.',
'26':'Search the available records by category.',
'27':'Choose an editorial journey through connected stories.',
'28':'Review the source pointer and evidence classification.',
'29':'Your progress is saved. Choose where to go next.',
'30':'Return to a recent scene, bookmark or saved route.',
'31':'Preparing the next view. Your current position is preserved.',
'32':'This scene has no verified visual study yet.',
'33':'Return to the previous view with your selection preserved.',
'34':'Use the still view and read the available source details.',
'35':'Focus a realm and open its details below.',
'36':'Manage your viewing preferences and title permissions.'}
esc=lambda x:html.escape(str(x),quote=True)
css="""*{box-sizing:border-box}html,body{margin:0;background:#07111e;color:#f4f0e6;font-family:Arial,sans-serif}body{height:100vh;overflow:hidden}.board{height:100%;position:relative;overflow:hidden;background:radial-gradient(ellipse at 70% 36%,#263b50,#07111e 72%)}.world.hero{top:0;right:0;width:76%;height:100%;object-fit:cover;mask-image:linear-gradient(90deg,transparent,#000 20%)}.world{position:absolute;right:0;top:10%;width:72%;height:78%;object-fit:contain;mix-blend-mode:lighten}.controlpanel{position:absolute;right:6%;top:23%;width:37%;padding:24px;background:linear-gradient(135deg,#1a3045f2,#0b1728f5);border:1px solid #a8884e77;box-shadow:0 18px 65px #0005}.controlrow{padding:15px 8px;border-bottom:1px solid #7890a438;font-size:clamp(15px,1.4vw,22px)}.controlrow:last-child{color:#e2b867}.realms{position:absolute;right:3%;top:23%;width:55%;height:53%;display:flex;align-items:center;gap:4px}.realms figure{flex:1;min-width:0;margin:0;text-align:center}.realms img{width:100%;height:190px;object-fit:contain}.realms figcaption{color:#e2b867;font:15px Georgia,serif}.veil{position:absolute;inset:0;background:linear-gradient(90deg,#07111ef2 0%,#07111e99 24%,transparent 60%),linear-gradient(0deg,#07111e 0%,transparent 20%);pointer-events:none}header,footer,section{position:absolute}header{top:0;left:0;right:0;height:70px;border-bottom:1px solid #e2b86735;display:flex;align-items:center;justify-content:space-between;padding:0 5%;letter-spacing:.2em;font-size:12px;color:#e2b867}.brand{font-family:Georgia,serif;font-size:24px;letter-spacing:.24em}section{left:6%;top:24%;width:40%}.eyebrow{color:#e2b867;letter-spacing:.23em;font-size:12px;text-transform:uppercase}h1{font:normal clamp(38px,5.5vw,82px)/1.05 Georgia,serif;margin:20px 0 24px;letter-spacing:-.035em}.rule{height:2px;width:52px;background:#e2b867;margin:20px 0}.desc{font-size:clamp(16px,1.45vw,22px);line-height:1.55;color:#dddcd7;max-width:560px}.chips{display:flex;gap:10px;flex-wrap:wrap;margin-top:25px}.chip{border:1px solid #a9b6c255;padding:12px 16px;font-size:14px;background:#142335b8;border-radius:3px}.chip:first-child{background:#e2b867;color:#07111e;border-color:#e2b867;font-weight:bold}.sheet section{top:20%;width:52%;padding:30px;background:#102033ef;border:1px solid #e2b86755;box-shadow:0 18px 70px #0006}.sheet h1,.list h1{font-size:clamp(32px,3.8vw,60px)}.list section{width:52%;top:17%}.list .chip{display:block;width:100%;margin:0}.list .chips{display:grid;gap:8px}.rail section{top:auto;bottom:13%;width:75%}.rail h1{font-size:clamp(32px,4vw,60px)}footer{bottom:0;left:0;right:0;height:48px;padding:0 5%;border-top:1px solid #e2b86735;display:flex;align-items:center;justify-content:space-between;color:#b6c3ce;font-size:11px;letter-spacing:.12em}.study{position:absolute;right:5%;bottom:10%;font-size:10px;color:#96e7ce;letter-spacing:.16em}.line{position:absolute;left:10%;right:10%;top:50%;height:1px;background:linear-gradient(90deg,transparent,#e2b867,transparent)}@media(max-width:600px){header{height:56px;padding:0 18px;font-size:9px}.brand{font-size:17px}header span:last-child{display:none}.world,.world.hero{top:8%;width:100%;height:43%;mask-image:none;object-fit:cover}.realms{top:12%;left:3%;width:94%;height:33%}.controlpanel{top:9%;right:6%;width:88%;padding:12px}.controlrow{padding:6px;font-size:14px}.board:has(.controlpanel) section{bottom:7%}.board:has(.controlpanel) .world{display:none}.realms img{height:110px}.realms figcaption{font-size:12px}.veil{background:linear-gradient(0deg,#07111e 0%,#07111e 43%,transparent 65%)}section,.sheet section,.list section,.rail section{left:6%;top:auto;bottom:9%;width:88%;padding:0;background:none;border:0;box-shadow:none}h1,.sheet h1,.list h1,.rail h1{font-size:38px;margin:12px 0}.desc{font-size:16px;line-height:1.4}.chips{margin-top:14px;gap:6px}.chip{font-size:13px;padding:10px 12px}footer{height:34px;font-size:8px}.study{top:50%;bottom:auto;font-size:8px}.rule{margin:12px 0}}"""
(S/'board.css').write_text(css)
css += """
html,body,.board{background:#050811}
.chip{color:#f4f0e6;font-family:inherit;cursor:pointer}.chip:hover,.chip:focus-visible{outline:2px solid #69e2f4;outline-offset:2px}
.panel-art{display:block;width:100%;height:clamp(90px,18vh,220px);object-fit:contain;background:#050811;margin-top:14px}
.world,.world.hero{object-fit:contain;mix-blend-mode:normal;mask-image:none}
.veil{background:linear-gradient(90deg,#050811f5 0%,#05081199 24%,transparent 60%),linear-gradient(0deg,#050811 0%,transparent 20%)}
@media(max-width:600px){.veil{background:linear-gradient(0deg,#050811 0%,#050811 43%,transparent 65%)}}
"""
(S/'board.css').write_text(css)
# The active visual direction uses reviewed 2D artwork only.
cin=json.loads((O/'CINEMATIC_INDEX.json').read_text())
seals=json.loads((R/'cinematic/reviewed-art.json').read_text())
policy=json.loads((R/'cinematic/art_policy.json').read_text())
artrows=[r for e in cin['events'].values() for r in e['art']]+[r for group in cin['worlds'].values() for r in group]
allowed={r['image']:r['sha256'] for r in artrows if r['status']!='HOLD_SOURCE_FIDELITY_REVIEW'
         and r['image'] not in policy['blockedPaths'] and r['sha256'] not in policy['blockedSha256']}
verified={}
def safe_studies(body):
 used=[]
 def replace(match):
  tag=match.group(0)
  src=re.search(r'src="([^"]+)"',tag)
  if not src:return tag
  rel=src.group(1).removeprefix('../../../../')
  if rel not in verified:
   path=(R/rel).resolve()
   valid=(path.is_relative_to(R) and path.is_file() and rel in allowed
          and seals.get(rel)==allowed[rel])
   if valid:
    with path.open('rb') as f:valid=hashlib.file_digest(f,'sha256').hexdigest()==allowed[rel]
   verified[rel]=valid
  if not verified[rel]:
   return '<span class="study-placeholder" style="display:block;padding:14px;color:#76e4ef">Study held for review</span>'
  used.append(rel)
  return tag
 return re.sub(r'<img\b[^>]*>',replace,body),list(dict.fromkeys(used))

def world_image(key):
 rows=[r for r in cin['worlds'].get(key,[]) if r.get('status')!='HOLD_SOURCE_FIDELITY_REVIEW']
 return rows[0]['image'] if rows else None
def event_image(key):
 rows=[r for r in cin['events'].get(key,{}).get('art',[]) if r.get('status')!='HOLD_SOURCE_FIDELITY_REVIEW']
 return rows[0]['image'] if rows else None
screen_art={'01':world_image('asgard'),'07':world_image('asgard'),
 '08':world_image('manhattan-2012'),'09':world_image('asgard'),
 '10':world_image('asgard'),'11':world_image('asgard'),
 '15':event_image('w39.4-s1'),'16':event_image('w39.4-s1'),
 '17':event_image('w39.8-s1'),'24':event_image('w39.8-s1'),
 '33':world_image('asgard'),'34':world_image('asgard'),'35':world_image('wakanda')}

sheet={'03','04','05','14','28','31','32','36'}; lists={'12','21','22','26','27','30'}; rails={'19','25','29','33'}
manifest=[]
for s in screens:
 i=s['id']; d=S/i;d.mkdir(exist_ok=True)
 aid=screen_art.get(i); img='../../../../'+aid if aid else None
 cls='sheet' if i in sheet else 'list' if i in lists else 'rail' if i in rails else ''
 items=copy[i]
 chips=''.join(f'<button class="chip" data-edge="{esc(e["edge_id"])}">{esc(e["label"])}</button>' for e in s['edge_work_orders'])
 click_script = '''
<script>
document.querySelectorAll('[data-edge]').forEach(b=>b.addEventListener('click',()=>{
 if(window.parent!==window)window.parent.postMessage({type:'loreverse-edge',id:b.dataset.edge},location.origin);
 else location.href='../../../../previs/navigation-review.html?screen=SCREEN_ID';
}));
</script>'''.replace('SCREEN_ID',i)
 world=f'<img class="world" src="{img}" alt="Interpretive cinematic diorama">' if img else '<div class="line"></div>'
 if i in ('02','06') and all(world_image(w) for w in ('asgard','wakanda','manhattan-2012')):
  world='<div class="realms">'+''.join(f'<figure><img src="../../../../{world_image(w)}" alt="{n} diorama"><figcaption>{n}</figcaption></figure>' for w,n in [('asgard','Asgard'),('wakanda','Wakanda'),('manhattan-2012','Manhattan · 2012')])+'</div>'
 label='2D DIORAMA · REVIEW REQUIRED' if img or i in ('02','06') else 'EDITORIAL COMPOSITION · PROPOSED'
 panel=component(i)
 if panel:
  world=''
  if aid:
   panel=panel.replace('</aside>',f'<img class="panel-art" src="../../../../{aid}" alt="Interpretive study"></aside>')
 body=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(s['title'])}</title><link rel="stylesheet" href="../board.css"><body><main class="board {cls}">{world}<div class="veil"></div>{panel}<header><span class="brand">LOREVERSE</span><span>THE VISITOR’S ODYSSEY</span></header><section><div class="eyebrow">{esc(s['act'])} · {i}</div><div class="rule"></div><h1>{esc(items[0])}</h1><p class="desc">{esc(descriptions[i])}</p><div class="chips">{chips}</div></section><div class="study">{label}</div><footer><span>PRIVATE DESIGN BOARD</span><span>STATE {i} · REV 1</span></footer></main>{click_script}</body></html>'''
 body=(first_boards if int(i)<=18 else last_boards)(s,body)
 body,used_art=safe_studies(body)
 (d/'index.html').write_text(body)
 edges=[{'id':e['edge_id'],'source':i,'target':e['target'],'action':e['label'],'motion':'cut after destination ready; preserve source until ready','timing_ms':0,'status':'PROPOSED_REVIEW_REQUIRED','return':'restore saved context where applicable'} for e in s['edge_work_orders']]
 manifest.append({'id':i,'title':s['title'],'board':f'screens/{i}/index.html','desktop':f'screens/{i}/desktop.png','mobile':f'screens/{i}/mobile.png','study_asset':used_art[0] if used_art else None,'study_assets':used_art,'visual_approval':'PENDING','edges':edges,'camera_brief':s['camera']})
(O/'SCREEN_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
print('Generated',len(manifest),'editable screen boards')
