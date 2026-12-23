# Premier raccord de runtime à traiter — ville, foyer et agenda

Statut : reconnaissance de code et critères de travail, pas raccord réalisé.
Révision lue : `1ca9de4fce2f3517d44e7e5e545f4776da7e8e09`.

## Points effectivement lus

`worldfit/town_life.py`, lignes 1–140, blob `89760e21da357bbbfabb0bd5b38e2590bfb2b054` : `TownWorld(SocialWorld)` utilise les personnes et comptes du noyau ; les foyers, bâtiments, entreprises, propriétés, demandes de soin, commandes, messages et rendez-vous se trouvent notamment sous `environment['town']`. Leur présence ne prouve pas ici l'exécution de tous leurs traitements. La ville n'est pas à reconstruire sous forme d'un deuxième catalogue d'entités.

`worldfit/shared_agenda.py`, lignes 1–140, blob `3a7c2e3e07e1279d0fac5da8752bce69b90b2f71` : `_context` restaure un snapshot avec `world_type=SocialWorld` par défaut. Les réservations contrôlent les créneaux, la présence de personnes vivantes, les consentements, la capacité et les comptes. Un simple branchement de deux pointeurs ne qualifie pas le traitement d'un snapshot `TownWorld` par ces routines.

`docs/integration/produit-v1/selection.md` : la composition du foyer dans la ville et le temps horaire/annuel avaient été différés. Ce report historique n'est pas une exclusion définitive du présent chantier.

## Travail de W2

Examiner tous les chemins de restauration/avancement, y compris les sous-classes planifiées, avant de choisir entre adaptation du producteur et extraction d'une interface de runtime. Ne pas imposer maintenant un remplacement général de l'héritage.

Associer la prise de contrôle à une personne déjà présente dans le monde urbain, sans générer un foyer séparé ou copier les soldes. Conserver les établissements, lieux, relations, comptes, biens, activités en attente et champs d'extension de la source. Une restauration doit préserver le type et la version du monde.

Rapprocher agenda partagé, heures de travail, trajets et rendez-vous urbains : établir lesquels sont des intentions, lesquels réservent réellement une capacité, lesquels produisent les effets. Ne pas faire passer l'intégration en désactivant l'une de ces familles. Un conflit peut justifier une nouvelle règle de priorité ou d'interruption suivant la procédure de révision du plan.

## Acceptation requise avant promotion

Un état urbain initial réel est conservé comme préfixe. Une personne peut être inspectée puis contrôlée ; les autres évoluent de manière autonome. Une réservation et une activité réelle partagent participants, lieu, horloge, ressources et occurrence. Un trajet ou travail concurrent reçoit le traitement prévu, sans double occupation ni mutation silencieuse. Les débits/crédits proviennent des mêmes comptes. Une reprise conserve les champs urbains, relations et engagements. Les refus protocolaires sont distingués des tentatives dans le monde et de leurs conséquences.

Les tests doivent examiner les effets pendant plusieurs étapes et après reprise, pas seulement la présence de clés dans le snapshot. Un succès sur ce raccord ne clôture ni les autres domaines, ni les couches hautes, ni la jouabilité.
