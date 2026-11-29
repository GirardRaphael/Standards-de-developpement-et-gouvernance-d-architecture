# Fiche de conception

[Parcours de correction](../README.md) · [Version PDF](../Remise-Secrets-Fictifs/01-Conception.pdf)

## Le besoin et les utilisateurs

### Portail de demandes de service

Un employé demande la révision d’un dossier d’archives fictif. Il doit pouvoir retrouver sa demande, savoir qui la traite et suivre son état jusqu’à la fermeture. Le dossier public sert de point de départ au scénario. L’objet suivi par le portail est la demande de service.

### Qui peut faire quoi ?

Viewer (employé) crée une demande, consulte ses propres demandes et filtre sa liste par état. Le champ owner contient l’identifiant de son compte.

Reviewer (agent) consulte les demandes, s’affecte une demande libre, ajoute une note interne, démarre le traitement et prononce la résolution. Pour modifier une demande déjà affectée, il doit en être l’agent responsable.

Admin et Host admin (superviseurs) consultent toutes les demandes, lisent les notes, supervisent les affectations et ferment les demandes résolues. Les deux comptes ont les mêmes droits sur le traitement des demandes.

### Invariants à démontrer

Le titre et la description doivent contenir du texte après suppression des espaces aux extrémités. Une affectation précède le traitement. Seule une demande résolue peut être fermée. Une demande fermée est en lecture seule.

Le service filtre les notes selon le rôle et l’affectation. Une commande rejouée par le même compte avec la même clé et les mêmes données conserve son effet initial.

## Les frontières de la demande

### Responsabilités et dépendances

Le module des demandes est propriétaire des règles, de la représentation persistée et des reçus. Le propriétaire fonctionnel d’une demande est l’employé ou le compte qui l’a créée. L’interface consulte le module via son contrat public.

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

### Lecture du diagramme

Flask authentifie le jeton et construit un Actor. Service vérifie les droits sur la demande ciblée. Request applique la transition. Service utilise les protocoles Storage (transaction) et RequestRepository (lecture, écriture et reçu). La composition de production se trouve dans app.py.

Les adaptateurs SQLite et PostgreSQL réalisent les mêmes ports. Les imports du domaine et du service sont indépendants de Flask et des clients SQL. En cas d’échec du stockage, l’adaptateur signale INDISPONIBLE et Flask le traduit en HTTP 503.

## Contrats, reprise et arbitrages

### Deux opérations du parcours

Créer. POST /api/requests reçoit operation=create, record, text et key. Le serveur valide le dossier, dérive le titre et affecte le propriétaire authentifié. La réponse contient request_id, status=NEW et replayed=false.

Changer l’état. Le même point d’entrée reçoit operation=status, request_id, status et key. Un agent affecté peut passer de ASSIGNED à IN_PROGRESS. La fermeture exige un superviseur et l’état RESOLVED. La réponse contient l’identifiant, l’état obtenu et l’indicateur de rejeu.

### Autorisation et confidentialité

Le navigateur propose trois niveaux de lecture pour six fiches pédagogiques livrées avec la page. Les jetons privés du portail identifient quatre comptes côté serveur. L’API choisit le rôle à partir du jeton et filtre les notes avant de renvoyer le JSON.

### Reprise d’une écriture

Dans la même transaction, le service vérifie le reçu du couple (compte, clé), applique la règle, sauvegarde la demande et insère le reçu. Une réponse réseau perdue permet une nouvelle tentative avec la clé initiale. Des données différentes sous une clé déjà utilisée donnent un conflit. Les droits sur la ressource sont revérifiés avant le rejeu d’une modification.

### Risques à faire approuver par l’enseignant

Le thème utilise uniquement des dossiers inventés. Les jetons correspondent à quatre comptes partagés pour la classe. Le niveau de confidentialité des fiches est une simulation visuelle. Les écritures PostgreSQL sont sérialisées sur la table et les reçus sont conservés sans durée de rétention définie. Ces choix conviennent au volume de la démonstration. L’approbation pédagogique reste à confirmer.

[Domaine](../portal/domain.py) · [Cas d’utilisation](../portal/service.py) · [Contrats](contrats.md)
