"""Render a compact review set from a generated .blend (no external services).
Example: blender -b blender/energy-severer.blend -P blender/review.py -- --output renders/review
"""
import argparse, json, sys
from pathlib import Path
import bpy
p=argparse.ArgumentParser();p.add_argument('--output',default='renders/review')
p.add_argument('--frames',default='1,1760,4321,6100,7200')
p.add_argument('--percent',type=int,default=40)
p.add_argument('--samples',type=int,default=32)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
scene=bpy.context.scene
frames=[int(x.strip()) for x in args.frames.split(',') if x.strip()]
if not frames or any(x<scene.frame_start or x>scene.frame_end for x in frames):raise ValueError('Frame outside film range')
if not 10<=args.percent<=100 or not 1<=args.samples<=512:raise ValueError('Invalid review render settings')
out=Path(args.output).resolve();out.mkdir(parents=True,exist_ok=True)
scene.render.resolution_percentage=args.percent;scene.cycles.samples=args.samples
scene.render.image_settings.file_format='PNG'
review=[]
for f in frames:
    scene.frame_set(f);file=out/('frame-%04d.png'%f)
    scene.render.filepath=str(file);bpy.ops.render.render(write_still=True)
    review.append({'frame':f,'seconds':(f-1)/scene.render.fps,'file':file.name,'lens_mm':scene.camera.data.lens})
(out/'review.json').write_text(json.dumps({'fps':scene.render.fps,'range':[scene.frame_start,scene.frame_end],'review':review},indent=2))
print('REVIEW COMPLETE:',out,flush=True)
