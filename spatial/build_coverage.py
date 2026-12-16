"""Build a source-linked inventory without promoting studies to approvals."""
import argparse, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'docs/preproduction'
def load(path):return json.loads((ROOT/path).read_text())
def digest(path):
    with (ROOT/path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build():
    contracts=load('data/R15_scene_contracts.json')
    audit=load('spatial/ASSET_AUDIT.json')
    manifest=load('spatial/manifest.json')
    art=load('docs/preproduction/CINEMATIC_ART_MAP.json')
    assets={a['id']:a for a in audit['assets']}
    image_status={i['file']:i['status'] for i in art['images']}
    studies={}
    for study in manifest['studies']:
        for eid in study['eventIds']:
            if eid not in contracts:raise ValueError('Unknown study event '+eid)
            studies.setdefault(eid,[]).append(study['id'])
    rows={}
    for eid,c in contracts.items():
        source=c['source']
        primary=c['geography'].get('primary_asset')
        associated=source.get('manifest_asset_associations',[])
        unknown=[a for a in associated if a not in assets]
        if unknown:raise ValueError('Unknown asset associations '+eid+': '+str(unknown))
        rows[eid]={
            'unit':c['source']['unit'],'sourcePage':c['source']['source_page'],
            'proposedPrimaryLegacyAsset':assets[primary]['file'] if primary in assets else None,
            'primaryHasDeclaredEventLink':primary in assets and eid in assets[primary]['sourceEvents'],
            'declaredAssetIds':associated,'spatialStudyIds':studies.get(eid,[]),
            'spatialStudyLinks':[{'id':sid,'role':'adjacent-cut-unmodeled' if eid=='w1-s3' else 'partial-scene-study'} for sid in studies.get(eid,[])],
            'heldArtwork':[p for p in art['events'].get(eid,[]) if image_status.get(p)=='HOLD_SOURCE_FIDELITY_REVIEW'],
            'indexedArtwork':[p for p in art['events'].get(eid,[]) if image_status.get(p)=='INDEXED'],
            'archivedArtwork':[p for p in art['events'].get(eid,[]) if image_status.get(p)=='ARCHIVED_SUPERSEDED'],
            'visualApproval':'NONE'}
    counts={'events':len(rows),'legacyPrimaryLinked':sum(r['proposedPrimaryLegacyAsset'] is not None for r in rows.values()),
            'primaryWithDeclaredEventLink':sum(r['primaryHasDeclaredEventLink'] for r in rows.values()),
            'partialSceneStudyEvents':sum(any(l['role']=='partial-scene-study' for l in r['spatialStudyLinks']) for r in rows.values()),
            'eventsWithSpatialStudyLink':len(studies),
            'eventsWithHeldArtwork':sum(bool(r['heldArtwork']) for r in rows.values()),
            'approvedEvents':0,'legacyStructuralPass':audit['passCount'],
            'legacyAssetCount':audit['assetCount'],'spatialStudies':len(manifest['studies'])}
    return {'version':1,'scope':'Links are inventory evidence. Study links may include adjacent cuts and do not establish full event coverage.',
            'sources':{p:digest(p) for p in ['data/R15_scene_contracts.json','spatial/ASSET_AUDIT.json',
               'spatial/manifest.json','docs/preproduction/CINEMATIC_ART_MAP.json']},
            'counts':counts,'events':rows}
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    data=build()
    content=json.dumps(data,indent=2,ensure_ascii=False)+'\n'
    c=data['counts']
    report=f"""# Spatial coverage

This inventory links every source event to its declared legacy assets, held
artwork and available spatial studies. Links alone do not establish complete
visual staging, timeline fidelity, rights or approval. Proposed geography links
are distinguished from declared event links. Archived artwork is excluded
from held artwork counts.

| Measure | Count |
| --- | ---: |
| Source events | {c['events']} |
| Events with a proposed legacy primary asset | {c['legacyPrimaryLinked']} |
| Proposed primary assets with a declared event link | {c['primaryWithDeclaredEventLink']} |
| Events with a partial scene study | {c['partialSceneStudyEvents']} |
| Events linked to a spatial study | {c['eventsWithSpatialStudyLink']} |
| Events with held artwork | {c['eventsWithHeldArtwork']} |
| Spatial studies | {c['spatialStudies']} |
| Legacy GLBs passing structural audit | {c['legacyStructuralPass']} / {c['legacyAssetCount']} |
| Approved events | {c['approvedEvents']} |

See [event records](SPATIAL_COVERAGE.json) and the
[spatial review hub](../../spatial/index.html). The hub records each study's
limitations and browser evidence. The cinematic atlas carries the proposed
2D composition and timing links.

## Run and migration

From the production root run `python3 spatial/build_coverage.py` after
updating the spatial manifest or held art map. Run
`python3 spatial/build_coverage.py --check` in validation. This adds
review-only indexes. Existing asset files and production behavior are unchanged.
No founder approval or publication is implied.
"""
    files={BASE/'SPATIAL_COVERAGE.json':content,BASE/'SPATIAL_COVERAGE.md':report}
    for path,value in files.items():
        if args.check:
            if not path.exists() or path.read_text()!=value:raise SystemExit('Stale: '+str(path))
        else:path.write_text(value)
    print(json.dumps(c))
if __name__=='__main__':main()
