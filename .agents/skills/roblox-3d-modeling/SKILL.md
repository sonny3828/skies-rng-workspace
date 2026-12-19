---
name: roblox-3d-modeling
description: Modélise, optimise et exporte des meshes 3D propres dans Blender pour Roblox Studio (anneaux, vortex, croissants, runes, armes et accessoires d'auras). À utiliser pour toute création ou retouche 3D.
---

# Standards de modélisation 3D pour Roblox

## Choix de l'outil
- **Meshes VFX et formes précises (anneaux, slashs, vortex, runes, armes, ailes)** : utiliser le serveur MCP `blender`.
- **Prototypes rapides** : utiliser `generate_mesh` ou `generate_procedural_model` du MCP `Roblox_Studio`.

## Règles obligatoires dans Blender
1. **Budget triangles** : 100 à 800 triangles pour un mesh VFX d'aura ; maximum absolu de 10 000 triangles par MeshPart (limite Roblox).
2. **Origine et transformations** : centrer l'origine sur le point d'attache ou le centre géométrique, puis appliquer rotation et échelle (`transform_apply(location=False, rotation=True, scale=True)`).
3. **Normales** : recalculer les normales vers l'extérieur (`recalculate_outside`). Préciser quand activer `DoubleSided = true` dans Studio pour les rubans et cônes ouverts.
4. **UV dépliés** : pour tout anneau ou vortex qui recevra une texture défilante, déplier les UV en bande rectangulaire propre sans couture.

## Export
- Sauvegarder le fichier source dans `blender/<NomAura>_<NomMesh>.blend`.
- Exporter en `.fbx` dans `blender/exports/<NomAura>_<NomMesh>.fbx` avec `use_selection=True`, `global_scale=0.01`, `bake_space_transform=True`.
