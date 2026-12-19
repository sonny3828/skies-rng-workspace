---
name: roblox-r15-animation
description: Crée, ajuste et intègre des animations R15 d'auras (lévitation, posture épique, transitions, cutscenes) dans Roblox Studio.
---

# Standards d'animation R15 pour Auras

## Outils
- Utiliser `generate_animation` du MCP `Roblox_Studio` pour générer une animation R15 (jusqu'à 10 secondes) sur un rig R15.
- Vérifier ensuite la pose et les collisions avec les meshes de l'aura via `screen_capture` en playtest.

## Règles obligatoires
1. **Rig** : cibler uniquement `Enum.HumanoidRigType.R15`.
2. **Priorités** : `Enum.AnimationPriority.Idle` pour une posture statique/lévitation (ou `Action` si elle doit remplacer la course), et `Action4` pour une cutscene d'obtention.
3. **Boucle fluide (`Looped = true`)** : la dernière keyframe doit être identique à la première (`t = 0`), avec easing `Sine` ou `Cubic` (InOut).
4. **Vie dans la pose** : inclure un micro-mouvement de respiration sur `UpperTorso` et un léger flottement vertical sur `LowerTorso`.
5. **Publication** : publier l'animation sous le **Groupe Roblox du projet** (jamais un compte perso) et stocker l'instance `Animation` dans `ReplicatedStorage/Auras/<NomAura>/Animations/`.
