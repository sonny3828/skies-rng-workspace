---
name: skies-art-direction
description: Charte graphique stricte et règles "anti-rendu IA" pour Skies RNG. À appliquer obligatoirement pour toute création ou modification d'UI Roblox (boutons, HUD, menus, icônes, popups) ainsi que pour toute génération d'image, d'icône, de texture 2D ou de concept art.
---

# Direction Artistique & Règles « Anti-Rendu IA » (Skies RNG)

**Référence visuelle :** Dark fantasy sobre, architecturale et atmosphérique (*Deepwoken* × *Sol's RNG* épuré). Le rendu doit évoquer la pierre sombre, l'encre, le parchemin vieilli et le métal mat — jamais une application SaaS moderne ni un rendu 3D plastique généré par IA.

---

## 1. Liste noire absolue (INTERDIT partout)

### Interdit dans l'UI Roblox
- **Aucun `UICorner` (`0px` strict)** sur les fenêtres, boutons, cartes, sliders, tooltips ou barres de progression.
- **Aucun composant style iOS / web moderne :** pas de toggles en pilule glissante, pas de poignées de slider rondes, pas d'ombres portées floues géantes.
- **Aucune palette « IA générique » :** interdit au bleu-nuit saturé (`#0F172A`), aux dégradés cyan/violet/magenta, aux bordures néon fluo ou aux fonds en verre brillant (*glassmorphism* flashy).
- **Aucun texte décoratif inutile :** pas d'emojis dans l'UI, pas de badges de touches clavier (`[E]`, `[Tab]`, `[H]`) affichés à l'écran, pas de labels permanents sous les icônes de la barre latérale.
- **Aucune animation « rebondissante » :** interdit aux `Bounce`, `Elastic` ou grossissements exagérés (`scale 1.15`) au survol.
- **Aucun `rbxassetid://` inventé :** si une icône PNG n'existe pas encore, utiliser un tracé géométrique minimaliste net ou un champ vide dans `UIIcons.luau`.

### Interdit dans les images, icônes et textures 2D
- **Fini l'aspect « AI slop » :** interdire dans les prompts tout rendu *hyper-glossy*, peau/surface en plastique lisse, éclairage rim-light cyan + orange systématique, symétrie surchargée en filigranes d'or génériques ou détails microscopiques illisibles.
- **Pour les icônes d'UI :** jamais d'icônes 3D ombrées, jamais de dégradés multicolores, jamais d'arrière-plan complexe. Toujours un **pictogramme plat monochrome** (ivoire `#E6E1D6` sur fond transparent), silhouette lisible même en `24x24 px`.
- **Pour les textures / illustrations / skyboxes :** privilégier des coups de pinceau visibles, un léger grain mat, des contrastes nets et une palette limitée (3 à 4 teintes maximum) plutôt qu'un rendu lisse hyper-saturé.

---

## 2. Charte UI Roblox (Fait main & Architectural)
- **Couleurs :**
  - Fond principal : charbon/encre quasi mat `#08090B` à `#101114` (`BackgroundTransparency` `0.08`–`0.20`).
  - Texte principal : ivoire `#E6E1D6` | Texte secondaire : cendre `#7D7F85`.
  - Bordure extérieure : `UIStroke 1px` gris pierre `#2B2E34`.
  - Accent sobre : bronze/or désaturé `#B8A88A` (jamais jaune fluo).
  - Couleurs de rareté : utilisées uniquement par touches fines (liseré `1px` ou `2px`, teinte discrète du label `1 in X`), jamais en aplat criard sur toute une carte.
- **Finitions caractéristiques :**
  - Double filet discret sur les fenêtres majeures et le bouton principal `ROLL` (cadre interne en retrait de `4px`, `UIStroke 1px`, `#B8A88A` à `Transparency = 0.80`).
  - Séparateurs nets `1px` au lieu de blocs empilés avec des marges géantes.
  - Toggles = **case carrée `1px`** remplie d'un petit carré net quand active.
  - Sliders = **rail plat `2px`** avec curseur carré ou losange (`Rotation = 45`).
- **Typographie :**
  - Serif (`Antique` ou `Merriweather`) pour les titres, noms de Skies et `ROLL`.
  - Sans-serif sobre (`Gotham` / `SourceSans`) pour les chiffres, valeurs et paramètres.
- **Micro-interactions :**
  - Transitions courtes et sèches (`0.10s` à `0.14s`, `Enum.EasingStyle.Quad`) : léger éclaircissement du fond + passage de la bordure vers `#B8A88A` au survol.

---

## 3. Règles de génération d'images & icônes (Prompts propres)
Lorsqu'il faut rédiger un prompt pour générer un visuel :
1. **Icône / Logo UI :** imposer *"flat minimalist monochrome glyph icon, crisp clean edges, ivory white (#E6E1D6) silhouette on solid flat black or transparent background, sharp geometric lines, subtle dark fantasy RPG UI style, zero gradients, zero 3D shading, zero glow"*.
2. **Concept art / Illustration / Sky :** imposer une **direction matière concrète** (*"matte oil painting texture, visible restrained brushwork, subtle film grain, muted atmospheric palette, dark fantasy engraving / painterly illustration, no glossy plastic sheen, no neon cyan-magenta rim light, no overly polished AI airbrushing"*).
3. **Textures VFX (particules, nuages, runes) :** fond noir pur (pour rendu additif) ou alpha net, formes simples et organiques, zéro texte artefact.

---

## 4. Contrôle qualité avant livraison
Avant de valider toute UI ou image générée, vérifier via `screen_capture` ou inspection directe :
1. Aucun coin arrondi (`UICorner`) n'a survécu dans l'UI.
2. Les contrastes, alignements au pixel près et espacements sont cohérents (pas de surcharge visuelle).
3. L'image ou l'icône reste parfaitement lisible en petite taille et ne comporte aucun cliché visuel « brillant / plastique / néon IA ».