"""Original stylized mesh primitives, in body-local metres."""
import bpy
from math import sin, cos, pi
from mathutils import Vector

def loft(name, rings, sides, material, parent=None, smooth=True):
    """rings: (z, center_x, center_y, radius_x, radius_y)."""
    verts=[]
    for z,cx,cy,rx,ry in rings:
        verts.extend((cx+rx*cos(2*pi*i/sides),cy+ry*sin(2*pi*i/sides),z) for i in range(sides))
    faces=[tuple(range(sides-1,-1,-1))]
    for j in range(len(rings)-1):
        a=j*sides;b=a+sides
        faces.extend((a+i,a+(i+1)%sides,b+(i+1)%sides,b+i) for i in range(sides))
    faces.append(tuple((len(rings)-1)*sides+i for i in range(sides)))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);ob.data.materials.append(material)
    if parent:ob.parent=parent
    if smooth:
        for f in me.polygons:f.use_smooth=len(f.vertices)==4
    return ob

def limb(name,r,material,parent,ratio=.7):
    """Unit long tapered limb, negative Z is proximal; rig scales length."""
    return loft(name,[(-.56,0,0,r*.62,r*.73),(-.42,0,0,r,r*.93),
                      (-.05,0,0,r*.89,r*.78),(.34,0,0,r*ratio,r*ratio),
                      (.55,0,0,r*ratio*.7,r*ratio*.74)],12,material,parent)

def lock(name,points,width,depth,material,parent):
    """Tapered swept lock, built around its curved centreline."""
    verts=[];sides=8
    for j,pt in enumerate(points):
        p=Vector(pt);d=Vector(points[min(j+1,len(points)-1)])-Vector(points[max(0,j-1)])
        d.normalize();u=d.cross(Vector((0,1,0)))
        if u.length<.001:u=d.cross(Vector((1,0,0)))
        u.normalize();v=d.cross(u);f=[.68,1,.78,.38,.035][min(j,4)]
        verts.extend(p+u*(cos(i*2*pi/sides)*width*f)+v*(sin(i*2*pi/sides)*depth*f) for i in range(sides))
    faces=[tuple(range(sides-1,-1,-1))]
    for j in range(len(points)-1):
        a=j*sides;b=a+sides
        faces.extend((a+i,a+(i+1)%sides,b+(i+1)%sides,b+i) for i in range(sides))
    faces.append(tuple((len(points)-1)*sides+i for i in range(sides)))
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.parent=parent;o.data.materials.append(material)
    for f in me.polygons:f.use_smooth=len(f.vertices)==4
    return o

def panel(name,verts,material,parent):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],[tuple(range(len(verts)))]);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.parent=parent;o.data.materials.append(material)
    mod=o.modifiers.new('Fabric thickness','SOLIDIFY');mod.thickness=.008
    return o
