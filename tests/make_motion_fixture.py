# Run in a disposable Blender background scene. Produces a good and intentionally
# sliding/open-loop fixture so the audit cannot pass merely by seeing keyframes.
import sys
from pathlib import Path
import bpy

root = Path(sys.argv[sys.argv.index("--")+1])
root.mkdir(exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete()
bpy.context.scene.render.fps = 24
bpy.ops.mesh.primitive_cube_add(size=0.1, location=(0,0,0.05))
obj = bpy.context.object
obj.name = "contact_cube"
for frame, x in [(1,0),(13,0),(25,0)]:
    obj.location.x = x
    obj.keyframe_insert(data_path="location", frame=frame)
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"stationary.blend"))
for frame,x in [(1,0),(13,0.03),(25,0.08)]:
    obj.location.x = x
    obj.keyframe_insert(data_path="location",frame=frame)
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/"sliding.blend"))
