# Vérification et résultats

[Parcours de correction](../README.md) · [Version PDF](../Remise-Secrets-Fictifs/05-Verification.pdf)

## Huit comportements exigés par le TP

### Création valide et invalide

test_valid_creation_and_filter vérifie la création, l’état NEW et le filtre. test_invalid_creation refuse des champs invalides. Ces tests exercent le service avec une base SQLite temporaire.

### Transition et fermeture

test_invalid_transition_and_missing_assignment vérifie la transition interdite et l’affectation préalable. test_lifecycle_and_agent_cannot_close suit le cycle, refuse la fermeture par l’agent et vérifie la fermeture autorisée.

### Ressource absente et droits de lecture

test_visibility_and_missing_request couvre l’absence, la propriété de la demande et la visibilité des notes. test_reassignment_revokes_old_agent_note_and_replay_access vérifie la perte d’accès après une réaffectation.

### Répétition

test_concurrent_duplicate_and_key_conflict couvre deux créations concurrentes et le conflit de clé. test_note_retry_has_one_effect vérifie qu’un rejeu n’ajoute pas deux notes.

### Panne de persistance

test_failed_receipt_rolls_back_request_and_allows_retry force un échec pendant l’enregistrement du reçu. La demande partielle disparaît et la même clé peut ensuite réussir.

### Erreur dans l’interface

test_cli_displays_failure_without_internal_details vérifie le message d’attente, le code INDISPONIBLE et la sortie en erreur. test_service_request_workflow couvre le parcours HTTP de l’adaptateur local, les réponses de refus et les notes filtrées.

## Preuves et reproduction

### Exécution de référence

GitHub Actions, CI nº 23, commit 4387e47. Le job checks a réussi. Le journal indique 11 fichiers déjà formatés, un lint réussi et 20 tests réussis en 1,075 seconde. Les deux fichiers de tests regroupent 16 scénarios du portail et 4 scénarios du serveur d’archives local.

### Parcours observé sur le site public

Sur DEMO-002, une mauvaise combinaison a été refusée et la bonne a ouvert la fiche avec la référence masquée pour Reviewer. Une demande créée par Viewer a été rejouée avec le même identifiant. La note ajoutée par Reviewer était visible pour lui et absente du JSON de Viewer. La fermeture par Reviewer a échoué. Celle par Admin a réussi. Le filtre CLOSED a retrouvé la demande.

### Portée de ces preuves

La suite CI exerce principalement SQLite, le domaine, la CLI et le serveur local. Le parcours sur Vercel vérifie séparément l’interface publique, Flask et PostgreSQL en fonctionnement normal. Le scénario de panne est reproduit sur un stockage de test. La reprise après une panne réelle de Neon reste à valider.

### Reproduire les contrôles

Depuis la racine, activer un environnement Python 3.12 puis exécuter les commandes suivantes. Utiliser Git Bash sous Windows pour checks.sh.

```
bash checks.sh
python -m unittest discover -s tests -k failed_receipt -v
```

### Comparer les preuves

Le fichier de résultats contient des lignes extraites du journal GitHub et l’URL du job. Le README donne également accès à la liste des exécutions récentes pour vérifier le commit évalué.

[Tests du portail](../tests/test_portal.py) · [Tests HTTP locaux](../tests/test_archive.py) · [Journal de référence](https://github.com/GirardRaphael/Standards-de-developpement-et-gouvernance-d-architecture/actions/runs/46294228117/job/141444432524)
