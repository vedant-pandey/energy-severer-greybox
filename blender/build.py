"""Reproducible original character and environment animation in Blender 4.3+.
Run: blender -b -t 8 -P blender/build.py -- --output /tmp/energy-severer.blend
"""
import bpy, math, random, json, sys, subprocess, argparse
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi, atan2
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from anime_shapes import loft, limb, lock, panel
p=argparse.ArgumentParser()
p.add_argument('--output',default=str(HERE/'energy-severer.blend'))
p.add_argument('--stride',type=int,default=6)
p.add_argument('--preview',type=int,default=None,help='1-indexed frame to render after saving')
p.add_argument('--outline',action='store_true',help='Enable optional ink silhouettes (slower renders)')
p.add_argument('--preview-output',default='/tmp/energy-severer-preview.png')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
data=json.loads(subprocess.check_output(['node',str(HERE/'export_timeline.js'),str(args.stride)]))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.frame_start=1; scene.frame_end=data['total']; scene.render.fps=data['fps']; scene.render.resolution_x=1920; scene.render.resolution_y=1080; scene.render.resolution_percentage=100
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.view_settings.view_transform='AgX'
# Optional Freestyle silhouettes, with portable Cycles-compatible toon shading.
if args.outline:
    scene.render.use_freestyle=True
    scene.render.line_thickness=0.65
scene.use_nodes=True
cn=scene.node_tree.nodes;cn.clear()
rl=cn.new('CompositorNodeRLayers');gl=cn.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';gl.quality='MEDIUM'
outnode=cn.new('CompositorNodeComposite');scene.node_tree.links.new(rl.outputs['Image'],gl.inputs['Image']);scene.node_tree.links.new(gl.outputs['Image'],outnode.inputs['Image'])

def col(name,rgb,metal=0,rough=.65,emit=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*rgb,1); b.inputs['Emission Strength'].default_value=emit
    return m
def toon(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    n=m.node_tree.nodes;n.clear();o=n.new('ShaderNodeOutputMaterial');b=n.new('ShaderNodeBsdfToon')
    b.component='DIFFUSE';b.inputs['Color'].default_value=(*rgb,1);b.inputs['Size'].default_value=.65;b.inputs['Smooth'].default_value=.12
    m.node_tree.links.new(b.outputs[0],o.inputs['Surface']);return m
stone=col('Slate limestone',(.32,.34,.29)); grass=col('Olive grassland',(.085,.14,.045)); grass2=col('Grass tips',(.19,.25,.075)); stone_dark=col('Fractured edges',(.21,.23,.20))
black=col('Obsidian coat',(.025,.037,.055)); blue=col('Deep indigo cloth',(.055,.115,.20)); trim=col('Aged bronze',(.45,.28,.09),.65); skin=col('Warm skin',(.43,.24,.15)); hair=col('Dark hair',(.023,.016,.019)); steel=col('Moonsteel',(.50,.66,.72),.8,.22); white=col('Eye highlight',(.85,.88,.84)); green=col('Challenger carapace',(.17,.28,.12),.2); amber=col('Copper armour',(.38,.18,.06),.35); bone=col('Pale armour',(.40,.47,.32)); dark=col('Armour joints',(.045,.06,.045)); glow=col('Teal energy core',(.025,.75,.55),emit=8); slash=col('Blade edge light',(.26,.65,1),emit=4)
black=toon('Ink black coat',(.037,.065,.10));blue=toon('Indigo fabric',(.08,.19,.32));skin=toon('Warm skin cel',(.58,.32,.20));hair=toon('Ink dark hair',(.035,.024,.035))
green=toon('Jade carapace',(.16,.32,.24));amber=toon('Copper plates',(.55,.25,.09));bone=toon('Pale ivory face',(.47,.55,.43));dark=toon('Dark woven armour',(.065,.09,.08))
hair_light=toon('Hair light streak',(.085,.055,.070));cloth_light=toon('Indigo seams',(.19,.31,.45));red=toon('Ember sash',(.35,.065,.04))
def usemat(o,m): o.data.materials.append(m); return o
def ell(name,loc,scale,m,parent=None,segments=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=8,radius=1,location=loc)
    o=bpy.context.object; o.name=name;o.scale=scale
    for f in o.data.polygons:f.use_smooth=True
    if parent:o.parent=parent
    return usemat(o,m)
def cube(name,loc,scale,m,parent=None,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale
    if parent:o.parent=parent
    usemat(o,m)
    if bevel:
        mod=o.modifiers.new('Soft bevel','BEVEL');mod.width=bevel;mod.segments=2
    return o
def cyl(name,loc,r,depth,m,parent=None,verts=10):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=loc);o=bpy.context.object;o.name=name
    if parent:o.parent=parent
    return usemat(o,m)
def empty(name,parent=None):
    o=bpy.data.objects.new(name,None);scene.collection.objects.link(o)
    if parent:o.parent=parent
    return o
def link_pose(o,a,b,fr=None):
    a,b=Vector(a),Vector(b);d=b-a;o.location=(a+b)/2;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y') if d.length>1e-7 else (1,0,0,0);o.scale.z=max(d.length,1e-5)
    if fr:o.keyframe_insert('location',frame=fr);o.keyframe_insert('rotation_quaternion',frame=fr);o.keyframe_insert('scale',frame=fr)
def mesh(name,verts,faces,mat,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);scene.collection.objects.link(o)
    if parent:o.parent=parent
    return usemat(o,mat)
def taper(name,a,b,rx,ry,m,parent):
    # polygonal tapered blade/hair piece local along Z
    verts=[(-rx,-ry,0),(rx,-ry,0),(rx,ry,0),(-rx,ry,0),(0,0,1)]
    o=mesh(name,verts,[(0,3,2,1),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],m,parent)
    a,b=Vector(a),Vector(b);o.location=a;d=b-a;o.scale.z=d.length;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y');return o
# environment
random.seed(11)
cube('Grassland', (0,0,-.18),(300,300,.35),grass)
for i in range(15):
    for j in range(15):
        x,y=i*2-14,j*2-14;tile=cube('Arena tile %02d.%02d'%(i,j),(x,y,.25),(1.972,1.972,.5),stone,bevel=.018)
        # Deliberate split-beam trenches, animated with the approved destruction beat.
        if 2<abs(y)<10 and abs(x)<12:
            tile.keyframe_insert('location',frame=1);tile.keyframe_insert('location',frame=176*24+1)
            tile.location.z-=random.uniform(.06,.37);tile.keyframe_insert('location',frame=201*24+1)
            tile.rotation_euler=(random.uniform(-.09,.09),random.uniform(-.09,.09),0);tile.keyframe_insert('rotation_euler',frame=201*24+1);tile.rotation_euler=(0,0,0);tile.keyframe_insert('rotation_euler',frame=176*24+1)
            if (i+j)%4==0:
                rubble=cube('Fracture debris',(x+.35,y-.3,-.4),(.6,.43,.30),stone_dark,bevel=.025)
                rubble.keyframe_insert('location',frame=1);rubble.keyframe_insert('location',frame=176*24+1);rubble.location.z=.43; rubble.rotation_euler=(.2,-.4,random.random()*3);rubble.keyframe_insert('location',frame=201*24+1)
cube('One metre reference stone',(-8,5,1),(1,1,1),stone_dark,bevel=.025)
# Sparse low-poly procedural grass blades; no image textures needed
verts=[];faces=[]
for i in range(18500):
    x,y=random.uniform(-90,90),random.uniform(-90,90)
    if abs(x)<15.4 and abs(y)<15.4:continue
    h=random.uniform(.10,.39);w=random.uniform(.025,.075);a=random.uniform(0,2*pi);dx,dy=w*cos(a),w*sin(a);k=len(verts)
    verts.extend([(x-dx,y-dy,0),(x+dx,y+dy,0),(x+h*.20,y-h*.10,h)]);faces.append((k,k+1,k+2))
mesh('Grass blade field',verts,faces,grass2)
for i in range(27):
    a=i*2*pi/27;r=85+random.random()*27
    ell('Distant ridge',(r*cos(a),r*sin(a),-2),(random.uniform(12,24),random.uniform(9,19),random.uniform(4,10)),grass,segments=8)
# Characters: components in body-local metres; root yaw and articulation are animated.
def character(name,h,is_hero):
    root=empty(name); body=empty(name+' / pose',root)
    main=blue if is_hero else green; joint=black if is_hero else dark
    def body_loft(label,rings,mat,sides=16):
        return loft(name+' '+label,[(z*h,x*h,y*h,rx*h,ry*h) for z,x,y,rx,ry in rings],sides,mat,body)
    body_loft('waist and hips',[(.43,0,0,.105,.072),(.49,0,0,.132,.09),(.56,0,0,.105,.082)],joint)
    body_loft('fitted torso',[(.51,0,0,.115,.083),(.61,0,.005,.12,.086),(.71,0,.008,.169,.105),(.79,0,0,.177,.083),(.84,0,0,.065,.054)],main)
    cyl(name+' neck',(0,0,.835*h),.043*h,.091*h,skin if is_hero else bone,body,16)
    body_loft('sculpted face',[(.812,0,.012,.041,.042),(.84,0,.008,.068,.058),(.885,0,0,.081,.072),(.93,0,-.006,.078,.078),(.97,0,-.007,.058,.063),(.985,0,-.008,.015,.022)],skin if is_hero else bone,20)
    taper(name+' nose',(0,.068*h,.905*h),(0,.091*h,.872*h),.015*h,.010*h,skin if is_hero else bone,body)
    for k in [-1,1]:
        ell(name+' ear',(k*.079*h,-.003*h,.878*h),(.019*h,.014*h,.033*h),skin if is_hero else bone,body,16)
        # Angular eye silhouettes and narrow, directional brows.
        eye=ell(name+' eye shadow',(k*.033*h,.065*h,.908*h),(.029*h,.012*h,.013*h),hair if is_hero else dark,body,16);eye.rotation_euler.y=k*.14
        ell(name+' eye',(k*.033*h,.074*h,.908*h),(.023*h,.009*h,.009*h),white if is_hero else glow,body,16)
        ell(name+' iris',(k*.032*h,.080*h,.908*h),(.009*h,.006*h,.009*h),black,body,16)
        brow=ell(name+' brow',(k*.034*h,.071*h,.925*h),(.031*h,.009*h,.008*h),hair if is_hero else dark,body,16);brow.rotation_euler.y=k*.20
    if is_hero:
        # Swept clumps around the crown and shoulder-length locks.
        ell('Swept hair crown',(0,-.011*h,.953*h),(.086*h,.081*h,.045*h),hair,body,20)
        for i in range(13):
            a=pi+i*pi/12;x=.075*h*cos(a);y=.064*h*sin(a)-.015*h
            lock('Long layered hair %02d'%i,[(x,y,.966*h),(x*1.05,y-.008*h,.92*h),(x*1.15,y-.021*h,.83*h),(x*1.25,y-.04*h,.72*h),(x*1.42,y-.06*h,(.64+.024*sin(i))*h)],.027*h,.016*h,hair_light if i in (3,9) else hair,body)
        for i in range(5):
            x=(-.065+i*.032)*h
            lock('Swept front fringe',[(x,-.02*h,.982*h),(x-.013*h,.028*h,.978*h),(x-.022*h,.059*h,.956*h),(x-.03*h,.075*h,.936*h),(x-.035*h,.066*h,.919*h)],.019*h,.012*h,hair,body)
        body_loft('shaped beard',[(.774,0,.06,.012,.018),(.81,0,.046,.044,.037),(.84,0,.042,.064,.041),(.855,0,.036,.067,.03)],hair)
        for k in [-1,1]:
            ell('Moustache',(k*.021*h,.075*h,.865*h),(.029*h,.013*h,.009*h),hair,body,16)
            panel('Structured coat lapel',[(k*.045*h,.056*h,.832*h),(k*.15*h,.075*h,.765*h),(k*.078*h,.112*h,.625*h),(k*.018*h,.115*h,.71*h)],black,body)
            panel('Long split coat',[(k*.02*h,-.095*h,.55*h),(k*.13*h,-.068*h,.55*h),(k*.21*h,-.12*h,.26*h),(k*.075*h,-.16*h,.30*h)],black,body)
            panel('Coat edge',[(k*.12*h,-.065*h,.55*h),(k*.134*h,-.065*h,.55*h),(k*.21*h,-.119*h,.26*h),(k*.196*h,-.121*h,.265*h)],cloth_light,body)
        body_loft('woven sash',[(.515,0,0,.128,.097),(.53,0,0,.131,.098),(.553,0,0,.123,.09)],red)
        cube('Bronze buckle',(0,.101*h,.535*h),(.064*h,.024*h,.036*h),trim,body,bevel=.008)
    else:
        # Original rival: segmented jade armor and angular copper crown.
        body_loft('carapace torso',[(.55,0,0,.115,.086),(.65,0,.015,.16,.119),(.76,0,.006,.195,.10),(.82,0,0,.10,.058)],green)
        for k in [-1,1]:
            panel('Angular breastplate',[(k*.012*h,.117*h,.75*h),(k*.16*h,.09*h,.77*h),(k*.15*h,.105*h,.68*h),(k*.03*h,.13*h,.64*h)],amber,body)
            lock('Crown ridge',[(k*.065*h,-.025*h,.93*h),(k*.085*h,-.015*h,.96*h),(k*.093*h,-.015*h,.98*h),(k*.105*h,-.02*h,.992*h),(k*.116*h,-.032*h,.999*h)],.023*h,.024*h,green,body)
            panel('Rear armour blade',[(k*.11*h,-.09*h,.77*h),(k*.19*h,-.10*h,.71*h),(k*.23*h,-.19*h,.42*h),(k*.12*h,-.11*h,.5*h)],green,body)
    parts={}
    for k in [-1,1]:
        for part,r,m in [('upper arm',.054,main),('forearm',.045,joint),('thigh',.075,joint),('shin',.057,main)]:
            parts[k,part]=limb(name+' '+str(k)+' '+part,r*h,m,body,.73)
        # Rounded joint volumes hide tiny seam gaps while the limb animation remains editable.
        for j,r,m in [('shoulder',.054,main),('elbow',.044,joint),('knee',.050,joint)]:
            parts[k,j]=ell(name+' '+str(k)+' '+j,(0,0,0),(r*h,r*h,r*h),m,body,16)
        parts[k,'hand']=ell(name+' wrapped fist',(0,0,0),(.041*h,.052*h,.039*h),joint,body,16)
        parts[k,'foot']=ell(name+' boot',(0,0,0),(.055*h,.107*h,.043*h),joint,body,16)
    sword=None
    if is_hero:
        sword=empty('Energy Severer sword pivot',body)
        cyl('Wrapped hilt',(0,0,0),.037,.20,black,sword)
        cube('Bronze crossguard',(0,0,.10),(.28,.065,.045),trim,sword,bevel=.015)
        # Faceted sword, 1.25 m total blade length, central ridge.
        mesh('Forged blade',[(0,-.024,.12),(-.083,0,.12),(0,.024,.12),(.083,0,.12),(0,-.017,1.05),(-.055,0,1.05),(0,.017,1.05),(.055,0,1.05),(0,0,1.25)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8),(0,3,2,1)],steel,sword)
        taper('Blade emissive ridge',(0,.025,.12),(0,.012,1.23),.012,.006,slash,sword)
    return root,body,parts,sword,h
hero=character('Swordsman',1.75,True);rival=character('Armoured challenger',2.13,False)
def world(pt):return Vector((pt[0],-pt[2],pt[1]))
def pose(char,s,fr,is_hero):
    root,body,parts,sword,h=char;base=world(s['hero'] if is_hero else s['rival']);other=world(s['rival'] if is_hero else s['hero'])
    d=other-base;root.location=base; yaw=atan2(-d.x,d.y); prev=root.rotation_euler.z
    if fr>1:yaw=prev+((yaw-prev+pi)%(2*pi)-pi)
    root.rotation_euler.z=yaw;root.keyframe_insert('location',frame=fr);root.keyframe_insert('rotation_euler',frame=fr)
    event=s['event'][2] if s.get('event') else '';u=s['phase'];active=event in ('melee','air','finish');beat=sin(u*12*pi)*sin(pi*u)**.5 if active else 0
    if is_hero and s['t']<39:beat=.7*sin(s['t']*2*pi*.46)*(1-min(1,max(0,(s['t']-34)/5)))
    down=0 if is_hero else s['down']
    body.rotation_euler.x=-1.22*down-.05*beat;body.rotation_euler.y=.075*beat;body.rotation_euler.z=.13*beat;body.location.z=.12*h*down;body.keyframe_insert('rotation_euler',frame=fr);body.keyframe_insert('location',frame=fr)
    for k in [-1,1]:
        shoulder=(k*.165*h,0,.81*h);elbow=(k*.215*h,(.09+beat*k*.06)*h,.64*h);hand=(k*.20*h,.17*h,.55*h)
        if is_hero and k==1:
            block=event in ('blast','cut','beam','melee','finish','air');ready=36<=s['t']<291
            hand=(.21*h,(.28 if ready else -.13)*h,(.55+(.15+.08*sin(u*4*pi) if block else 0))*h)
            if block:elbow=(.24*h,.15*h,.71*h)
            sword.location=hand
            sweep=sin(u*6*pi)*sin(pi*u)**.5 if block else 0
            axis=Vector((sweep*.84+.10,.20+abs(sweep)*.45,.94-.70*abs(sweep))) if ready else Vector((.12,-.45,-.75))
            sword.rotation_mode='QUATERNION';sword.rotation_quaternion=axis.to_track_quat('Z','Y');sword.keyframe_insert('location',frame=fr);sword.keyframe_insert('rotation_quaternion',frame=fr)
        if not is_hero and (event in ('charge','blast','beam','cut') or active):
            hand=(k*.15*h,(.36+beat*.1)*h,(.70+sin(u*3)*.05)*h)
        hip=(k*.085*h,0,.49*h);knee=(k*.115*h,(.045+k*.05+beat*k*.10)*h,.265*h);foot=(k*.12*h,(k*.085-beat*k*.13)*h,(.045+.04*max(0,beat*k))*h)
        for limb,a,b in [('upper arm',shoulder,elbow),('forearm',elbow,hand),('thigh',hip,knee),('shin',knee,foot)]:link_pose(parts[k,limb],a,b,fr)
        for obj,loc in [(parts[k,'hand'],hand),(parts[k,'foot'],foot),(parts[k,'shoulder'],shoulder),(parts[k,'elbow'],elbow),(parts[k,'knee'],knee)]:obj.location=loc;obj.keyframe_insert('location',frame=fr)
    if is_hero:return base + root.rotation_euler.to_matrix() @ (Vector(body.location)+body.rotation_euler.to_matrix() @ (Vector(sword.location)+sword.rotation_quaternion @ Vector((0,0,.42))))
# Camera, animated lights, energy effects.
camera_data=bpy.data.cameras.new('36 mm sensor');camera_data.sensor_width=36; camera_data.clip_end=500
camera=bpy.data.objects.new('One continuous camera',camera_data);scene.collection.objects.link(camera);scene.camera=camera
camera.rotation_mode='QUATERNION'
def light(name,typ,energy,color):
    d=bpy.data.lights.new(name,typ);d.energy=energy;d.color=color;o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);return o
sun=light('Setting sun','SUN',3,(1,.59,.28));sun.data.angle=.09
moon=light('Moonlight','SUN',.1,(.38,.55,1));moon.rotation_euler=(.9,-.7,2);moon.data.angle=.05
world_data=bpy.data.worlds.new('Dusk sky');scene.world=world_data;world_data.use_nodes=True;bg=world_data.node_tree.nodes.get('Background')
wn=world_data.node_tree.nodes;wl=world_data.node_tree.links
tc=wn.new('ShaderNodeTexCoord');sep=wn.new('ShaderNodeSeparateXYZ');ab=wn.new('ShaderNodeMath');ab.operation='ABSOLUTE'
mult=wn.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=2.1;mult.use_clamp=True
sky=wn.new('ShaderNodeMixRGB');sky.blend_type='MIX';wl.new(tc.outputs['Normal'],sep.inputs[0]);wl.new(sep.outputs['Z'],ab.inputs[0]);wl.new(ab.outputs[0],mult.inputs[0]);wl.new(mult.outputs[0],sky.inputs[0]);wl.new(sky.outputs[0],bg.inputs['Color'])
sun_disc=ell('Sun disc',(-55,-110,15),(3.4,3.4,3.4),col('Sun disc glow',(1,.50,.12),emit=5),segments=32)
moon_disc=ell('Moon disc',(80,110,30),(2.4,2.4,2.4),col('Moon disc glow',(.65,.79,1),emit=2),segments=32)
moon_em=moon_disc.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
sun_em=sun_disc.data.materials[0].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']

beams=[cyl('Energy beam '+str(i),(0,0,0),1,1,glow,verts=12) for i in range(3)]
cores=[cyl('White hot beam core '+str(i),(0,0,0),1,1,col('Energy white '+str(i),(.65,1,.91),emit=18),verts=12) for i in range(3)]
sparks=[cyl('Energy deflection spark '+str(i),(0,0,0),1,1,slash,verts=6) for i in range(10)]
energy=ell('Charge sphere',(0,0,0),(.00001,)*3,glow,segments=16)
def beam(o,a,b,r,fr):
    link_pose(o,a,b,fr=None);o.scale.x=o.scale.y=r
    for prop in ('location','rotation_quaternion','scale'):o.keyframe_insert(prop,frame=fr)
def hidden(o,fr):beam(o,(0,0,-5),(0,0,-5.0001),.00001,fr)
for s in data['frames']:
    fr=s['f']+1;t=s['t'];camera.location=world(s['camera']);q=(world(s['look'])-camera.location).to_track_quat('-Z','Y')
    if fr>1 and camera.rotation_quaternion.dot(q)<0:q.negate()
    camera.rotation_quaternion=q;camera.data.lens=s['lens']
    camera.keyframe_insert('location',frame=fr);camera.keyframe_insert('rotation_quaternion',frame=fr);camera.data.keyframe_insert('lens',frame=fr)
    tip=pose(hero,s,fr,True);pose(rival,s,fr,False)
    day=s['sunlight'];sun.rotation_euler=(1.16+(.39*(1-day)),-.62,-.38);sun.data.energy=3.0*day;moon.data.energy=1.48*(1-day)
    sun.keyframe_insert('rotation_euler',frame=fr);sun.data.keyframe_insert('energy',frame=fr);moon.data.keyframe_insert('energy',frame=fr)
    sky.inputs[1].default_value=(.055+.69*day,.082+.27*day,.15+.04*day,1)
    sky.inputs[2].default_value=(.012+.12*day,.034+.24*day,.091+.33*day,1)
    bg.inputs['Strength'].default_value=.37+.28*day
    for i in (1,2):sky.inputs[i].keyframe_insert('default_value',frame=fr)
    bg.inputs['Strength'].keyframe_insert('default_value',frame=fr)
    sun_disc.location.z=15-27*min(1,t/228);sun_disc.keyframe_insert('location',frame=fr)
    sun_em.default_value=5*day;sun_em.keyframe_insert('default_value',frame=fr)
    moon_em.default_value=.03+2.6*(1-day);moon_em.keyframe_insert('default_value',frame=fr)
    event=s['event'][2] if s.get('event') else '';u=s['phase'];a=world(s['rival'])+Vector((0,0,1.45));b=tip;d=(b-a).normalized();side=d.cross(Vector((0,0,1))).normalized()
    for i,o in enumerate(beams):
        if event=='beam':
            if i==0:beam(o,a,b,.38,fr)
            elif u>.1:beam(o,b,b+d*23+side*(9 if i==1 else -9),.18,fr)
            else:hidden(o,fr)
        elif event in ('blast','cut') and i==0:
            phase=u if event=='blast' else (3*u)%1;z=a.lerp(b,min(1,phase/.75));beam(o,z-d*.85,z,.13,fr)
        else:hidden(o,fr)
    for i,o in enumerate(cores):
        src=beams[i];o.location=src.location;o.rotation_mode='QUATERNION';o.rotation_quaternion=src.rotation_quaternion;o.scale=(src.scale.x*.50,src.scale.y*.50,src.scale.z*1.005)
        for prop in ('location','rotation_quaternion','scale'):o.keyframe_insert(prop,frame=fr)
    for i,o in enumerate(sparks):
        phase=(u*5+i*.117)%1
        if event in ('cut','beam','blast','finish') and (event=='beam' or u>.6):
            ang=i*2*pi/10+u*3;vec=(side*cos(ang)+Vector((0,0,1))*sin(ang)+d*.2).normalized()
            start=b+vec*(.12+phase*1.3);beam(o,start,start+vec*(.18+.28*(1-phase)),.013*(1-phase)+.003,fr)
        else:hidden(o,fr)
    energy.location=a;scale=(.25+.33*u if event=='charge' else .00001);energy.scale=(scale,)*3;energy.keyframe_insert('location',frame=fr);energy.keyframe_insert('scale',frame=fr)
# Linear interpolation between exact deterministic samples; no cut markers.
for action in bpy.data.actions:
    # Blender 4.3 legacy fcurves are exposed; 4.4+ supports compatible single-slot access.
    for fc in getattr(action,'fcurves',[]):
        for k in fc.keyframe_points:k.interpolation='LINEAR'
for i,shot in enumerate(data['shots']):scene.timeline_markers.new('Segment '+str(i+1)+' • '+shot['name'],frame=shot['start']*24+1)
scene.frame_set(1)
out=Path(args.output).resolve();out.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print('BUILD COMPLETE:',out,'frames',scene.frame_start,scene.frame_end,'fps',scene.render.fps,'objects',len(scene.objects),flush=True)
if args.preview:
    scene.frame_set(args.preview);scene.render.resolution_percentage=35;scene.cycles.samples=16;scene.render.filepath=args.preview_output
    bpy.ops.render.render(write_still=True)
