"""Headless Blender preview renderer for a converted Supercell GLB model."""
import argparse, os, sys
import bpy
from mathutils import Vector

def main():
    argsv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argsv)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=args.input)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    points = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    if not points:
        raise RuntimeError("GLB contains no renderable mesh vertices")
    lo = Vector((min(p[i] for p in points) for i in range(3)))
    hi = Vector((max(p[i] for p in points) for i in range(3)))
    center, size = (lo + hi) * 0.5, hi - lo
    radius = max(size.length * 0.5, 0.5)
    scene = bpy.context.scene
    engine_ids = [x.identifier for x in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engine_ids else "BLENDER_EEVEE"
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "Standard"
    looks = [x.identifier for x in scene.view_settings.bl_rna.properties["look"].enum_items]
    for look in ("None", "Medium High Contrast"):
        if look in looks:
            scene.view_settings.look = look
            break
    cam_data = bpy.data.cameras.new("COC-LIO_Audit_Camera")
    cam = bpy.data.objects.new("COC-LIO_Audit_Camera", cam_data)
    scene.collection.objects.link(cam)
    cam.location = center + Vector((2.5, -3.2, 2.4)) * radius
    cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(size.x, size.y, size.z, 1.0) * 1.32
    scene.camera = cam
    def light(name, pos, energy, light_size):
        data = bpy.data.lights.new(name, "AREA")
        data.energy, data.shape, data.size = energy, "DISK", light_size
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.location = center + Vector(pos) * radius
        obj.rotation_euler = (center - obj.location).to_track_quat("-Z", "Y").to_euler()
    light("Key", (3, -4, 5), 4200, radius * 3)
    light("Fill", (-4, -2, 2), 3200, radius * 2.6)
    light("Rim", (1, 4, 3), 2400, radius * 2)
    world = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("COC-LIO_Audit_World")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.16, 0.18, 0.22, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.70
    scene.render.filepath = os.path.abspath(args.output)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered {args.input} -> {args.output}; mesh_objects={len(meshes)}")

if __name__ == "__main__":
    main()
