# Vidéos chrétiennes : le couple David et Sarah

| Épisode | Thème | Fichier |
|---|---|---|
| 1. « Ce n'est qu'un biberon… » | Se reprendre avec douceur (Proverbes 15:1) | `episode-01/episode-01-ce-nest-quun-biberon.mp4` |
| 2. « J'avais quelque chose à te dire… » | S'écouter sans se renfermer (Jacques 1:19) | Script prêt, à générer : `episode-02/script.md` |

## Références à réutiliser dans chaque épisode

À passer dans `reference_images_creation_ids` de Modif.

| Référence | Image | creation_id |
|---|---|---|
| Couple et cuisine | `personnages/david-et-sarah.png` | `6b2c04ec569afb3a9d8934e4` |
| David | `personnages/david.png` | `6b2c0512569afb3a9d89352c` |
| Sarah | `personnages/sarah.png` | `6b2c0535569afb3a9d89354c` |

- **David** : t-shirt vert sauge, chino bleu nuit, barbe courte, alliance. Voix Modif : Charlie.
- **Sarah** : chemisier jaune moutarde, jean, tresses attachées bas, alliance. Voix Modif : Matilda.
- **Narrateur** : voix Modif George.

## Méthode

- Dialogues : MiniMax H3 Max, 768p, 9:16. Générer d'abord chaque réplique en voix off, puis la passer en référence audio (une par personnage). Des références de 10 à 12 s ont échoué deux fois ; des répliques de 2 à 7 s ont fonctionné.
- Scènes sans parole : Seedance 2.0 Mini, 720p, 9:16, bouche fermée, puis voix off au montage.
- Montage : `python3 episode-01/montage.py <dossier des sources> <sortie.mp4>` (ffmpeg et Pillow).
