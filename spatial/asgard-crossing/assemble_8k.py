"""Render resumable Cycles tiles and atomically assemble a verified 8K image."""
import argparse, hashlib, json, os, subprocess
from pathlib import Path
from PIL import Image

HERE=Path(__file__).resolve().parent
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write_json(path,value):
    temp=path.with_suffix(path.suffix+'.partial')
    temp.write_text(json.dumps(value,indent=2)+'\n')
    os.replace(temp,path)
def expected(x,y):
    core=[x*1920,y*1200,(x+1)*1920,(y+1)*1200]
    x0,y0,x1,y1=core
    return {'core':core,'bounds':[max(0,x0-64),max(0,y0-64),min(7680,x1+64),min(4800,y1+64)],
            'size':[7680,4800],'samples':24}
def validate_tile(stem,x,y,identity,require_receipt=True):
    meta=json.loads(stem.with_suffix('.json').read_text())
    if meta!=expected(x,y):raise ValueError('Unexpected tile coordinates: '+str(stem))
    png=stem.with_suffix('.png')
    x0,y0,x1,y1=meta['bounds']
    with Image.open(png) as im:
        if im.size!=(x1-x0,y1-y0):raise ValueError('Incorrect tile size: '+str(stem))
        im.verify()
    receipt=stem.with_suffix('.receipt.json')
    value={'source':identity,'metadata':meta,'pngSha256':sha(png)}
    if require_receipt and (not receipt.exists() or json.loads(receipt.read_text()).get('tile')!=value):
        raise ValueError('Missing or mismatched tile receipt: '+str(stem))
    return value
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--tiles',type=Path,required=True)
    p.add_argument('--blender',default='blender')
    p.add_argument('--assemble-only',action='store_true')
    p.add_argument('--adopt-controlled-run',action='store_true',
        help='Explicitly attest that existing tiles came from the immediately preceding controlled run')
    a=p.parse_args()
    tiles=a.tiles.resolve()
    pin=tiles/'source.json'
    blend=HERE/'output/asgard-crossing.blend'
    identity={'blendSha256':sha(blend),'scriptSha256':sha(HERE/'render_8k.py')}
    if a.assemble_only and not pin.exists():raise SystemExit('Existing source pin required')
    tiles.mkdir(parents=True,exist_ok=True)
    if pin.exists():
        if json.loads(pin.read_text())!=identity:raise SystemExit('Checkpoint source differs')
    else:write_json(pin,identity)
    for y in range(4):
        for x in range(4):
            stem=tiles/f'tile-{x}-{y}'
            receipt=stem.with_suffix('.receipt.json')
            meta=stem.with_suffix('.json')
            png=stem.with_suffix('.png')
            if receipt.exists():
                validate_tile(stem,x,y,identity)
                continue
            if meta.exists() or png.exists():
                if not a.adopt_controlled_run or a.assemble_only:
                    raise ValueError('Unreceipted tile requires explicit review: '+str(stem))
                log=stem.with_suffix('.log')
                text=log.read_text()
                if str(blend) not in text or str(png) not in text or 'Saved:' not in text:
                    raise ValueError('Controlled run log does not match: '+str(stem))
                value=validate_tile(stem,x,y,identity,False)
                write_json(receipt,{'tile':value,'provenance':'RETROSPECTIVE_CONTROLLED_RUN',
                                    'logSha256':sha(log)})
                continue
            if a.assemble_only:raise ValueError('Missing tile: '+str(stem))
            log=stem.with_suffix('.log')
            with log.open('w') as f:
                subprocess.run([a.blender,'-b','-t','3','--python-exit-code','1',str(blend),
                    '-P',str(HERE/'render_8k.py'),'--','--x',str(x),'--y',str(y),'--output',str(tiles)],
                    stdout=f,stderr=subprocess.STDOUT,check=True,timeout=900)
            value=validate_tile(stem,x,y,identity,False)
            write_json(receipt,{'tile':value,'provenance':'RENDERED_AND_VERIFIED','logSha256':sha(log)})
    canvas=Image.new('RGB',(7680,4800))
    for y in range(4):
        for x in range(4):
            stem=tiles/f'tile-{x}-{y}'
            value=validate_tile(stem,x,y,identity)
            m=value['metadata']
            x0,y0,x1,y1=m['core'];bx0,by0,bx1,by1=m['bounds']
            with Image.open(stem.with_suffix('.png')) as im:
                crop=im.convert('RGB').crop((x0-bx0,by1-y1,x1-bx0,by1-y0))
                canvas.paste(crop,(x0,4800-y1))
    out=HERE/'output/asgard-intact-8k.png'
    temp=out.with_suffix('.partial.png')
    canvas.save(temp,format='PNG')
    with Image.open(temp) as im:
        if im.size!=(7680,4800):raise ValueError('Incorrect assembled dimensions')
        im.verify()
    os.replace(temp,out)
    report={**identity,'dimensions':[7680,4800],'tiles':16,'overlapPixels':64,
            'outputSha256':sha(out),'status':'TECHNICAL_RENDER_ONLY','visualApproval':'NONE'}
    write_json(HERE/'output/render-8k-qa.json',report)
    print(json.dumps(report))
if __name__=='__main__':main()
