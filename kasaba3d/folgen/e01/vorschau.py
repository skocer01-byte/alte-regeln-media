import bpy, sys, os
sys.path.insert(0, "/home/claude/kasaba3d/folgen/e01")
import sets

OUT = "/home/claude/kasaba3d/proben"

def rendern(sc, pfad, kam, lens, rot=(1.5708, 0, 0), x=720, y=1280):
    bpy.ops.object.camera_add(location=kam, rotation=rot)
    sc.camera = bpy.context.object
    sc.camera.data.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = x, y
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_shadows=True
    sh.shadow_intensity=0.26; sh.show_cavity=True; sh.cavity_type='BOTH'
    sh.curvature_ridge_factor=0.5; sh.curvature_valley_factor=0.8
    sh.show_specular_highlight=True
    sc.display.render_aa='16'
    sc.render.filepath = pfad
    bpy.ops.render.render(write_still=True)

for name in ("laden", "gasse", "schlafzimmer", "stadt"):
    kam, lens, rot = sets.SETS[name]()
    rendern(bpy.context.scene, os.path.join(OUT, "set_" + name), kam, lens, rot)
    print("gerendert:", name)
