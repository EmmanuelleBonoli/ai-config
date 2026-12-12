# Règles — Java / Spring Boot

Importé uniquement par les projets Spring Boot, depuis leur `CLAUDE.md`/`AGENTS.md` :
`@C:/Users/ebono/Desktop/CodePerso/ai-config/rules/stacks/spring.md`

Avec une base SQL, importer aussi `sql.md`.

## Conventions

- Javadoc sur toutes les méthodes publiques

## Tests

- Controllers : tester tous les cas HTTP (200, 400, 401, 404, 500)

## Git

Scopes recommandés : `auth`, `user`, `commande`, `produit`, `api`, `db`, `config`, `security`

```gitignore
# ===== JAVA / SPRING BOOT =====
target/
*.class
*.jar
*.war
*.ear
.mvn/wrapper/maven-wrapper.jar
hs_err_pid*
```
