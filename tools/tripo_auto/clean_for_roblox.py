#!/usr/bin/env python3
"""
Nettoyage et optimisation Blender (--background) d'un asset 3D Tripo pour Roblox Studio.

Usage (via Blender CLI):
  blender --background --python tools/tripo_auto/clean_for_roblox.py -- \
      <input.glb|fbx> <output.fbx> [--max-tris 12000] [--keep-parts] [--scale 1.2]

Règles intégrées :
  - Ne lance Decimate QUE si le mesh dépasse --max-tris (défaut 12000).
  - Sécurité anti-écrasement : si la réduction requise dépasse 70 % (ex. 500k-5M tris),
    refuse le Decimate destructif direct et quitte avec le code 10 (pour passer en
    workflow High-Poly -> Low-Poly + bake DIFFUSE Color / NORMAL tangente 1024x1024).
  - Quand un léger Decimate est nécessaire : mode COLLAPSE avec delimit={'UV', 'SHARP'}
    et merge_by_distance fin (0.0001 max) afin de préserver reliefs, UV et arêtes.
  - --keep-parts : conserve chaque MeshPart séparé (sans join), applique nettoyage et
    budget --max-tris par partie, et exporte un seul .fbx multi-objets pour animation.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import bmesh
import bpy
import mathutils

MAX_SAFE_REDUCTION_RATIO = 0.70  # Bloque le Decimate direct au-delà de 70 % de réduction
MAX_TEXTURE_SIZE = 1024
FINE_MERGE_DIST = 0.0001
EXIT_ANTI_CRUSH = 10


def log(msg: str) -> None:
    print(f"[CLEAN_ROBLOX] {msg}", flush=True)


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []

    parser = argparse.ArgumentParser(
        description="Nettoie un mesh 3D dans Blender pour Roblox Studio."
    )
    parser.add_argument("input_path", type=str, help="Chemin du fichier source (.glb/.gltf/.fbx).")
    parser.add_argument("output_fbx", type=str, help="Chemin de sortie (.fbx).")
    parser.add_argument(
        "--max-tris",
        type=int,
        default=12000,
        help="Budget max de triangles par MeshPart (défaut: 12000).",
    )
    parser.add_argument(
        "--keep-parts",
        action="store_true",
        help="Ne fusionne pas les objets importés ; nettoie et budgète chaque MeshPart individuellement.",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=0.0,
        help="Taille cible (mètres) de la plus grande dimension (0 = conserver l'échelle source).",
    )
    return parser.parse_args(argv)


def sanitize_name(raw: str, idx: int) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", raw.strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned or f"Part_{idx:02d}"


def count_tris(mesh: bpy.types.Mesh) -> int:
    bm = bmesh.new()
    bm.from_mesh(mesh)
    tris = sum(max(1, len(f.verts) - 2) for f in bm.faces)
    bm.free()
    return tris


def apply_light_decimate(obj: bpy.types.Object, target_tris: int, cur_tris: int) -> None:
    ratio = max(0.05, min(0.99, target_tris / float(cur_tris)))
    mod = obj.modifiers.new(name="RobloxDecimate", type="DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = ratio
    mod.delimit = {"UV", "SHARP"}
    mod.use_collapse_triangulate = True

    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(depsgraph)
    new_mesh = bpy.data.meshes.new_from_object(eval_obj)
    old_mesh = obj.data
    obj.modifiers.clear()
    obj.data = new_mesh
    bpy.data.meshes.remove(old_mesh)
    obj.data.name = f"{obj.name}_Mesh"


def clean_single_mesh(obj: bpy.types.Object, max_tris: int) -> tuple[bool, int, int]:
    """
    Nettoie un objet Mesh individuel.
    Retourne (ok, final_tris, non_manifold_count).
    Si anti-écrasement déclenché, retourne (False, raw_tris, -1).
    """
    # Appliquer rotation/scale dans la géométrie sans toucher la position relative
    if obj.rotation_euler[:] != (0.0, 0.0, 0.0) or obj.scale[:] != (1.0, 1.0, 1.0):
        mat_rs = obj.matrix_world.to_3x3().to_4x4()
        obj.data.transform(mat_rs)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.scale = (1.0, 1.0, 1.0)

    raw_tris = count_tris(obj.data)
    log(f"  [{obj.name}] Brut : {raw_tris} tris (budget max : {max_tris})")

    # 1. Vérification anti-écrasement si au-dessus du seuil
    if raw_tris > max_tris:
        reduction_ratio = 1.0 - (max_tris / float(raw_tris))
        if reduction_ratio > MAX_SAFE_REDUCTION_RATIO:
            log(
                f"  [STOP ANTI-ÉCRASEMENT] '{obj.name}' a {raw_tris} tris vs cible {max_tris} "
                f"(réduction requise : {reduction_ratio * 100:.1f}% > 70%).\n"
                "  Un Decimate direct détruirait la silhouette et les UV.\n"
                "  Action recommandée : prévenir l'utilisateur ou basculer en workflow "
                "High-Poly -> Low-Poly avec bake DIFFUSE (Color uniquement) + NORMAL tangente en 1024x1024."
            )
            return False, raw_tris, -1

        log(
            f"  [{obj.name}] Léger Decimate COLLAPSE (delimit=UV,SHARP, réduction {reduction_ratio * 100:.1f}%)..."
        )
        apply_light_decimate(obj, max_tris, raw_tris)
    else:
        log(f"  [{obj.name}] Déjà sous le budget ({raw_tris} <= {max_tris}), Decimate ignoré.")

    # 2. Nettoyage bmesh fin (préserve reliefs, arêtes et normales propres)
    has_custom_normals = getattr(obj.data, "has_custom_normals", False)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=FINE_MERGE_DIST)

    loose_verts = [v for v in bm.verts if not v.link_faces]
    if loose_verts:
        bmesh.ops.delete(bm, geom=loose_verts, context="VERTS")

    wire_edges = [e for e in bm.edges if len(e.link_faces) == 0]
    if wire_edges:
        bmesh.ops.delete(bm, geom=wire_edges, context="EDGES")

    bmesh.ops.triangulate(bm, faces=bm.faces)
    if not has_custom_normals:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    final_tris = len(bm.faces)
    final_nm = sum(1 for e in bm.edges if not e.is_manifold)
    bm.to_mesh(obj.data)
    bm.free()

    obj.data.validate(verbose=False)
    obj.data.update()
    log(f"  [{obj.name}] Nettoyé : {final_tris} tris, {final_nm} arêtes non-manifold.")
    return True, final_tris, final_nm


def normalize_group(objs: list[bpy.types.Object], target_max_dim: float) -> None:
    """Centre la base du groupe sur (0, 0, 0) et normalise l'échelle si target_max_dim > 0."""
    all_pts = []
    for o in objs:
        for corner in o.bound_box:
            all_pts.append(o.matrix_world @ mathutils.Vector(corner))
    if not all_pts:
        return

    min_x = min(p.x for p in all_pts)
    max_x = max(p.x for p in all_pts)
    min_y = min(p.y for p in all_pts)
    max_y = max(p.y for p in all_pts)
    min_z = min(p.z for p in all_pts)
    max_z = max(p.z for p in all_pts)

    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0
    max_dim = max(max_x - min_x, max_y - min_y, max_z - min_z)
    scale = (target_max_dim / max_dim) if (target_max_dim > 0 and max_dim > 0) else 1.0

    for o in objs:
        o.location.x = (o.location.x - cx) * scale
        o.location.y = (o.location.y - cy) * scale
        o.location.z = (o.location.z - min_z) * scale
        if scale != 1.0:
            o.data.transform(mathutils.Matrix.Scale(scale, 4))
            o.data.update()


def downscale_textures() -> None:
    for img in bpy.data.images:
        if img.size[0] > MAX_TEXTURE_SIZE or img.size[1] > MAX_TEXTURE_SIZE:
            old_sz = tuple(img.size)
            img.scale(MAX_TEXTURE_SIZE, MAX_TEXTURE_SIZE)
            try:
                img.pack()
            except Exception:
                pass
            log(f"  Texture redimensionnée : {img.name} {old_sz} -> ({MAX_TEXTURE_SIZE}, {MAX_TEXTURE_SIZE})")


def import_source(input_path: Path) -> None:
    ext = input_path.suffix.lower()
    if ext in {".glb", ".gltf"}:
        bpy.ops.import_scene.gltf(filepath=str(input_path))
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=str(input_path))
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=str(input_path))
    else:
        raise ValueError(f"Format non supporté : {ext}")


def main() -> int:
    args = parse_args()
    in_path = Path(args.input_path).resolve()
    out_fbx = Path(args.output_fbx).resolve()
    out_fbx.parent.mkdir(parents=True, exist_ok=True)
    base_name = sanitize_name(out_fbx.stem.replace("_roblox", ""), 0)

    if not in_path.is_file():
        log(f"[ERREUR] Fichier introuvable : {in_path}")
        return 1

    log(
        f"Import de {in_path.name} | max_tris={args.max_tris} | "
        f"keep_parts={args.keep_parts} | scale={args.scale}"
    )

    bpy.ops.wm.read_homefile(use_empty=True)
    import_source(in_path)

    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        log("[ERREUR] Aucun objet MESH trouvé dans le fichier source.")
        return 2

    # Détacher les parents en conservant les transforms monde
    for o in meshes:
        if o.parent is not None:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw

    # Supprimer les empties/lumières/caméras importés
    for o in list(bpy.context.scene.objects):
        if o not in meshes:
            bpy.data.objects.remove(o, do_unlink=True)

    # Fusionner uniquement si --keep-parts n'est PAS actif
    if not args.keep_parts and len(meshes) > 1:
        log(f"Fusion de {len(meshes)} meshes (--keep-parts inactif)...")
        for o in bpy.context.scene.objects:
            o.select_set(o in meshes)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.join()
        meshes = [bpy.context.view_layer.objects.active]

    # Noms propres
    if len(meshes) == 1 and not args.keep_parts:
        meshes[0].name = base_name
        meshes[0].data.name = f"{base_name}_Mesh"
    else:
        for idx, o in enumerate(meshes, start=1):
            clean_part = sanitize_name(o.name, idx)
            if not clean_part.lower().startswith(base_name.lower()):
                clean_part = f"{base_name}_{clean_part}"
            o.name = clean_part
            o.data.name = f"{clean_part}_Mesh"

    # Nettoyage individuel + contrôle anti-écrasement par MeshPart
    for o in meshes:
        ok, _, _ = clean_single_mesh(o, args.max_tris)
        if not ok:
            return EXIT_ANTI_CRUSH

    normalize_group(meshes, args.scale)
    downscale_textures()

    # Export FBX (multi-objets si --keep-parts)
    bpy.ops.export_scene.fbx(
        filepath=str(out_fbx),
        use_selection=False,
        object_types={"MESH"},
        global_scale=0.01,
        bake_space_transform=True,
        path_mode="COPY",
        embed_textures=True,
    )
    log(f"Export FBX terminé : {out_fbx} ({out_fbx.stat().st_size // 1024} Ko, {len(meshes)} MeshPart(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
