# Versionnement et intégration continue

[Parcours de correction](../README.md) · [Version PDF](../Remise-Secrets-Fictifs/08-Pipeline-CI.pdf)

## Du commit au résultat de vérification

### Déclenchement

Git conserve les versions et leur historique. GitHub Actions exécute le workflow CI à chaque push ou pull request. Le job checks utilise ubuntu-latest, Python 3.12 et un délai maximal de cinq minutes. Le jeton du workflow a le droit contents: read.

### Ordre réel des contrôles

1. actions/checkout récupère la révision sans conserver ses identifiants Git. actions/setup-python prépare Python. Les deux actions utilisent Node.js 24 et sont fixées à des commits précis.

2. bash checks.sh installe requirements-dev.txt, qui inclut les dépendances applicatives, puis lance ruff format --check et ruff check.

3. unittest découvre les tests dans tests/. compileall vérifie la compilation du paquet portal. Les appels à python -m portal --help et python -m portal.archive --help vérifient les deux points d’entrée.

### Reproduire dans un environnement isolé

Sous Windows, depuis la racine dans Git Bash, créer et activer l’environnement ci-dessous. Sous Linux ou macOS, utiliser python3.12 -m venv .venv puis source .venv/bin/activate.

```
py -3.12 -m venv .venv
source .venv/Scripts/activate
bash checks.sh
```

### Effet d’un échec

set -euo pipefail interrompt le script si un contrôle échoue. GitHub marque checks en échec. Le blocage automatique de la fusion exige une règle de protection imposant checks sur la branche cible. La configuration du workflow seule ne prouve pas que cette règle est activée.

### Preuve et déploiement

Le rapport de référence est le job checks du run nº 23. La liste GitHub Actions permet de retrouver les exécutions suivantes par commit. Ce workflow exécute les vérifications du projet. La configuration du déploiement Flask sur Vercel est documentée séparément.

[Workflow](../.github/workflows/ci.yml) · [Script](../checks.sh) · [Journal de référence](https://github.com/GirardRaphael/Standards-de-developpement-et-gouvernance-d-architecture/actions/runs/46294228117/job/141444432524) · [Toutes les exécutions](https://github.com/GirardRaphael/Standards-de-developpement-et-gouvernance-d-architecture/actions/workflows/ci.yml)
