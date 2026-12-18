#!/usr/bin/env python3
"""Build the private, source-linked Loreverse storyboard PDF from MASTER_STORYBOARD.json.

Requires Pillow, PyPDF2/pypdf for validation, and Google Chrome's headless PDF printer.
All image art is thumbnailed in memory, deduplicated by source path, and embedded as JPEG data.
"""
from __future__ import annotations
import argparse, base64, html, json, os, signal, subprocess, tempfile
import hashlib
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs/preproduction/MASTER_STORYBOARD.json'
DEFAULT_OUT = ROOT / 'docs/preproduction/MASTER_STORYBOARD.pdf'
QA_OUT = ROOT / 'docs/preproduction/MASTER_STORYBOARD_PDF_QA.json'
CHROME = Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')


def esc(value):
    return html.escape(str(value or ''), quote=True)


def thumb(path, cache):
    if path in cache:
        return cache[path]
    p = (ROOT / path).resolve()
    if not p.is_relative_to(ROOT) or not p.is_file():
        cache[path] = None
        return None
    try:
        im = Image.open(p).convert('RGB')
        im.thumbnail((360, 220), Image.Resampling.LANCZOS)
        from io import BytesIO
        buf = BytesIO()
        im.save(buf, 'JPEG', quality=48, optimize=True, progressive=True)
        cache[path] = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode('ascii')
    except Exception:
        cache[path] = None
    return cache[path]


def box(label, content, cls=''):
    return f'<section class="box {cls}"><h3>{esc(label)}</h3>{content}</section>'


def paragraphs(value):
    if isinstance(value, list):
        return ''.join(f'<p>{esc(v)}</p>' for v in value) or '<p>None recorded.</p>'
    return f'<p>{esc(value) if value else "None recorded."}</p>'


def event_page(event, path_lookup, cache):
    eid=event['eventId']; s=event['source']; direction=event.get('direction',{})
    readiness=event.get('readiness',{}); assets=event.get('assets',{}); cont=event.get('continuity',{})
    status=readiness.get('status','UNSPECIFIED')
    candidates=assets.get('imageCandidates',[])
    slate_only=str(assets.get('visibleSetPolicy') or '').strip().lower().startswith(
        'neutral production slate only')
    image_html=''
    if slate_only and isinstance(assets.get('neutralVisualTreatment'),dict):
        treatment=assets['neutralVisualTreatment']
        slate_path=treatment.get('path',''); full=(ROOT/slate_path).resolve()
        if full.is_relative_to(ROOT) and full.is_file() and full.suffix.lower()=='.svg':
            encoded=base64.b64encode(full.read_bytes()).decode('ascii')
            image_html=(f'<img class="hero" src="data:image/svg+xml;base64,{encoded}" alt="Neutral production slate for {esc(eid)}">'
                '<div class="badge">neutral production slate — not event artwork; held candidates retained for audit only</div>')
        else:
            image_html='<div class="placeholder"><strong>Neutral production slate required; slate asset missing.</strong></div>'
    elif candidates:
        cand=candidates[0]
        # Prefer the already-rendered, source-linked panel crop: it is much lighter
        # than decoding the full-resolution source image for every page.
        panel_source=next((p.get('renderedPanel') for p in assets.get('storyboardPanels',[]) if p.get('image')==cand.get('path') and p.get('renderedPanel')),None)
        thumb_path=panel_source if panel_source and (ROOT/panel_source).is_file() else cand.get('path','')
        src=thumb(thumb_path,cache)
        if src:
            image_html=(f'<img class="hero" src="{src}" alt="Held visual candidate for {esc(eid)}">'
                f'<div class="badge">IMAGE: {esc(cand.get("status","UNSPECIFIED"))} · APPROVAL: {esc(cand.get("approval","NOT_APPROVED"))}</div>'
                f'<p class="small">{esc(cand.get("sourceNote",""))}</p>')
        else:
            image_html='<div class="placeholder">Candidate file unavailable at PDF build time.</div>'
    else:
        treatment=assets.get('neutralVisualTreatment')
        if isinstance(treatment,dict) and treatment.get('path'):
            slate_path=treatment['path']; full=(ROOT/slate_path).resolve()
            if full.is_relative_to(ROOT) and full.is_file() and full.suffix.lower()=='.svg':
                encoded=base64.b64encode(full.read_bytes()).decode('ascii')
                image_html=(f'<img class="hero" src="data:image/svg+xml;base64,{encoded}" alt="Neutral production slate for {esc(eid)}">'
                    '<div class="badge">neutral production slate — not event artwork; review required</div>')
            else:
                image_html='<div class="placeholder"><strong>neutral production slate — not event artwork; review required</strong></div>'
        else:
            image_html=f'<div class="placeholder"><strong>{esc(status)}</strong><br>NO EVENT IMAGE CANDIDATE — no scene art is implied.</div>'
    panels=assets.get('storyboardPanels',[])
    panel_bits=[]
    for panel in panels:
        cam=panel.get('camera',{}); cue=panel.get('directorCue',{}); sound=panel.get('sound',{})
        panel_bits.append(f'<tr><td>{esc(panel.get("phase"))}</td><td>{esc(cam.get("mode"))} {esc(cam.get("startScale"))}→{esc(cam.get("endScale"))}</td><td>{esc(cue.get("focus"))}</td><td>{esc(sound.get("track"))}; default {esc(sound.get("default","OFF"))}</td><td>{esc(panel.get("status"))}; independent shot={str(panel.get("independentShot",False)).lower()}</td></tr>')
    panel_table=('<table><thead><tr><th>Panel</th><th>Camera</th><th>Focus</th><th>Sound</th><th>Status</th></tr></thead><tbody>'+''.join(panel_bits)+'</tbody></table>') if panel_bits else '<p>No panel-level records supplied.</p>'
    branches=cont.get('branchLinks',[])
    branch_html=''.join(f'<li>{esc(b.get("target"))} · {esc(b.get("relationship"))} · gate: {esc(b.get("gate"))} · {esc(b.get("transition"))}</li>' for b in branches) or '<li>No branch links recorded.</li>'
    coverage_exception=assets.get('imageCoverageException')
    coverage_exception_html=(f'<p><b>Image coverage exception:</b> {esc(coverage_exception)}</p>'
                             if isinstance(coverage_exception,str) and coverage_exception else '')
    # Character and asset-state records are text-only evidence aids; never imply
    # a visual depiction, canonical presence, variant, or likeness verification.
    character_block=event.get('characterReferences',event.get('characterState',event.get('characters')))
    asset_state_block=event.get('assetStateNotes',event.get('assetStates'))
    text_refs=''
    if character_block:
        text_refs += box('Character text references only — presence/variants unverified',
            '<p>These are source-text mentions for continuity review, not verified visible characters or likeness authorization.</p>'+paragraphs(json.dumps(character_block,ensure_ascii=False)))
    if asset_state_block:
        text_refs += box('Asset state notes — source-linked, not visual verification',paragraphs(json.dumps(asset_state_block,ensure_ascii=False)))
    source_url=esc(s.get('sourceUrl',''))
    source_link=f'<a href="{source_url}">{source_url}</a>' if source_url else 'No source URL recorded.'
    title=path_lookup.get(event.get('pathIds',[None])[0],{}).get('title',s.get('title',''))
    timeline='RECAP' if s.get('timelineKind')=='recap' else 'OBSERVATION / BRANCH'
    context=event.get('narrativeContext',{})
    return f'''<article class="event">
<header><div><div class="eyebrow">{esc(eid)} · {esc(timeline)} · {esc(s.get('sourceUnit'))}</div><h1>{esc(title)}</h1><p class="subtitle">{esc(s.get('sourceEventText'))}</p><div class="perm">SOURCE DETAILS REQUIRE TITLE PERMISSION</div></div><div class="status">{esc(status)}<br><b>NOT APPROVED</b></div></header>
<div class="columns"><div>{image_html}{box('Narrative & permission',f'<p><b>Source event (verbatim; reveal only after permission):</b> {esc(event.get("visitorScript",{}).get("text"))}</p><p><b>Permission gate:</b> {esc(event.get("visitorScript",{}).get("revealGate"))}; available only after permission: {str(event.get("visitorScript",{}).get("availableOnlyAfterPermission",False)).lower()}</p><p><b>Timeline:</b> {esc(s.get("timelineKind"))}; recap order: {esc(s.get("recapOrder"))}; observation index: {esc(s.get("observationIndex"))}</p><p><b>Location as supplied:</b> {esc(context.get("sourceLocationAsSupplied","Not supplied"))}</p><p><b>Source locator:</b> Bible page {esc(s.get("sourcePage"))}; {source_link}. No film timecode claim.</p>')}</div>
<div>{box('Direction & camera',f'<p><b>Visual direction:</b> {esc(direction.get("visualDirection"))}</p><p><b>Camera movement:</b> {esc(direction.get("cameraMovement"))}</p><p><b>Hold:</b> {esc(direction.get("holdFrame"))}</p><p><b>Camera contract:</b> {esc(direction.get("cameraContract",{}).get("status","UNSPECIFIED"))}; executable: {esc(readiness.get("cameraExecutableStatus"))}</p><p><b>Visitor interaction:</b> {esc(direction.get("visitorInteraction"))}</p>')}{box('Sound',f'<p>{esc(direction.get("soundDirection","No event-specific sound direction."))}</p><p><b>Audio:</b> {esc(direction.get("soundLink",{}).get("audio_asset") or "No event-specific audio asset")}; default {esc(direction.get("soundLink",{}).get("default","OFF"))}; rights: {esc(direction.get("soundLink",{}).get("rights","original or cleared only"))}</p>')}{box('Chronology & branching',f'<p><b>Previous:</b> {esc(cont.get("previousInPath"))} · <b>Next:</b> {esc(cont.get("nextInPath"))}</p><p><b>Transition:</b> {esc(direction.get("transition"))}</p><ul>{branch_html}</ul><p><b>Continuity:</b> {esc(cont.get("continuityScope"))}</p>')}{box('Exceptions & readiness',f'<p><b>Readiness:</b> {esc(status)} · asset state: {esc(readiness.get("assetState"))} · release: {esc(readiness.get("release"))}</p>{coverage_exception_html}{paragraphs(readiness.get("unresolvedDependencies",[]))}<p><b>Visible-set policy:</b> {esc(assets.get("visibleSetPolicy","Not supplied"))}</p>')}</div></div>
{text_refs}{box('Storyboard panels (phases may reuse one still; not independent shots)',panel_table,'wide')}
<footer>PRIVATE PRE-PRODUCTION · PROPOSAL ONLY · NO PANEL APPROVED</footer></article>'''


def build_html(doc):
    paths=doc['paths']; lookup={p['pathId']:p for p in paths}; events={e['eventId']:e for e in doc['events']}; cache={}
    parts=[]
    parts.append(f'''<section class="cover"><div class="eyebrow">PRIVATE · INTERNAL REVIEW</div><h1>{esc(doc['title'])}</h1><p>Illustrated production book · 205 paths · 2,139 source events · 6,417 required panel slots</p><p class="warning">{esc(doc['status'])}<br>0 approved images · 0 approved panels</p><h2>How to read this book</h2><p>Each chapter preserves recap chronology separately from observation branches. Source event text is permission-gated. Candidate art is shown only with its held status. Missing images are explicitly identified; slates are not represented as event artwork. Camera and sound proposals are not certified executable or approved.</p><p>Each chapter lists the source event IDs and path progression. Event pages include source locator, image status, direction, camera, sound, visitor interaction, transition, branching and unresolved exceptions.</p></section>''')
    for p in paths:
        ev_ids=p.get('recapEventIds',[])+p.get('observationEventIds',[])
        prog=' → '.join(f"{x.get('id')}: {x.get('beat')}" for x in p.get('progression',[]))
        sound=' · '.join(f"{x.get('eventId')}@{x.get('atSeconds')}s {x.get('track')}" for x in p.get('soundArc',[])) or 'No sound arc recorded.'
        parts.append(f'''<section class="chapter"><div class="eyebrow">CHAPTER · {esc(p['pathId'])}</div><h1>{esc(p['title'])}</h1><p><b>Opening:</b> {esc(p.get('openingEvent'))} · <b>Ending:</b> {esc(p.get('endingEvent'))}</p><p><b>Recap rail:</b> {esc(', '.join(p.get('recapEventIds',[])))}</p><p><b>Observation branch:</b> {esc(', '.join(p.get('observationEventIds',[])))}</p><p><b>Progression:</b> {esc(prog)}</p><p><b>Sound arc (original studies; opt-in/unapproved):</b> {esc(sound)}</p><p><b>Continuity:</b> {esc(p.get('continuityPolicy'))}</p><p class="warning">SOURCE TEXT REQUIRES TITLE PERMISSION · ART/CAMERA/SOUND PROPOSALS NOT APPROVED</p></section>''')
        # Preserve path-specific chronology: recap first; observation branch remains a separate sequence.
        for eid in ev_ids:
            if eid in events: parts.append(event_page(events[eid],lookup,cache))
    # Website screen and transition appendix: source screenshots and declared
    # edge contracts are included separately from story-path event chapters.
    screens=json.loads((ROOT/'docs/preproduction/SCREEN_MANIFEST.json').read_text())
    studies=json.loads((ROOT/'docs/preproduction/SCREEN_STUDIES.json').read_text())['screens']
    study_by={s['screen']:s for s in studies}
    transitions=json.loads((ROOT/'docs/preproduction/TRANSITIONS.json').read_text())
    parts.append('<section class="chapter"><div class="eyebrow">APPENDIX A</div><h1>Website screen states & transitions</h1><p>36 screen states and all 107 declared navigation transitions. Desktop/mobile captures are shown as existing study evidence. Every screen remains pending visual approval; transition choreography remains proposed for review.</p><p>Permission gates, return behavior, reduced-motion behavior, and source identity are retained from the supplied manifests.</p></section>')
    for screen in screens:
        sid=screen['id']; study=study_by.get(sid,{})
        art=', '.join(screen.get('study_assets',[])) or 'No displayed art assets declared.'
        images=[]
        for device in ('desktop','mobile'):
            path='docs/preproduction/'+screen[device]
            data=thumb(path,cache)
            if data: images.append(f'<div><img class="screen-shot" src="{data}" alt="Screen {esc(sid)} {device}"><p class="small">{device.title()} · {esc(path)}</p></div>')
            else: images.append(f'<div class="placeholder">{device.title()} capture unavailable.</div>')
        edge_rows=[]
        for edge in screen.get('edges',[]):
            t=next((t for t in transitions if t['id']==edge['id']),{})
            edge_rows.append(f'<tr><td>{esc(t.get("id",edge["id"]))}</td><td>{esc(t.get("destination",edge.get("target")))}</td><td>{esc(t.get("action", ""))}</td><td>{esc(t.get("mode",""))} · {esc(t.get("duration_ms",""))} ms</td><td>{esc(t.get("reduced_motion",""))}</td><td>{esc(t.get("status",edge.get("status","")))}</td></tr>')
        parts.append(f'''<article class="event"><header><div><div class="eyebrow">SCREEN {esc(sid)} · APPENDIX A</div><h1>{esc(screen['title'])}</h1></div><div class="status">{esc(screen.get('visual_approval','PENDING'))}<br><b>NOT APPROVED</b></div></header><div class="screen-images">{''.join(images)}</div><section class="box"><h3>Screen composition & permission</h3><p><b>Camera brief:</b> {esc(screen.get('camera_brief'))}</p><p><b>Declared assets:</b> {esc(art)}</p><p><b>Study status:</b> {esc(study.get('status','PRIVATE_REVIEW_ONLY'))}; displayed story art remains permission-gated.</p></section><section class="box wide"><h3>Outgoing transitions</h3><table><thead><tr><th>Edge</th><th>Destination</th><th>Action</th><th>Mode / timing</th><th>Reduced motion</th><th>Status</th></tr></thead><tbody>{''.join(edge_rows)}</tbody></table></section><footer>PRIVATE PRE-PRODUCTION · SCREEN APPROVAL PENDING · TRANSITIONS PROPOSED FOR REVIEW</footer></article>''')
    css='''@page{size:Letter portrait;margin:0.48in 0.5in 0.48in;@bottom-right{content:"Loreverse private pre-production · " counter(page);font:8pt Arial;color:#5b6472}}*{box-sizing:border-box}body{font:9pt Arial,sans-serif;color:#162033;margin:0;background:white}.cover,.chapter,.event{page-break-after:always;break-after:page;min-height:9.8in;position:relative}.cover{padding:.35in .2in;background:#07101e;color:#eef4ff}.cover h1{font-size:30pt;max-width:6.5in;margin:.5in 0 .2in}.chapter{padding:.25in .12in;border-top:10px solid #14c9d7}.chapter h1{font-size:26pt;margin:.4in 0 .2in}.eyebrow{color:#1497a5;font-weight:bold;letter-spacing:1.2px;font-size:9pt}.cover .eyebrow{color:#58e1ea}.warning{border-left:4px solid #e4a647;background:#fff4da;padding:9px;color:#5f3b00;font-weight:bold}.cover .warning{background:#322312;color:#ffe0a3}.event header{display:flex;justify-content:space-between;gap:14px;border-bottom:1px solid #aab5c2;padding-bottom:8px;margin-bottom:10px}.event h1{font-size:16pt;margin:4px 0}.subtitle{font-size:12pt;font-weight:bold;margin:4px 0}.status{font-size:8pt;text-align:right;border:1px solid #bb7b20;padding:6px;height:max-content;color:#754700}.columns{display:grid;grid-template-columns:42% 58%;gap:10px}.hero{width:100%;max-height:2.55in;object-fit:contain;background:#050811}.placeholder{height:2.1in;background:#edf1f5;border:1px dashed #778391;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:14px;color:#46515e}.badge{font-size:8pt;font-weight:bold;color:#7a4c00;margin-top:4px}.small{font-size:7.5pt;color:#576171}.box{border:1px solid #cbd3dc;border-radius:4px;padding:7px 9px;margin:7px 0;break-inside:avoid}.box h3{font-size:9pt;text-transform:uppercase;letter-spacing:.7px;color:#007f8f;margin:0 0 4px}.box p{margin:3px 0;line-height:1.25}.box ul{margin:3px 0 3px 17px;padding:0}.box li{margin:2px 0}.wide{margin-top:6px}table{width:100%;border-collapse:collapse;font-size:7.2pt}th,td{border:1px solid #d6dce2;padding:4px;text-align:left;vertical-align:top}th{background:#edf3f6}footer{position:absolute;bottom:0;left:0;right:0;border-top:1px solid #cbd3dc;padding-top:5px;text-align:center;color:#7b2534;font-size:7.3pt;font-weight:bold}a{color:#006d8b;word-break:break-all}.cover p{max-width:6.4in;line-height:1.5}'''
    return '<!doctype html><html><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+''.join(parts)+'</body></html>',cache


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=DEFAULT_OUT);ap.add_argument('--chrome',type=Path,default=CHROME);a=ap.parse_args()
    doc=json.loads(SOURCE.read_text()); html_doc,cache=build_html(doc)
    if not a.chrome.exists():raise SystemExit(f'Chrome executable missing: {a.chrome}')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='loreverse-master-storyboard-') as td:
        html_file=Path(td)/'book.html'; profile=Path(td)/'profile'; render_pdf=Path(td)/'render.pdf'; log_path=Path(td)/'chrome.log'
        html_file.write_text(html_doc)
        cmd=[str(a.chrome),'--headless=new','--disable-gpu','--no-sandbox','--no-pdf-header-footer',
             '--disable-extensions','--disable-background-networking','--disable-component-update',
             '--disable-sync','--no-first-run',f'--user-data-dir={profile}',
             f'--print-to-pdf={render_pdf}',html_file.resolve().as_uri()]
        with log_path.open('wb') as log:
            proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=log,
                                  close_fds=True,start_new_session=True)
            try:
                returncode=proc.wait(timeout=900)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid,signal.SIGTERM)
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL)
                    proc.wait()
                except ProcessLookupError:
                    proc.wait()
                detail=log_path.read_bytes()[-3000:].decode('utf-8',errors='replace')
                raise SystemExit(f'Chrome PDF timed out after 900s; temporary output discarded: {detail}')
        if returncode or not render_pdf.is_file() or render_pdf.stat().st_size == 0:
            detail=log_path.read_bytes()[-3000:].decode('utf-8',errors='replace')
            raise SystemExit(f'Chrome PDF failed rc={returncode}; temporary output discarded: {detail}')
        render_pdf.replace(a.output)
    from pypdf import PdfReader
    reader=PdfReader(str(a.output), strict=False)
    pages=len(reader.pages)
    cover=reader.pages[0].extract_text() or ''
    first_event=reader.pages[min(2,pages-1)].extract_text() or ''
    tail=reader.pages[-1].extract_text() or ''
    qa={
        'status':'PASS_WITH_LIMITATIONS' if pages >= 2381 else 'FAIL',
        'pdf':a.output.resolve().relative_to(ROOT).as_posix(),
        'buildCommand':'python3 cinematic/build_master_storyboard_pdf.py',
        'renderTool':'Google Chrome headless --print-to-pdf',
        'fileBytes':a.output.stat().st_size,
        'sha256':hashlib.sha256(a.output.read_bytes()).hexdigest(),
        'pageCount':pages,
        'sourceSnapshot':{
            'masterStoryboardSha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            'paths':len(doc['paths']),'events':len(doc['events'])},
        'textChecks':{
            'coverTitle':'Master Illustrated' in cover,
            'firstEventPresent':'w1-1' in first_event,
            'screen36Found':'SCREEN 36' in tail,
        },
        'imageChecks':{
            'uniqueRenderedThumbnailInputs':sum(v is not None for v in cache.values()),
            'neutralSlateTreatmentsInSourceManifest':sum(
                bool(e.get('assets',{}).get('neutralVisualTreatment')) for e in doc['events']),
            'slateOnlyEventsRenderedAsSlate':sum(
                str(e.get('assets',{}).get('visibleSetPolicy') or '').strip().lower().startswith(
                    'neutral production slate only') and
                bool(e.get('assets',{}).get('neutralVisualTreatment')) for e in doc['events'])},
        'limitations':['Held candidates remain unapproved; PDF rendering does not establish source fidelity, rights, or founder approval.']
    }
    QA_OUT.write_text(json.dumps(qa,indent=2)+'\n')
    print(json.dumps({'pdf':str(a.output.resolve()),'events':len(doc['events']),'paths':len(doc['paths']),'thumbnailImages':sum(v is not None for v in cache.values()),'uniqueThumbnailPaths':len(cache),'htmlBytes':len(html_doc.encode()),'pdfBytes':a.output.stat().st_size,'pageCount':pages,'qa':str(QA_OUT)},indent=2))

if __name__=='__main__':main()
