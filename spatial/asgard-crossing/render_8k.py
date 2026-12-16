"""Render one overlapped 8K Cycles tile from the saved geometric scene."""
from pathlib import Path
import argparse,json,sys
import bpy
args=argparse.ArgumentParser()
args.add_argument('--x',type=int,required=True)
args.add_argument('--y',type=int,required=True)
args.add_argument('--output',required=True)
a=args.parse_args(sys.argv[sys.argv.index('--')+1:])
if not (0<=a.x<4 and 0<=a.y<4):raise ValueError('Tile outside 4 by 4 grid')
w,h=7680,4800
overlap=64
# Coordinates use Blender's bottom-left origin.
core=(a.x*1920,a.y*1200,(a.x+1)*1920,(a.y+1)*1200)
x0,y0,x1,y1=core
bounds=(max(0,x0-overlap),max(0,y0-overlap),min(w,x1+overlap),min(h,y1+overlap))
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED';scene.render.threads=3
scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
scene.render.use_border=True;scene.render.use_crop_to_border=True
scene.render.border_min_x=(bounds[0]+.001)/w
scene.render.border_min_y=(bounds[1]+.001)/h
scene.render.border_max_x=min(1,(bounds[2]+.001)/w)
scene.render.border_max_y=min(1,(bounds[3]+.001)/h)
scene.frame_set(1)
bpy.data.collections['STATE_INTACT'].hide_render=False
bpy.data.collections['STATE_SEVERED'].hide_render=True
out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=True)
name=f'tile-{a.x}-{a.y}'
scene.render.filepath=str(out/(name+'.png'))
bpy.ops.render.render(write_still=True)
(out/(name+'.json')).write_text(json.dumps({'core':core,'bounds':bounds,'size':[w,h],'samples':24},indent=2)+'\n')
