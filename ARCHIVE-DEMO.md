# Essayer la version locale en classe

Depuis la racine, avec Python 3.12, lancer `python -m portal.archive --port 18765`. Le terminal affiche l’adresse locale et un jeton temporaire pour chaque compte. Ouvrir l’adresse affichée. Le serveur écoute sur la boucle locale. L’arrêt du processus se fait par Ctrl+C.

| Compte local | Fiche fictive | Demandes de service |
|---|---|---|
| Viewer (`viewer`) | Résumé | Créer, consulter ses propres demandes |
| Reviewer (`reviewer`) | Résumé et emplacement | S’affecter une demande, ajouter une note, traiter, résoudre |
| Trump (`admin`) | Résumé et emplacement | Superviser et fermer |
| P Diddy (`host-admin`) | Fiche complète | Superviser et fermer |

Ces noms désignent des comptes de démonstration. Le serveur local renouvelle les jetons et les valeurs fictives des fiches à chaque démarrage. Les demandes et leurs reçus persistent dans `instance/archive-requests.sqlite3`. Les identifiants de dossier sont stables. Dans le formulaire de traitement, copier l’identifiant retourné après la création et utiliser le lien de retour pour l’action suivante.

La CLI autonome utilise une instance distincte dans `instance/requests.sqlite3`. Pour l’essayer, exécuter `python -m portal init` une fois dans une instance neuve, puis `python -m portal --user employe create --key revision-1`. Saisir le jeton de ce compte à l’invite masquée.

[Retour au parcours de correction](README.md) · [Scénario sur Vercel](docs/demonstration.md)
