---
name: roblox-3d-modeling
description: Modélise, adapte fidèlement depuis une image de référence, optimise et exporte des meshes 3D propres dans Blender pour Roblox Studio en utilisant uniquement Blender (bpy), Poly Pizza et Poly Haven. À utiliser pour toute création ou retouche 3D.
---

# Standards de modélisation 3D pour Roblox (Skies RNG)

## 1. Outils disponibles (ne pas appeler d'autres intégrations)
- **Blender MCP (`bpy`)** : modélisation, déformation, UV, textures, rendu viewport et export.
- **Poly Pizza** : recherche et import de **base meshes** propres (têtes, bustes, corps, créatures, accessoires) à modifier/resculpter plutôt que de partir de zéro sur de l'organique complexe.
- **Poly Haven** : matériaux et textures PBR propres (pierre, métal, peau, tissu, bois).
- **Import local (`blender/imports/`)** : si l'utilisateur dépose un `.glb`/`.fbx` externe, l'importer puis le nettoyer/déformer/optimiser dans Blender.
- **INTERDIT :** ne jamais appeler l'outil MCP Tripo (API vide), Hyper3D Rodin, Hunyuan 3D, Meshy ou Sketchfab. Tripo Web Pro est autorisé **uniquement** sur demande explicite « utilise Tripo » via le script local `tools/tripo_auto/tripo_web_gen.py` (`--prompt` en Texte → 3D, ou `--image <chemin(s)>` en Image → 3D / Multi-View depuis `blender/references/`, 1 essai max, zéro retry ; nettoyage via `tools/tripo_auto/clean_for_roblox.py`, variable d'env optionnelle `BLENDER_PATH`). Si une image est collée uniquement dans le chat sans chemin local, demander immédiatement à l'utilisateur de la sauvegarder dans `blender/references/` sans jamais basculer en Texte → 3D à la place.
- **Prérequis locaux Tripo Web (par poste) :** `tools/tripo_auto/tripo_web_gen.py` nécessite une installation locale de Playwright (`python -m playwright install chromium`) et sa propre connexion `--login` (le dossier `tools/tripo_auto/chrome_profile/` n'est pas partagé sur Git). Sans ça, se contenter de `tools/tripo_auto/clean_for_roblox.py`, des exports déjà présents dans `blender/exports/tripo_ready/` ou de `bpy`.
- **Prototypes rapides uniquement :** `generate_mesh` ou `generate_procedural_model` du MCP `Roblox_Studio`.

---

## 2. Protocole strict « Image de référence → 3D » (sans générateur IA 3D)

**Règle absolue :** ne JAMAIS transformer une référence stylisée (manga, anime, cartoon, dark fantasy) en tête humaine réaliste par défaut.

### Étape 1 — Fiche de proportions & style (écrite AVANT de coder)
Analyser l'image et verrouiller par écrit :
- **Style lock :** ex. *manga/anime lisse*, *cartoon chunk*, *dark fantasy*. Lister explicitement ce qui est interdit (*pas de mâchoire réaliste carrée, pas de lèvres épaisses, pas de particules de cheveux filandreuses, pas de bruit craquelé partout*).
- **Silhouette précise :** forme exacte de la mâchoire/menton (V pointu, ovale, carré), taille/forme des yeux et couleur de la **sclère**, nez/bouche (minimaliste ou volumétrique), implantation exacte des cornes/accessoires, silhouette des cheveux et proportions du corps.
- Si l'image est très recadrée ou encombrée de bulles/texte, le signaler à l'utilisateur pour valider les parties hors-champ avant de modéliser.

### Étape 2 — Calque de référence obligatoire dans Blender
- Charger l'image de référence dans Blender via un `Empty` de type `IMAGE` placé sur le plan `X-Z` (vue `Front Orthographic`), centré sur l'axe `X = 0`.
- Toutes les proportions principales (mâchoire, pommettes, yeux, racines des cornes, volume des cheveux, épaules/corps) doivent être **alignées visuellement** sur ce calque.

### Étape 3 — Stratégie de géométrie (choisir la bonne méthode)
1. **Hard-surface & VFX (anneaux, vortex, runes, armes, astres, ailes) :** construction propre en `bpy` avec modifiers (`Mirror`, `Subdivision`, `Bevel`, `Solidify`, `Curve`).
2. **Visages, bustes, monstres et personnages :**
   - **Priorité 1 — Base mesh Poly Pizza + Reshape :** chercher d'abord sur `Poly Pizza` une base proche (buste, crâne, humanoïde, monstre), l'importer, puis la remodeler fidèlement sur le calque de référence avec un modifier **`Lattice`** (grille 3D de déformation) + `Mirror` + ajustements `bmesh` ciblés.
   - **Priorité 2 — Blocage propre depuis zéro :** si rien ne convient sur Poly Pizza, bloquer en `Mirror` + `Subdivision Surface` (cage basse définition ajustée vertex par vertex sur le calque de référence, ou `Metaballs` convertis + `Voxel Remesh` + `Smooth`). Ne jamais empiler des sphères/cylindres bruts visibles.
3. **Cheveux (règle stricte) :**
   - **INTERDIT :** les systèmes de particules (`Hair`), les mèches filandreuses fines ou les plans transparents brouillons.
   - **OBLIGATOIRE :** sculpter les cheveux en **masses pleines stylisées** à l'aide de **`Bezier Curves`** munies d'un `bevel_object` (section en losange/amande) et d'un `taper_object` (pointe fine aux extrémités), converties en mesh propre suivant exactement le volume et la direction de la référence.
4. **Détails fins du visage (sclère, pupilles, fines fissures, veines, tatouages) :**
   - Ne pas utiliser de textures procédurales Voronoi/Noise génériques sur tout le visage.
   - Déplier les UV du visage en **projection frontale propre** (`project_from_view` en vue Face) et générer une **texture 2D propre** (via script Python `PIL`/image ou peinture de masque ciblée) qui reproduit fidèlement les traits exacts de la référence, puis l'appliquer en `Image Texture` (exportable vers Roblox). Utiliser **Poly Haven** pour les matériaux de surface (cornes, pierre, métal, tissu).

### Étape 4 — Boucle de vérification visuelle (obligatoire avant export)
1. Rendre/capturer des vues **orthographiques** propres du viewport (`Face` avec et sans référence visible, `3/4`, `Profil`, et `Dos` si corps complet).
2. Comparer honnêtement point par point avec l'image (mâchoire, yeux, cornes, cheveux, corps).
3. Tant qu'un élément majeur ne correspond pas, corriger le `Lattice` / les courbes / la texture et recapturer avant de valider.

---

## 3. Règles techniques obligatoires dans Blender
1. **Budget triangles (plafond Roblox ~20 000 tris par MeshPart) :**
   - **Mesh VFX / accessoire léger :** `100` à `800` triangles.
   - **Petit prop / décor :** `1 500` à `4 000` triangles (`--max-tris 4000`).
   - **Accessoire avatar UGC rigide :** `4 000` triangles max.
   - **Asset hero (enclume, arme, relique) :** `8 000` à `12 000` triangles (`--max-tris 12000`).
   - **Créature / dragon / boss :** `12 000` à `18 000` triangles (`--max-tris 18000`, et `<= 18 000` par MeshPart si multi-parties avec `--keep-parts`).
   - **Sécurité anti-écrasement :** si la réduction nécessaire dépasse `70 %` (ex. mesh Tripo brut 500k–5M tris), ne pas faire de `Decimate` direct — prévenir l'utilisateur ou passer par un workflow High-Poly → Low-Poly + bake `DIFFUSE` (Color) et `NORMAL` tangente `1024×1024`.
2. **Origine et transformations :** centrer l'origine sur le point d'attache (base du cou pour un buste, pieds pour un personnage, centre géométrique pour un VFX), orienter la face vers `-Z`, puis appliquer rotation et échelle (`transform_apply(location=False, rotation=True, scale=True)`).
3. **Normales :** recalculer les normales vers l'extérieur (`recalculate_outside`). Préciser quand activer `DoubleSided = true` dans Studio pour les rubans et cônes ouverts.
4. **UV et textures :**
   - **VFX (anneaux, vortex, rubans) :** déplier les UV en bande rectangulaire propre sans couture pour les textures défilantes.
   - **Organique / Persos :** UV propres sans chevauchement ; exporter/baker les textures images (Albedo, Normal, Roughness) compatibles `SurfaceAppearance` (ne pas compter sur des nœuds procéduraux Blender qui ne s'exportent pas en FBX).

---

## 4. Export
- Sauvegarder le fichier source dans `blender/<NomSky>_<NomMesh>.blend`.
- Exporter en `.fbx` dans `blender/exports/<NomSky>_<NomMesh>.fbx` avec `use_selection=True`, `global_scale=0.01`, `bake_space_transform=True` (ou `.glb` si textures PBR embarquées pour import `SurfaceAppearance`).