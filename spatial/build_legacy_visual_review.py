"""Record human contact-sheet triage of inherited previews. No release approval."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
# Notes are observations at contact-sheet scale. Deferred entries are outside
# this visual triage and require an authorized specialist review.
notes = """
asgard|P1|Waterfall strips appear detached in the second view; architecture reads small.|Review the landmark silhouette and ground connection at full size.
wakanda|P1|Mountain and building forms are simplified and low contrast.|Review skyline scale and layered terrain against approved references.
new_york_2012|P1|Repeated block towers and a floating disc dominate the silhouette.|Review street-level scale and state-specific skyline.
tva|P2|The rear wall obscures the interior in the second view.|Check camera access and interior depth.
earth_828|P2|Repeated pale towers give little distinction at sheet scale.|Review the skyline and setting references.
malibu_house|P2|A rectangular water plane extends beyond the landform.|Review shoreline continuity and camera framing.
stark_workshop|P1|Interior details are small and the side view closes off the room.|Review the event-specific close approach and set depth.
queens|P2|Repeated red building blocks dominate both views.|Review street-level variation and continuity.
kamar_taj|P2|Roof forms and mountain silhouettes are simplified.|Review architectural layers and arrival scale.
westview|P2|Housing repeats in a flat, evenly spaced pattern.|Review street variation and historical state.
knowhere|P2|The large shell has conspicuous dark openings.|Review surface continuity at full resolution.
xavier_school|P2|Sparse grounds and broad forms obscure finer architecture.|Review building and grounds scale.
quantum_realm|P2|Bright forms cluster closely against a flat ground patch.|Review spatial depth and distinct color layers.
latveria|P2|Castle and surrounding terrain are simplified silhouettes.|Review architectural identity and ground detail.
afghanistan_cave|P1|Rock surfaces look angular and the floor reads flat.|Review interior lighting and close-range surface detail.
avengers_compound|P2|The building reads as a low repeated block.|Review facade articulation and event scale.
avengers_compound_ruined|P2|Small scattered forms read as a uniform debris field.|Review state-specific composition and material variation.
titan|P2|Arches stand above a thin, flat ground patch.|Review depth and environmental scale.
vormir|P2|Dark peaks dominate a sparse platform.|Review the focal setting and contrast.
thanos_garden|P2|The central structure is small against repeated peaks.|Review foreground and architecture scale.
stark_lakeside_cabin|P1|A rectangular water plane visibly exceeds the shoreline.|Review shore continuity and cabin context.
talokan|P2|A large bright sphere dominates the distant settlement.|Review focal hierarchy and depth.
sokovia|P2|Low red structures read as a compact block.|Review street variation and state.
sakaar|P2|Tall colored blocks stand on a flat base.|Review urban scale and material diversity.
jotunheim|P2|Blue peaks repeat across a shallow base.|Review terrain depth and surface variation.
xandar|P2|Repeated pale forms give the skyline a uniform rhythm.|Review distinct landmarks and scale.
sanctum|P2|The back view is a mostly blank wall.|Review the open camera side and interior treatment.
leipzig_airport|P2|Broad flat slabs dominate the aerial view.|Review terminal scale and spatial context.
temporal_loom|DEFERRED|Specialist review deferred.|No technical or visual promotion.
statesman|P2|The silhouette is compact with limited surface detail at sheet scale.|Review material and silhouette at full size.
sanctuary_ii|DEFERRED|Specialist review deferred.|No technical or visual promotion.
benatar|P2|The silhouette reads as a smooth compact form.|Review surface depth at full size.
dark_dimension|P2|Colored clusters overlap against a small base.|Review depth and focal hierarchy.
arc_reactor|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
jarvis_interface|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
iron_armor_display|DEFERRED|Specialist review deferred.|No technical or visual promotion.
mjolnir|DEFERRED|Specialist review deferred.|No technical or visual promotion.
stormbreaker|DEFERRED|Specialist review deferred.|No technical or visual promotion.
captain_shield|DEFERRED|Specialist review deferred.|No technical or visual promotion.
tesseract|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
infinity_gauntlet|DEFERRED|Specialist review deferred.|No technical or visual promotion.
eye_of_agamotto|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
quantum_platform|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
portal_ring|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
timeline_tree|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
bifrost_observatory|P2|Pavilion and path read as simple isolated forms.|Review architecture scale and surrounding context.
wakanda_battlefield|P2|Ground reads as a shallow green layered patch.|Review landscape depth and state-specific continuity.
wakanda_coast|P2|Rectangular water extends beyond the landform.|Review coastline and water continuity.
stark_expo|P2|The central dome sits on a broad plain platform.|Review pavilion scale and surrounding context.
shield_helicarrier|DEFERRED|Specialist review deferred.|No technical or visual promotion.
pym_lab|P2|The interior reads as a small open platform with sparse context.|Review room depth and camera access.
new_asgard|P2|Water plane extends beyond the shoreline.|Review coastal continuity and architecture scale.
morag|P2|Sparse upright forms stand on a thin irregular patch.|Review depth and foreground framing.
ego_planet|P2|Bright rounded clusters dominate a flat patch.|Review scale and material variation.
wundagore|P2|Repeated peaks enclose a small central form.|Review layered terrain and silhouette.
collector_chamber|P2|Repeated small forms line one wall of an open room.|Review spatial variation and interior depth.
universe_stage|P1|The contact-sheet tile appears empty in both views.|Check source capture framing and visibility before reuse.
set_airport|P2|The runway reads as a flat strip with sparse structures.|Review terminal context and scale.
set_apartment|P2|Simple walls and boxes dominate the cutaway.|Review room dressing and camera access.
set_arena|P2|The platform and concentric forms dominate the view.|Review seating depth and scale.
set_cavern|P2|Rock clusters sit on a flat rectangular base.|Review ceiling, floor and interior framing.
set_cell|P2|The side view obscures the small interior.|Review camera clearance and set dressing.
set_cemetery|P2|Rows repeat across a flat ground plane.|Review landscape variation and depth.
set_coast|P2|Water and ground meet at a hard straight edge.|Review shoreline continuity.
set_court|P2|Repeated seating and a wall obscure the side view.|Review sightlines and architectural detail.
set_diner|P2|Repeated furniture reads small behind a side wall.|Review interior dressing and camera access.
set_factory|P2|Repeated structures dominate and the side wall occludes them.|Review interior variation and sightlines.
set_farm|P2|Crop rows and a small building sit on a flat base.|Review ground variation and building scale.
set_forest|P2|Rounded canopy clusters repeat across the ground.|Review canopy variation and path depth.
set_gallery|P2|Small displays sit in a broad plain room.|Review display hierarchy and viewing access.
set_hospital|P2|Repeated beds are visible only from the open side.|Review interior scale and camera clearance.
set_lab|P2|Repeated stations are obscured by the side wall.|Review room depth and sightlines.
set_office|P2|Desk-like forms repeat and the side wall blocks the room.|Review dressing and camera access.
set_ruins|P2|Scattered blocks rest on a flat rectangular base.|Review depth and surface continuity.
set_school|P2|Repeated rows fill the room and the side view is occluded.|Review sightlines and variation.
set_spacecraft|P2|The central interior form is partly hidden in the side view.|Review room depth and camera access.
set_street|P2|Repeated red blocks form a compact street.|Review facade variation and street scale.
set_temple|P2|The structure is small on a broad flat base.|Review architectural scale and surroundings.
set_train|P2|Two broad forms occupy an otherwise plain base.|Review interior or exterior context.
set_venue|P2|Seating repeats across a room with an occluded side view.|Review stage sightlines and spatial depth.
early_electromagnet|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
framed_reactor_study|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
element_apparatus_study|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
memorial_reactor_study|DEFERRED|Standalone prop review deferred.|No technical or visual promotion.
early_armour_study|DEFERRED|Specialist review deferred.|No technical or visual promotion.
new_york_portal_off|P1|Repeated skyline blocks read similarly to the other state.|Review state distinction and street-level context.
"""
manual={}
for line in notes.strip().splitlines():
    key,priority,observed,action=line.split('|')
    if key in manual: raise ValueError(key)
    manual[key]=(priority,observed,action)
assets=json.loads((root/'data/R7_asset_manifest.json').read_text())['assets']
assert len(assets)==86 and set(manual)=={a['id'] for a in assets}
rows=[]
for i,a in enumerate(assets):
    priority,observed,action=manual[a['id']]
    sheet=f'docs/preproduction/asset-review/sheet-{i//12+1:02}.png'
    assert (root/sheet).is_file()
    rows.append({'id':a['id'],'sourceSha256':a['sha256'],'contactSheet':sheet,
                 'priority':priority,'observed':observed,'nextAction':action,
                 'status':'CONTACT_SHEET_ONLY' if priority!='DEFERRED' else 'DEFERRED',
                 'approval':'NONE'})
result={'scope':'Human visual triage of existing contact sheets only. No full-resolution review or approval.',
        'source':'data/R7_asset_manifest.json','rows':rows,
        'recommendedNext':['asgard','wakanda','new_york_2012','stark_workshop','afghanistan_cave'],
        'limitations':['Contact-sheet scale cannot establish location fidelity or geometry quality.',
                       'Priorities are provisional and require full-size and source review.',
                       'Deferred items require a separate authorized review.']}
(root/'spatial/LEGACY_VISUAL_REVIEW.json').write_text(json.dumps(result,indent=2)+'\n')
print('Recorded',len(rows),'legacy contact-sheet triage entries')
