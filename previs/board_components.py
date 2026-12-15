"""Editable proposed interface compositions. These are review designs, not live visitor UI."""
def component(i):
 items={
 '03':('WELCOME BACK',['Start a journey','Resume saved view','Title permissions','Browse atlas']),
 '04':('TITLE PERMISSIONS',['□  Title 001','□  Title 002','□  Title 003','Cancel  ·  Apply selection']),
 '05':('SAVED VIEW',['Atlas / last destination','Position saved locally','Resume  →']),
 '12':('SOURCE LIBRARY',['Search titles…','All formats   ▾     Progress   ▾','001  ·  Film','002  ·  Episode','003  ·  Special']),
 '13':('STORY ROUTE',['01   Establish','02   Discover','03   Follow consequence','Companion observations  ↗']),
 '14':('TITLE PERMISSION',['Reveal title details?','Cancel                  Continue →']),
 '19':('ORDERED RECAP',['01  Previous     ───     02  Current     ───     03  Next','Continue when ready']),
 '20':('SOURCE RELATIONSHIPS',['Current record','↳  Related record · same title','↳  Related title · permission required']),
 '21':('COMPANION OBSERVATIONS',['Separate from ordered recap','Observation 01','Observation 02','Return to recap']),
 '22':('CHARACTER INDEX',['Search characters…','Character entry 01','Character entry 02','Character entry 03']),
 '23':('CHARACTER HISTORY',['Variant A  ━━━  Event 01','Variant B  ━━━  Event 02','Select an allowed event']),
 '25':('PARALLEL HISTORIES',['Continuity A     ● ━━━ ●','Continuity B     ● ━━━ ●','Independent timelines']),
 '26':('SEARCH',['Search permitted records…','Stories    Places    People    Objects','Results appear here']),
 '27':('CURATED ROUTES',['Engineering journey','Landmarks and artifacts','Open route  →']),
 '28':('SOURCE RECORD',['Event ID · w1-2','Evidence · recap','Bible · page 11','Open source  ↗']),
 '29':('CHAPTER PROGRESS',['Chapter complete','● ━━━ ● ━━━ ●','Review progress  ·  Atlas']),
 '30':('JOURNAL',['Recent     Bookmarks     Saved','Last permitted view','Restore view  →']),
 '31':('PREPARING VIEW',['━━━━━━━━━━━━  ···','Current view preserved','Cancel']),
 '32':('VISUAL STUDY UNAVAILABLE',['Source details remain available','Read source   ·   Return']),
 '33':('RETURN CONTEXT',['Atlas / previous destination','Selection and camera preserved','Restore view  →']),
 '34':('STILL VIEW',['Reduced motion enabled','Read source  →','Return']),
 '35':('REALM DETAILS',['Selected realm','Inspect landmark  →','Back']),
 '36':('VIEWING PREFERENCES',['Reduced motion       ○','Sound                         Off','Detail                         Low','Title permissions  →','Credits  →']),
 }
 if i not in items:return ''
 title,rows=items[i]
 return '<aside class="controlpanel"><div class="eyebrow">'+title+'</div>'+''.join('<div class="controlrow">'+r+'</div>' for r in rows)+'</aside>'
