# Règles du projet AuraRNG (style Sol's RNG)

## Architecture Roblox Studio
- `ReplicatedStorage/Auras/<NomAura>` : dossier isolé par aura (MeshParts, Attachments, ParticleEmitters, dossier `Animations`).
- `ReplicatedStorage/Shared` : modules de données (table des raretés, poids RNG).
- `ServerScriptService/RNGCore` : logique de tirage RNG, inventaire et DataStore.
- `StarterPlayer/StarterPlayerScripts/ClientEffects` : effets locaux, caméra et cutscenes.

## Sécurité et collaboration Team Create
- Ne JAMAIS calculer un tirage RNG ou valider une rareté côté client : tout tirage s'exécute côté serveur.
- Ne jamais modifier un dossier `Auras/<NomAura>` ou un script sur lequel l'autre développeur travaille sans confirmation.
- Conserver les sources de textures générées dans `/vfx/` et les fichiers Blender dans `/blender/`.
