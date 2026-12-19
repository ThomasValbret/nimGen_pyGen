# Corrections de campagne P08 v2

Le premier protocole était scellé avant exécution. Le run-01 a exposé une erreur d'oracle dans la comparaison de la garde. Son coût inscrit était de 30, tandis que le compte évoluait de 205 sur le tick complet, qui incluait aussi les obligations courantes de SocialWorld. Le contre-exemple et le reçu non qualifié restent publiés comme preuve du premier essai. Le deuxième run utilise un bras d’inaction depuis le même état, au même tick, et exige que la différence de comptes rejoigne le coût réellement engagé. Les autres paramètres d’expérience restent gelés.

Le comparateur Python du microbanc natif est aligné sur l’application de patch en place de Nim, en copiant une fois l’état initial et en copiant les valeurs écrites. Vérifier la même projection et le même état canonique. Le premier microbanc est conservé comme variante antérieure, sans attribuer un gain à la seule langue.

La validation du paquet du run-02 a détecté une erreur de restitution dans le reçu P07. Le contrôle causal comparait déjà les bons snapshots et réussissait. Dans le résumé, la variable réutilisée par le dernier microbenchmark de garde remplaçait néanmoins l’empreinte de l’enquête restaurée. Le run-03 conserve séparément l’état restauré de l’enquête, puis refait la campagne et vérifie l’égalité depuis le dossier.

Une livraison P06 v2 est parue pendant P08. Son handoff P08 demande de mesurer le checkpoint F/H et de consommer le contre-exemple aux marges. La recette run-03 enregistre le paquet F/H effectivement admis, rejoue les contrôles du propriétaire et vérifie sa reprise SQLite sur trois répétitions par enveloppe. Les contrastes de marges, d’ancrage, de clés et d’epoch sont repris sous leur preuve. Aucun seuil R2 n’est étendu.
