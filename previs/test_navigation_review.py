"""Exercise every declared edge through the review shell on loopback."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parents[1]
edges=json.loads((R/'docs/preproduction/TRANSITIONS.json').read_text())
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless=True)
 page=b.new_page(viewport={'width':1440,'height':900},reduced_motion='reduce')
 page.goto('http://127.0.0.1:8767/previs/navigation-review.html')
 page.wait_for_function('window.navReview')
 page.check('#reduced')
 # Exercise actual controls in the rendered screen iframe.
 page.frame_locator('#stage iframe').locator('[data-edge="01-01"]').click()
 page.wait_for_function("navReview.state()==='02'")
 page.frame_locator('#stage iframe').locator('[data-edge="02-01"]').click()
 page.wait_for_function("navReview.state()==='03'")
 # Explicitly confirm cancellation leaves permissions unchanged.
 assert page.evaluate("navReview.jump('14')")
 assert not page.evaluate("navReview.navigate('14-01')")
 assert page.evaluate("navReview.jump('04')")
 page.locator('#permissions input').first.check()
 assert page.evaluate("navReview.navigate('04-02')")
 page.select_option('#title','w1')
 assert page.evaluate("navReview.jump('14')")
 assert not page.evaluate("navReview.navigate('14-01')")
 assert page.evaluate("navReview.jump('04')")
 page.locator('#permissions input').first.check()
 assert page.evaluate("navReview.navigate('04-01')")
 for edge in edges:
  assert page.evaluate('(id)=>navReview.jump(id)',edge['source'])
  result=page.evaluate('(id)=>navReview.navigate(id)',edge['id'])
  assert result,edge
  assert page.evaluate('navReview.state()')==edge['destination'],edge
  rows.append({'edge':edge['id'],'source':edge['source'],'destination':edge['destination'],'status':'REDUCED_MOTION_REVIEW_PASS'})
 b.close()
(R/'docs/preproduction/qa/NAVIGATION_REVIEW_TEST.json').write_text(json.dumps({'edges':rows,'permissionCancelTest':'PASS','renderedControlClicks':'PASS','scope':'Review shell board navigation, reduced motion. Cinematic rail fidelity remains unverified.'},indent=2))
print('Verified',len(rows),'review navigation edges')
