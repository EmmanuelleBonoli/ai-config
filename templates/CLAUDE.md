# CLAUDE.md — <Nom du projet>

<!--
Modèle pour un nouveau projet : copier à la racine du projet (CLAUDE.md, ou AGENTS.md
pour un autre agent), remplir les sections, supprimer ce qui ne sert pas.
Les règles communes (AGENTS.md d'ai-config) sont déjà chargées globalement :
ne pas les recopier ici, n'écrire que ce qui est propre au projet.
-->

<!-- Règles de la techno (garder les lignes utiles, une par ligne, sans indentation) : -->
@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/flutter.md
@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/vue.md
@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/react.md
@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/spring.md
@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/sql.md

## Présentation

<Ce que fait le projet, en 2-3 phrases.>

## Stack technique

| Domaine | Technologie |
|---|---|
| Framework | <…> |
| Gestion d'état | <…> |
| Base de données / backend | <…> |
| CI/CD | <…> |

## Architecture

```
<arborescence principale et rôle de chaque dossier>
```

## Patterns de code à respecter

- <choix propres au projet : gestion d'état, gestion d'erreurs, services…>

## Images générées

<!-- Lu par le skill generer-image. Supprimer la section si le projet n'a pas d'assets visuels. -->

- **Style** : <description du style graphique en une ou deux phrases>
- **Prompt de style** (en anglais) : `<style prompt réutilisé à chaque génération>`
- **Références** : <assets existants à joindre selon le type d'image (personnages, icônes, décors)>
- **Sortie** : <dossier des assets et déclaration éventuelle (pubspec.yaml…)>

## Secrets & sécurité

- <fichiers de secrets ignorés par git, modèle à copier, clés à ne jamais changer…>

## Commandes essentielles

```bash
# Installer les dépendances
<…>
# Analyse statique (obligatoire avant commit)
<…>
# Tests (obligatoires avant PR) — variante courte pour l'agent si elle existe
<…>
# Lancer en dev
<…>
```

## Tests

- <emplacement, doublures et harnais partagés, pièges connus>

## Git & branches

Règles communes : voir ai-config (`rules/git-conventions.md`). Ce projet :

- Branche `staging` : <oui : main ← staging ← development | non : main ← development>
- Base des PR de ticket : `development`
- Scopes de commit courants : <…>

## CI/CD

- <déclencheurs et étapes du pipeline>

## Dettes techniques connues

- <…>
