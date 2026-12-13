# Règles — Accessibilité

Valables pour toute interface (mobile, web), quelle que soit la techno. Les
moyens propres à chaque techno sont dans `rules/stacks/<techno>.md`.

## À respecter dans toute UI

- **Libellé pour le lecteur d'écran** : tout élément interactif sans texte
  visible (bouton icône, image cliquable) a un libellé qui dit ce qu'il fait,
  traduit comme le reste de l'interface. Un élément purement décoratif est
  exclu du lecteur d'écran
- **Zone de tap** : au moins 48 × 48 dp (44 × 44 pt sur iOS), même si l'élément
  dessiné est plus petit
- **Pas d'information par la couleur seule** : un état (erreur, sélection,
  verrouillé) se lit aussi par une icône, un texte ou une forme
- **Contraste** : texte au moins 4,5:1 sur son fond (3:1 pour un gros texte ou
  une icône utile) ; passer par les tokens de couleur du projet
- **Taille de police système** : le texte suit l'agrandissement choisi par
  l'utilisateur ; pas de hauteur fixe qui le coupe, vérifier à 200 %
- **Animations** : une animation longue, infinie ou clignotante respecte le
  réglage système qui réduit les animations
- **Ordre de lecture** : le lecteur d'écran parcourt l'écran dans un ordre
  logique, et un groupe d'éléments qui forment une seule information (icône +
  nombre) est lu d'un seul tenant

## Vérifier

Une relecture de diff attrape les oublis, pas les problèmes de parcours. Avant
une sortie, passer les écrans modifiés au lecteur d'écran (TalkBack, VoiceOver)
et à la plus grande taille de police.
