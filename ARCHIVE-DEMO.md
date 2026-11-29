# P Diddy's / Trump's Secrets

Portail de demandes de service pour une collection d'archives fictives. Les noms sont des �tiquettes de comptes. Les dossiers ne d�crivent aucun fait r�el.

## D�monstration



Depuis la racine, sous Python 3.12 : `python -m portal.archive --port 18765`.
Ouvrir exactement l'adresse affich�e dans Edge ou Chrome et garder le terminal actif. Au besoin, choisir un autre port.

| Jeton | Compte | Demandes | Dossiers |
| --- | --- | --- | --- |
| viewer | Viewer | Cr�e et consulte ses demandes | Deux champs caviard�s |
| reviewer | Reviewer | S'affecte une demande et la traite | R�f�rence interne caviard�e |
| admin | Trump | Supervise et ferme les demandes r�solues | R�f�rence interne caviard�e |
| host-admin | P Diddy | M�me supervision | Dossier complet |

Ouvrir le m�me dossier avec les deux jetons administrateur pour v�rifier la diff�rence.
Cr�er ensuite une demande avec Viewer, copier son identifiant, puis utiliser le lien de retour pour chaque nouvelle action. Reviewer s'affecte la demande, note ses observations et passe par IN_PROGRESS puis RESOLVED. Trump ou P Diddy peut la fermer. Garder les jetons hors de l'�cran partag�.

## V�rification

`python -m unittest discover -s tests -v` ex�cute les tests. Sous Bash, `bash checks.sh` ex�cute aussi les contr�les du pipeline.

Les demandes et les re�us sont stock�s dans `instance/archive-requests.sqlite3`. Les jetons et les valeurs confidentielles fictives sont r�g�n�r�s � chaque d�marrage. Les identifiants de dossier restent stables. Approuver le th�me avec l'enseignant si n�cessaire.

Les PDF du dossier `Remise-Secrets-Fictifs` d�crivent la version combin�e. Le dossier `docs/` documente l'interface CLI initiale, encore accessible via `python -m portal`.
