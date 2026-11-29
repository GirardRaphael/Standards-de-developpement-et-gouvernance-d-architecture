# Portail de demandes de service · Archives fictives

**Raphaël Girard — TP de standards de développement et de gouvernance d’architecture**

Un employé ouvre un dossier fictif et demande sa révision. Un agent s’affecte la demande, ajoute ses observations et la résout. Un superviseur autorise ensuite sa fermeture. Ce parcours illustre les frontières du domaine, le contrôle des droits et la reprise d’une commande sans doublon.

[Ouvrir le site de démonstration](https://fictional-records-archive.vercel.app/) · [Consulter les exécutions du pipeline](https://github.com/GirardRaphael/Standards-de-developpement-et-gouvernance-d-architecture/actions/workflows/ci.yml)

## Parcours de correction

| Ordre de lecture | Document ou code | Version imprimable |
|---|---|---|
| 1 · Conception | [Contexte, acteurs, règles, risques et diagramme](docs/conception.md) | [Fiche de conception, 3 pages](Remise-Secrets-Fictifs/01-Conception.pdf) |
| 1 · Diagramme | [Frontières, transaction et modèle de données](docs/architecture.md) | [Diagramme et données](Remise-Secrets-Fictifs/06-Diagramme-frontieres.pdf) |
| 2 · Contrats | [Opérations HTTP, réponses JSON, erreurs et rejeu](docs/contrats.md) | [Contrats](Remise-Secrets-Fictifs/02-Contrats.pdf) |
| 3 · Implémentation | [Domaine](portal/domain.py) · [Service](portal/service.py) · [Ports](portal/ports.py) · [Flask](app.py) · [PostgreSQL](portal/postgres.py) · [SQLite](portal/sqlite.py) | Voir le diagramme du livrable 1 |
| 4 · Vérification | [Cas de test et portée des résultats](docs/verification.md) · [Sources des tests](tests/) · [Résultats enregistrés](docs/verification-ci.txt) | [Vérification](Remise-Secrets-Fictifs/05-Verification.pdf) |
| 5 · Décision d’architecture | [ADR 001 · Stockage et idempotence](docs/adr-001.md) | [ADR](Remise-Secrets-Fictifs/03-ADR.pdf) |
| 6 · Démonstration | [Scénario de sept minutes et changement en direct](docs/demonstration.md) | [Guide de manipulation](Remise-Secrets-Fictifs/04-Demonstration.pdf) |
| 7 · Versionnement et CI | [Déclencheurs, étapes et reproduction](docs/ci.md) · [Workflow](.github/workflows/ci.yml) · [Preuve d’exécution](https://github.com/GirardRaphael/Standards-de-developpement-et-gouvernance-d-architecture/actions/runs/46294228117/job/141444432524) | [Pipeline CI](Remise-Secrets-Fictifs/08-Pipeline-CI.pdf) |

## Essayer le projet

**Sur Vercel.** Ouvrir **Case files**, choisir une fiche et déplier **Training keys**. Saisir une clé d’exercice, résoudre l’énigme et ouvrir **Demandes de service**. Le formulaire demande alors un jeton privé pour les opérations sur la base PostgreSQL. Les six fiches publiques et leurs clés d’exercice illustrent le caviardage. Le contrôle des demandes et des notes s’effectue côté serveur. [Guide pas à pas](docs/demonstration.md)

**Sur un ordinateur en classe.** Depuis la racine du projet, avec Python 3.12, lancer le serveur de démonstration local. Il affiche une adresse et quatre jetons temporaires dans le terminal. Ouvrir cette adresse et garder le terminal actif. Les demandes persistent dans `instance/archive-requests.sqlite3`. Ce mode permet d’essayer chaque rôle dans sa propre instance. [Guide local](ARCHIVE-DEMO.md)

```sh
python -m portal.archive --port 18765
```

**Pour reproduire le pipeline.** Dans un environnement Python 3.12 activé, exécuter `bash checks.sh` depuis la racine. Sous Windows, utiliser Git Bash. [Procédure d’installation](docs/ci.md) · [Configuration de Vercel et de Neon](DEPLOIEMENT-TP.md)
