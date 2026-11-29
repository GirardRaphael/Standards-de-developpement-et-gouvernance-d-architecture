# Contrats d’intégration

[Parcours de correction](../README.md) · [Version PDF](../Remise-Secrets-Fictifs/02-Contrats.pdf)

## Créer une demande de révision

### Transport et identification

POST /api/requests attend un objet JSON. Utiliser Content-Type: application/json et Authorization: Bearer <jeton privé>. Flask déduit le compte et son rôle. Les réponses de cette route portent Cache-Control: no-store.

### Champs et validation

operation vaut create. record est l’un des identifiants demo-001 à demo-006, en minuscules. text contient le motif (1 à 4 000 caractères après nettoyage). key est une chaîne de 1 à 128 caractères, dans l’espace du compte. Le serveur dérive le titre du dossier et fixe owner à l’identité authentifiée.

### Exemple de requête

```
{"operation":"create","record":"demo-002",
 "text":"Vérifier la version du scénario.","key":"rev-002-01"}
```

### Réponse HTTP 200 (identifiant illustratif)

```
{"request_id":"af181c5d76224b0caed640f59e21a773",
 "status":"NEW","replayed":false}
```

### Refus, absence et répétition

Un JSON invalide, une clé vide ou un motif trop long donne 400 VALIDATION. Un jeton invalide donne 403 ACCES_REFUSE. Un dossier renseigné mais inconnu donne 404 INTROUVABLE. Le rejeu identique retourne HTTP 200, le même identifiant et replayed=true. Une autre création valide sous la même clé donne 409 CONFLIT.

## Changer l’état d’une demande

### Conditions et champs obligatoires

operation vaut status. Fournir request_id (1 à 64 caractères), status (valeur exacte de l’énumération) et key. L’agent affecté ou le superviseur démarre ou résout une demande selon son état actuel. La fermeture est réservée au superviseur.

### Exemple après l’affectation

```
{"operation":"status","request_id":"af181c5d76224b0caed640f59e21a773",
 "status":"IN_PROGRESS","key":"demarrer-002-01"}
{"request_id":"af181c5d76224b0caed640f59e21a773",
 "status":"IN_PROGRESS","replayed":false}
```

### Réponses possibles

200 : changement accepté ou résultat originel rejoué. 400 VALIDATION : identifiant vide ou état inconnu. 403 ACCES_REFUSE : jeton invalide, employé, agent non affecté ou fermeture par un agent. 404 INTROUVABLE : identifiant absent de la base pour le personnel de traitement. 409 CONFLIT : transition interdite ou clé réutilisée avec d’autres données valides.

### Panne et reprise communes aux écritures

503 INDISPONIBLE indique un problème de configuration ou de stockage. Corriger la dépendance, puis reprendre la même commande avec la même clé. La demande et son reçu partagent une transaction. Un rejet ne consomme pas une nouvelle clé. Les erreurs métier exposent deux champs.

```
{"code":"ACCES_REFUSE","message":"Fermeture réservée au superviseur."}
```

## Lectures, affectation et notes

### Autres opérations sur POST /api/requests

get exige request_id et renvoie le détail. Pour un employé, une demande appartenant à autrui produit la même réponse 404 qu’une demande absente. Seuls l’agent affecté et les superviseurs reçoivent le champ notes.

list accepte un filtre status facultatif. Le résultat est un tableau de résumés avec id, title et status. Un employé voit ses propres demandes. Le personnel de traitement voit toutes celles qui correspondent au filtre.

assign exige request_id et key. L’adaptateur Web cible reviewer. Une affectation valide fait passer NEW à ASSIGNED. L’agent peut s’affecter une demande libre. Un superviseur peut intervenir sur une affectation dans les états permis.

note exige request_id, key et text (1 à 2 000 caractères). L’agent affecté ou le superviseur ajoute une note avant la fermeture. Un rejeu identique autorisé retourne le reçu initial sans ajouter une deuxième note.

### Exemples de lecture

```
{"operation":"get","request_id":"af181c5d76224b0caed640f59e21a773"}
{"operation":"list","status":"CLOSED"}
```

### Équivalent local en ligne de commande

Après python -m portal init, utiliser un compte local. Le titre et la description sont saisis au clavier pour create. Le jeton est demandé en saisie masquée. Une commande réussie écrit son JSON sur la sortie standard.

```
python -m portal --user employe create --key revision-1
python -m portal --user employe list --status CLOSED
```

[Adaptateur Flask](../app.py) · [Contrôles métier](../portal/service.py) · [CLI](../portal/__main__.py)
