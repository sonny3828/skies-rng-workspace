---
name: roblox-3d-modeling
description: Modélise, adapte fidèlement depuis une image de référence, optimise et exporte des meshes 3D propres dans Blender pour Roblox Studio (meshes VFX célestes, anneaux, vortex, armes, créatures, visages et personnages multi-styles). À utiliser pour toute création ou retouche 3D.
---

# Standards de modélisation 3D pour Roblox (Skies RNG)

## 1. Choix du workflow selon le type d'asset
- **Mode A — Meshes VFX & formes géométriques (anneaux, slashs, vortex, runes, astres, armes, ailes)** : modélisation directe dans Blender via le MCP `blender` (modifiers propres : `Mirror`, `Bevel`, `Subdivision`, `Solidify`, `Curve`).
- **Mode B — Modèles complexes sur image de référence (visages, bustes, monstres, personnages réalistes, manga/anime ou cartoon)** :
  1. Utiliser un générateur Image-to-3D connecté (`Hyper3D Rodin`, `Tencent Hunyuan 3D`) ou importer un `.glb` généré à partir d'une référence propre, **puis** obligatoirement aligner, sculpter/corriger et optimiser dans Blender.
  2. Ne jamais se contenter de primitives `bpy` brutes pour un visage ou un monstre organique.
- **Prototypes rapides uniquement** : `generate_mesh` ou `generate_procedural_model` du MCP `Roblox_Studio`.

---

## 2. Protocole strict « Image de référence → 3D » (Mode B)
**Règle absolue :** ne JAMAIS transformer une référence stylisée (manga, anime, cartoon, dark fantasy) en anatomie humaine réaliste par défaut. Respecter à la lettre la silhouette, les proportions et le langage de formes de l'image.

1. **Audit de la référence (avant de modéliser) :**
   - Vérifier si l'image comporte des bulles de texte, des cadres ou des parties coupées (haut des cornes, cheveux, membres).
   - Si l'image est coupée ou encombrée, prévenir l'utilisateur avant de générer pour nettoyer/compléter la vue de référence (fond neutre, sujet entier, idéalement Face + Profil).
2. **Fiche de verrouillage de style (écrite avant exécution) :**
   - **Style lock :** définir le style exact et lister ce qui est interdit (ex. *peau lisse stylisée, pas de pores réalistes, pas de lèvres épaisses, pas de cheveux filandreux*).
   - **Tête & visage :** forme exacte de la mâchoire et du menton (V pointu, carré, ovale), forme/taille des yeux, couleur de la **sclère** et de la pupille, traitement du nez/bouche, implantation des cornes/cicatrices/fissures dans la peau.
   - **Cheveux :** privilégier des **masses sculptées pleines** (`Curve` avec bevel / volumes propres) suivant le flux de la référence plutôt que des mèches fines impossibles à optimiser pour Roblox.
   - **Corps :** ratio hauteur/têtes, largeur d'épaules, silhouette de profil, pose neutre (`A-pose`/`T-pose`) si rig prévu.
3. **Alignement obligatoire dans Blender :**
   - Placer l'image de référence dans Blender en `Empty` de type `IMAGE` sur le plan de face (`Front Orthographic`, axe `X-Z`).
   - Superposer le mesh sur la référence et corriger toute déviation (mâchoire, écartement des yeux, angle des cornes, volume des cheveux/corps) via un modifier **`Lattice`** ou **Proportional Editing** jusqu'à correspondance exacte de la silhouette.
4. **Boucle de vérification visuelle (avant export) :**
   - Prendre des captures **orthographiques** propres (Face, 3/4, Profil + Dos si corps entier).
   - Comparer point par point avec la référence (mâchoire, yeux, cornes, cheveux, proportions). Corriger dans Blender et recapturer tant qu'un élément majeur diverge.

---

## 3. Règles techniques obligatoires dans Blender
1. **Budget triangles :**
   - **Mesh VFX / accessoire léger :** `100` à `800` triangles.
   - **Buste / monstre / personnage détaillé :** `3 000` à `8 000` triangles par MeshPart (via `Decimate` ou remesh ciblé sans casser les courbes du visage).
   - **Maximum absolu :** `10 000` triangles par MeshPart (limite stricte Roblox).
2. **Origine et transformations :** centrer l'origine sur le point d'attache (base du cou pour un buste, pieds pour un personnage, centre géométrique pour un VFX), orienter la face vers `-Z`, puis appliquer rotation et échelle (`transform_apply(location=False, rotation=True, scale=True)`).
3. **Normales :** recalculer les normales vers l'extérieur (`recalculate_outside`). Préciser quand activer `DoubleSided = true` dans Studio pour les rubans et cônes ouverts.
4. **UV et textures :**
   - **VFX (anneaux, vortex, rubans) :** déplier les UV en bande rectangulaire propre sans couture pour les textures défilantes.
   - **Organique / Persos :** conserver des UV propres sans chevauchement et préparer/baker les textures PBR (Albedo, Normal, Roughness) compatibles `SurfaceAppearance` (ne pas compter sur des shaders procéduraux Blender non exportables).

---

## 4. Export
- Sauvegarder le fichier source dans `blender/<NomSky>_<NomMesh>.blend`.
- Exporter en `.fbx` dans `blender/exports/<NomSky>_<NomMesh>.fbx` avec `use_selection=True`, `global_scale=0.01`, `bake_space_transform=True` (ou `.glb` si textures PBR embarquées pour import direct `SurfaceAppearance`).