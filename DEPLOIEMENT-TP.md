# Portail complet sur Vercel

La page publique garde le dossier anim�, les �nigmes et les fiches fictives. Apr�s ouverture d'une fiche, le volet **Demandes de service** utilise une API distincte. Les cl�s de la simulation ne donnent aucun droit sur cette API.

## Configuration

1. Connecter une base PostgreSQL d�di�e au projet Vercel et renseigner `DATABASE_URL` comme variable d'environnement serveur. Ex�cuter ensuite `sql/archive.sql` dans la base.
2. D�finir quatre jetons distincts d'au moins 24 caract�res : `PORTAL_VIEWER_TOKEN`, `PORTAL_REVIEWER_TOKEN`, `PORTAL_ADMIN_TOKEN` et `PORTAL_HOST_ADMIN_TOKEN`. Conserver les jetons dans les variables d'environnement serveur et distribuer chaque jeton au compte correspondant.
3. S�lectionner le pr�r�glage Flask pour d�ployer la r�vision du portail complet. Le point d'entr�e est `app.py`. Une adresse Vercel cr��e uniquement � partir du dossier `public/` sert la simulation statique.

## V�rifier

Ouvrir un dossier et d�plier **Demandes de service**. Cr�er une demande avec Viewer, puis l'affecter au Reviewer. Passer � `IN_PROGRESS`, ajouter une note, puis r�soudre. V�rifier que Reviewer ne peut pas fermer la demande et que la fermeture par un administrateur r�ussit. Filtrer ensuite par `CLOSED`.

Relancer le test depuis une seconde session pour confirmer la persistance. Rejouer une commande avec sa m�me cl� pour v�rifier le retour du re�u original. En cas d'�chec de stockage, la transaction annule la demande et le re�u ensemble.
