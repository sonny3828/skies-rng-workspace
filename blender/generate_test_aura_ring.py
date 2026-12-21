import bpy
import bmesh
import math
import os

# Nettoyer la scène
bpy.ops.wm.read_factory_settings(use_empty=True)

# Paramètres de l'anneau plat (64 segments = 128 triangles, budget 100-800 tris)
SEGMENTS = 64
INNER_R = 2.0
OUTER_R = 3.2

mesh = bpy.data.meshes.new("TestAura_Sonny_Ring_Mesh")
obj = bpy.data.objects.new("TestAura_Sonny_Ring", mesh)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)

bm = bmesh.new()
uv_layer = bm.loops.layers.uv.new("UVMap")

inner_verts = []
outer_verts = []

for i in range(SEGMENTS):
    angle = (2.0 * math.pi * i) / SEGMENTS
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    v_in = bm.verts.new((INNER_R * cos_a, INNER_R * sin_a, 0.0))
    v_out = bm.verts.new((OUTER_R * cos_a, OUTER_R * sin_a, 0.0))
    inner_verts.append(v_in)
    outer_verts.append(v_out)

bm.verts.ensure_lookup_table()

# Créer les quads et déplier les UV en bande rectangulaire propre (u: 0..1, v: 0..1)
for i in range(SEGMENTS):
    j = (i + 1) % SEGMENTS
    u0 = i / SEGMENTS
    u1 = (i + 1) / SEGMENTS
    face = bm.faces.new((inner_verts[i], outer_verts[i], outer_verts[j], inner_verts[j]))
    uvs = [(u0, 0.0), (u0, 1.0), (u1, 1.0), (u1, 0.0)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv

# Trianguler proprement et recalculer les normales vers l'extérieur (+Z)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(mesh)
bm.free()

# Origine au centre géométrique + appliquer rotation & échelle
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

tri_count = len(mesh.polygons)
print(f"Ring created: {len(mesh.vertices)} verts, {tri_count} triangles, UV layers: {len(mesh.uv_layers)}")

# Sauvegarder .blend et exporter .fbx selon roblox-3d-modeling/SKILL.md
blend_dir = os.path.dirname(os.path.abspath(__file__))
export_dir = os.path.join(blend_dir, "exports")
os.makedirs(export_dir, exist_ok=True)

blend_path = os.path.join(blend_dir, "TestAura_Sonny_Ring.blend")
fbx_path = os.path.join(export_dir, "TestAura_Sonny_Ring.fbx")

bpy.ops.wm.save_as_mainfile(filepath=blend_path)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    global_scale=0.01,
    bake_space_transform=True,
)
print(f"Saved: {blend_path}")
print(f"Exported: {fbx_path}")
