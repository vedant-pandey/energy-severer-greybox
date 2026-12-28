"""Run after opening generated .blend: blender -b file.blend -P blender/verify.py"""
import bpy, math
s=bpy.context.scene
assert (s.frame_start,s.frame_end,s.render.fps)==(1,7200,24)
assert s.camera.name=='One continuous camera'
assert [m.frame for m in s.timeline_markers]==[1,1441,3457,5473]
assert len([o for o in s.objects if o.type=='CAMERA'])==1
for f in [1,100,1440,1441,1442,3456,3457,3458,4321,5472,5473,5474,7199,7200]:
    s.frame_set(f)
    assert all(math.isfinite(x) for x in s.camera.matrix_world.translation)
    assert 23.8<=s.camera.data.lens<=35.2
    assert s.camera.location.z>.5
    for name in ['Swordsman','Armoured challenger']:
        assert (s.camera.matrix_world.translation-s.objects[name].matrix_world.translation).length>1.1
print('PASS: exact film frame range, camera, segment markers, sampled lens and clearance')
