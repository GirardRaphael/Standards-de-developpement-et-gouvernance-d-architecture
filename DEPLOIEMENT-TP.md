# Déploiement du portail sur Vercel et Neon

La racine du projet contient le point d’entrée Flask `app.py`, les dépendances de production et la configuration Vercel. Flask sert la page et les ressources de `public/`, puis traite les opérations sur `POST /api/requests`. Le navigateur transmet le jeton via l’en-tête Authorization.

1. Déployer la racine du dépôt avec le préréglage Flask. Le dossier `public/` seul fournit les fiches et le jeu de décodage.
2. Relier une base PostgreSQL dédiée et définir `DATABASE_URL` dans l’environnement serveur de production. Le rôle SQL doit pouvoir initialiser les tables et lire ou écrire les demandes et les reçus. L’adaptateur applique le schéma idempotent lors du premier accès au stockage par instance, sous verrou transactionnel.
3. Définir les variables serveur `PORTAL_VIEWER_TOKEN`, `PORTAL_REVIEWER_TOKEN`, `PORTAL_ADMIN_TOKEN` et `PORTAL_HOST_ADMIN_TOKEN` avec quatre valeurs privées distinctes de 24 caractères ou plus. Utiliser le canal privé prévu pour donner à chaque participant le jeton de son rôle.
4. Déployer la révision avec ces variables, ouvrir une fiche et déplier **Demandes de service**. Suivre le scénario de création, rejeu, traitement puis fermeture. Consulter la demande de nouveau après un rechargement pour vérifier la persistance.

Une configuration serveur incomplète produit HTTP 503 sur les demandes. Un jeton non reconnu produit HTTP 403 une fois la configuration chargée. L’interface affiche le code et le message du serveur. Les clés publiques du jeu servent à afficher les fiches d’exercice.

[Configuration Vercel](vercel.json) · [Dépendances](requirements.txt) · [Schéma PostgreSQL](sql/archive.sql) · [Adaptateur](portal/postgres.py) · [Guide de démonstration](docs/demonstration.md)
