# Diagramme des frontières et base de données

[Parcours de correction](../README.md) · [Version PDF](../Remise-Secrets-Fictifs/06-Diagramme-frontieres.pdf)

## Du navigateur à la transaction

```mermaid
flowchart TD
    UI["Navigateur · dossier et formulaire"] -->|"POST /api/requests"| HTTP["Flask · authentification"]
    CLI["CLI / serveur HTTP local"] --> S
    HTTP --> S
    subgraph Module["Module propriétaire des demandes"]
      S["Service · autorisation et cas d’utilisation"] --> R["Request · invariants et états"]
      S --> P["Ports · Storage et RequestRepository"]
    end
    P -.->|"transaction locale"| SQ["SQLite · demande et reçu"]
    P -.->|"transaction partagée"| PG["PostgreSQL · demande et reçu"]
    PG -->|"échec de stockage"| E["Annulation · INDISPONIBLE"]
    SQ -->|"échec de stockage"| E
```

### Parcours d’une commande

Le navigateur envoie du JSON au point d’entrée Flask. Après authentification, le service ouvre une transaction, vérifie l’autorisation et délègue le changement d’état au domaine. Pour une écriture réussie, la demande et le reçu sont validés ensemble. Une erreur annule la transaction.

### Autres points d’entrée

La CLI dans portal/__main__.py et le serveur local dans portal/archive.py construisent le même Service avec SQLiteStorage. Le site Vercel construit le service avec PostgresStorage. Les ports définissent ce que les trois points d’entrée peuvent demander au stockage.

## Modèle de données et cycle de vie

### requests : une ligne par demande

id est la clé primaire. owner et status servent aux filtres. body contient le document JSON complet avec id, owner, title, description, status, assignee et notes. Chaque note contient author et text. Le service retire les notes de la réponse si le lecteur n’y a pas droit.

### receipts : une ligne par écriture acceptée

La clé primaire composée est (actor_id, key). fingerprint représente l’opération et ses arguments normalisés. request_id identifie la demande et status mémorise l’état lors de l’opération. Plusieurs reçus peuvent viser la même demande. Le lien avec requests.id est logique dans le schéma SQL.

### Cycle et opérations permises

NEW : la demande vient d’être créée. Affecter un agent donne ASSIGNED. Une réaffectation autorisée à un autre agent peut conserver cet état.

ASSIGNED : l’agent affecté ou un superviseur démarre le traitement. IN_PROGRESS : la résolution devient possible. RESOLVED : un superviseur peut fermer. CLOSED : la demande est consultable et les nouvelles modifications sont refusées.

### Exemple de lecture après un rejeu

Une demande créée puis fermée apparaît CLOSED dans get. Le rejeu autorisé de la création retourne son reçu initial avec NEW et replayed=true. Les deux résultats répondent à deux questions différentes : l’état actuel et le résultat de la commande passée.

[Ports](../portal/ports.py) · [SQLite](../portal/sqlite.py) · [PostgreSQL](../portal/postgres.py) · [Schéma SQL](../sql/archive.sql)

## Relations entre les données

```mermaid
erDiagram
    REQUESTS ||--o{ RECEIPTS : "identifie la demande traitée"
    REQUESTS {
        text id PK
        text owner
        text status
        text body
    }
    RECEIPTS {
        text actor_id PK
        text key PK
        text fingerprint
        text request_id
        text status
    }
```

Le couple `actor_id` et `key` constitue une seule clé primaire composée. Le SQL ne déclare pas de contrainte de clé étrangère sur `request_id`.
