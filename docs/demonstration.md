# Guide de démonstration

[Parcours de correction](../README.md) · [Version PDF](../Remise-Secrets-Fictifs/04-Demonstration.pdf)

## Parcours de sept minutes

### Avant le cours

Pour le site public, préparer les jetons privés Viewer, Reviewer et Admin hors de l’écran partagé. Pour rejouer l’exercice dans une instance indépendante sans jetons de production, lancer le serveur local décrit dans le README. Les interfaces diffèrent, mais utilisent le même service.

### 0 à 1 min · Expliquer les frontières

Montrer le diagramme. Distinguer le dossier fictif sélectionné (DEMO-002) de l’identifiant de demande que le serveur va créer. Repérer Flask, Service, le domaine et le stockage.

### 1 à 2 min · Ouvrir la fiche

Sur Vercel, ouvrir Case files, puis Rooftop video storyboard. Entrer la clé d’exercice studio-pass. Sur 18 images, un tiers donne 6 plans extérieurs et 12 intérieurs. Le produit vaut 72. Entrer 06-12-72. La référence interne est masquée. Déplier Demandes de service.

### 2 à 4 min · Produire une demande, puis la traiter

Saisir le jeton privé Viewer, choisir la création, entrer un motif fictif et envoyer deux fois de suite avec les mêmes champs. Copier request_id. Le second résultat indique replayed=true. Avec Reviewer, saisir cet identifiant, choisir l’affectation, puis changer l’état à IN_PROGRESS.

### 4 à 6 min · Comparer les droits

Ajouter une note interne avec Reviewer. Consulter la demande avec Viewer, puis avec Reviewer et comparer la présence du champ notes. Avec Reviewer, passer à RESOLVED, puis tenter CLOSED. Montrer le refus. Avec Admin, fermer la demande puis filtrer la liste sur CLOSED.

### 6 à 7 min · Montrer la preuve

Ouvrir le job checks lié dans le README. Relier un comportement observé au test qui le couvre. Pour illustrer une panne, utiliser le test ciblé plutôt que d’interrompre la base de la classe.

## Changement en direct

### Exemple proposé à l’enseignant

Nouvelle exigence : seuls les superviseurs peuvent lire les notes. Poser d’abord la question de l’écriture : dans cet exemple, l’agent affecté garde le droit d’ajouter une note.

### Frontière touchée

La projection de lecture est construite dans Service.get, dans portal/service.py. Après la vérification du propriétaire, supprimer notes du dictionnaire retourné pour tout acteur dont le rôle diffère de Role.SUPERVISOR. Le contenu persistant et la commande note conservent leur forme.

### Modifications et preuves attendues

Dans test_visibility_and_missing_request, vérifier que le champ est absent pour l’agent affecté et l’employé, puis présent pour le superviseur. Vérifier aussi que la note ajoutée par l’agent apparaît une seule fois au superviseur. Exécuter bash checks.sh et reprendre get dans l’interface avec les trois rôles.

### Seconde question possible

Si une réponse se perd après la création, reprendre le même compte, les mêmes données et la même clé. Le reçu doit retourner l’identifiant original. Expliquer pourquoi un nouvel identifiant d’idempotence exprime une autre commande.

### Ce que l’évaluateur peut constater

La démonstration est réussie si la règle modifiée est appliquée par le service sur toutes ses interfaces et si un test détecte le retour à l’ancien comportement. Cet exercice décrit une modification potentielle pour la classe.

[Ouvrir la démo](https://fictional-records-archive.vercel.app/) · [Tests du portail](../tests/test_portal.py) · [Déploiement](../DEPLOIEMENT-TP.md)
