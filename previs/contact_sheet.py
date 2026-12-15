from pathlib import Path
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[1];O=R/'docs/preproduction'
sheet=Image.new('RGB',(6*300,6*205),(7,17,30));d=ImageDraw.Draw(sheet)
for n in range(36):
 i=f'{n+1:02}';im=Image.open(O/f'screens/{i}/desktop.png').convert('RGB');im.thumbnail((292,175))
 x=(n%6)*300+4;y=(n//6)*205+4;sheet.paste(im,(x,y));d.text((x,y+177),'STATE '+i+'  /  PROPOSED',fill=(226,184,103))
sheet.save(O/'SCREEN_CONTACT_SHEET.png')
