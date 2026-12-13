---
name: relire
description: "Relecture obligatoire avant commit, sur deux axes : Règles (le code respecte-t-il les règles d'ai-config et du projet ?) et Ticket (fait-il ce que demande le ticket, ni plus ni moins ?). Deux sous-agents en parallèle, constats classés par gravité. À utiliser avant tout commit, quand l'utilisatrice dit « relis le code », ou depuis les skills coder et pr."
argument-hint: "[point de départ : branche, commit, tag] [ticket : chemin .scratch ou carte Trello]"
---

Relecture du diff entre `HEAD` (plus les changements non commités) et un point de départ, sur deux axes :

- **Règles** : le code respecte-t-il les règles écrites (ai-config, projet) ?
- **Ticket** : le code fait-il ce que demande le ticket ?

Chaque axe tourne dans un **sous-agent séparé**, en parallèle, pour qu'un axe ne pollue pas l'autre. Ce skill agrège ensuite leurs rapports.

Tout le rapport est en **français**, titres compris.

## Processus

### 1. Fixer le point de départ

- Si l'utilisatrice en donne un (commit, branche, tag), le prendre.
- Sinon : la base commune avec la branche de travail, `git merge-base HEAD development` (ou `develop`/`main` si `development` n'existe pas dans le projet).

Vérifier que le point se résout (`git rev-parse`) et que le diff n'est pas vide, **avant** de lancer les sous-agents : une mauvaise référence doit échouer ici.

Le diff à relire = `git diff <point>` (inclut le travail non commité, puisque la relecture a lieu avant le commit) + les fichiers non suivis pertinents (`git status --short`). Noter aussi `git log <point>..HEAD --oneline`.

### 2. Trouver le ticket

Dans cet ordre :

1. Le ticket donné en argument ou déjà lu dans la conversation (plan validé, `/planifier`).
2. Un ticket local `.scratch/<sujet>/issues/NN-titre.md` correspondant au nom de branche ou au sujet, avec les documents du sujet qu'il référence.
3. Une carte Trello citée dans les commits (`Refs: TRELLO-…`), via l'accès Trello si disponible.
4. Sinon, demander où est le ticket. S'il n'y en a pas, l'axe **Ticket** est sauté et le rapport le dit.

### 3. Rassembler les règles

- `C:/Users/ebono/Desktop/CodePerso/ai-config/AGENTS.md` et ses `rules/`.
- Le `CLAUDE.md` / `AGENTS.md` du projet, et tout fichier de conventions du dépôt (`CONTRIBUTING.md`, `CODING_STANDARDS.md`…).
- **Les règles du projet l'emportent** sur ai-config quand elles divergent (ex. nom de la branche de travail).

En plus des règles écrites, l'axe Règles applique toujours la **base d'odeurs de code** ci-dessous (Fowler, _Refactoring_, ch. 3). Deux principes :

- **Le projet l'emporte** : si une règle écrite autorise ce qu'une odeur signalerait, ne pas la signaler.
- **Toujours un jugement** : une odeur est une piste (« possible envie de fonctionnalité »), jamais une violation ferme. Ignorer ce que l'outillage (analyse statique, formateur) vérifie déjà.

Chaque odeur : *ce que c'est* → *comment corriger* :

- **Nom mystérieux** : fonction, variable ou type dont le nom ne dit pas ce qu'il fait ou contient. → renommer ; si aucun nom honnête ne vient, la conception est floue.
- **Code dupliqué** : la même logique apparaît dans plusieurs morceaux du changement. → extraire la forme commune, l'appeler des deux côtés.
- **Envie de fonctionnalité** : une méthode qui manipule plus les données d'un autre objet que les siennes. → la déplacer vers ces données.
- **Groupes de données** : les mêmes champs ou paramètres voyagent toujours ensemble. → les regrouper dans un type.
- **Obsession des primitifs** : une chaîne ou un nombre qui tient lieu de concept métier. → lui donner son propre petit type.
- **Switchs répétés** : le même `switch`/cascade de `if` sur le même type revient à plusieurs endroits. → polymorphisme, ou une table partagée.
- **Chirurgie au fusil** : un seul changement logique oblige à modifier beaucoup de fichiers dispersés. → regrouper ce qui change ensemble.
- **Changement divergent** : un fichier modifié pour plusieurs raisons sans rapport. → découper pour qu'un module change pour une seule raison.
- **Généralité spéculative** : abstraction, paramètre ou point d'extension sans besoin dans le ticket. → supprimer, réintégrer jusqu'à un besoin réel.
- **Chaînes de messages** : longues navigations `a.b().c().d()` dont l'appelant ne devrait pas dépendre. → cacher le parcours derrière une méthode.
- **Intermédiaire** : classe ou fonction qui ne fait presque que déléguer. → la supprimer, appeler la vraie cible.
- **Héritage refusé** : sous-classe qui ignore ou redéfinit l'essentiel de ce qu'elle hérite. → composition plutôt qu'héritage.

### 4. Lancer les deux sous-agents en parallèle

Les deux appels partent ensemble, au premier plan ; agréger les rapports qu'ils renvoient.

**Sous-agent Règles**, son prompt contient :

- la commande de diff et la liste des commits ;
- la liste des fichiers de règles de l'étape 3, **et la base d'odeurs collée en entier** (il n'y a pas accès autrement) ;
- la consigne : « Rapporte en français, par fichier/morceau : (a) chaque écart à une règle écrite, en citant la règle (fichier + règle) ; (b) chaque odeur de la base repérée, nommée, avec le morceau cité ; (c) les problèmes de sécurité : secret en dur ou commité, entrée externe non validée, injection (SQL, commande, HTML) ; (d) si le diff touche l'interface, les écarts aux règles d'accessibilité (`rules/accessibilite.md` et la section Accessibilité du `rules/stacks/<techno>.md`) : élément interactif sans libellé, zone de tap trop petite, information par la couleur seule, texte coupé à l'agrandissement, animation qui ignore la réduction des animations. Classe chaque constat : **Critique** (bug, faille, perte de données — bloque le commit), **Important** (à corriger), **Suggestion** (facultatif). Une odeur n'est jamais Critique ; un écart d'accessibilité non plus, sauf s'il rend un écran inutilisable au lecteur d'écran. Ignore ce que l'outillage vérifie. Moins de 400 mots. »

**Sous-agent Ticket**, son prompt contient :

- la commande de diff et la liste des commits ;
- le chemin ou le contenu du ticket (et des documents du sujet) ;
- la consigne : « Rapporte en français : (a) ce que le ticket demande et qui manque ou est partiel ; (b) ce que le diff fait sans que le ticket le demande (hors périmètre) ; (c) ce qui semble implémenté mais de façon erronée. Cite la ligne du ticket pour chaque constat et classe-le Critique / Important / Suggestion. Moins de 400 mots. »

Sans ticket : ne pas lancer le sous-agent Ticket, le signaler dans le rapport.

### 5. Agréger

Présenter les deux rapports sous `## Règles` et `## Ticket`, tels quels ou légèrement nettoyés. **Ne pas les fusionner ni les reclasser** entre eux (voir _Pourquoi deux axes_).

Terminer par une ligne de synthèse : nombre de constats par axe et par gravité, et le constat le plus grave **de chaque axe**. Pas de « pire constat » global.

Puis demander quels constats corriger. Corriger seulement ceux validés, relancer l'analyse statique et les tests si le code a changé. **Rien n'est commité par ce skill.**

## Pourquoi deux axes

Un changement peut réussir un axe et rater l'autre :

- du code qui respecte toutes les règles mais fait la mauvaise chose → **Règles OK, Ticket KO** ;
- du code qui fait exactement ce que demande le ticket mais casse les conventions → **Ticket OK, Règles KO**.

Les rapporter séparément empêche un axe de masquer l'autre.
