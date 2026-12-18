# Chronique sociale exécutée

Graine : `foyer-a`. Durée : 30 jours de simulation horaire.

Les horaires, profils et paramètres sont des conventions de scénario. Les événements ci-dessous proviennent de l'exécution ; la vue complète inclut des faits inconnus de certains personnages.

## Résumé mécanique

```json
{
  "tick": 720,
  "days": 30,
  "alive": 6,
  "romances": [],
  "separated": [],
  "knowledge_counts": {
    "person-0000": 0,
    "person-0001": 0,
    "person-0002": 0,
    "person-0003": 0,
    "person-0004": 0,
    "person-0005": 0
  },
  "attendance_hours": {
    "person-0000": 176,
    "person-0001": 198,
    "person-0002": 160,
    "person-0003": 198,
    "person-0004": 198,
    "person-0005": 198
  },
  "missed_work_hours": {
    "person-0000": 0,
    "person-0001": 0,
    "person-0002": 0,
    "person-0003": 0,
    "person-0004": 0,
    "person-0005": 0
  },
  "care_deficit_hours": {
    "person-0000": 0,
    "person-0001": 0,
    "person-0002": 0,
    "person-0003": 0,
    "person-0004": 0,
    "person-0005": 0
  },
  "accounts": {
    "institution": 1994382,
    "person-0000": 176,
    "person-0001": 16008,
    "person-0002": 192,
    "person-0003": 2042,
    "person-0004": 0,
    "person-0005": 0
  },
  "event_counts": {
    "social_arrival": 260,
    "social_consent_changed": 1,
    "social_departure": 260,
    "social_employment_started": 1,
    "social_interest": 2,
    "social_meal": 518,
    "social_provisions_arrived": 178,
    "social_shared_task": 124
  },
  "conservation": {
    "energy_kj": {
      "initial": 4115200,
      "current": 3107985,
      "external": 0,
      "sink": 1007215,
      "residual": 0
    },
    "medicine_doses": {
      "initial": 80,
      "current": 80,
      "external": 0,
      "sink": 0,
      "residual": 0
    },
    "money_tokens": {
      "initial": 2012800,
      "current": 2012800,
      "external": 0,
      "sink": 0,
      "residual": 0
    },
    "water_ml": {
      "initial": 1838800,
      "current": 1425548,
      "external": 0,
      "sink": 413252,
      "residual": 0
    },
    "debt": {
      "residual": 0,
      "open_principal": 0
    },
    "ok": true
  },
  "physical_mode": "existing_physiology_with_scheduled_provision_and_meals",
  "status": "APPROXIMATE_SOCIAL_GAME_FIXTURE"
}
```

## Événements de la vue auteur

| Jour / heure | Acteur | Événement |
|---|---|---|
| J1, 00 h | A | A refuse une relation intime avec F. |
| J1, 01 h | F | Les provisions de F arrivent après transport. |
| J1, 01 h | H | Les provisions de H arrivent après transport. |
| J1, 01 h | A | Les provisions de A arrivent après transport. |
| J1, 01 h | C | Les provisions de C arrivent après transport. |
| J1, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J1, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J1, 07 h | H | H quitte family_home à 7 h. |
| J1, 07 h | F | F prend son repas à family_home. |
| J1, 07 h | A | A prend son repas à flat_a. |
| J1, 07 h | C | C prend son repas à flat_c. |
| J1, 07 h | E1 | E1 prend son repas à family_home. |
| J1, 07 h | E2 | E2 prend son repas à family_home. |
| J1, 08 h | H | H arrive à administration à 8 h. |
| J1, 08 h | F | F quitte family_home à 8 h. |
| J1, 08 h | C | C quitte flat_c à 8 h. |
| J1, 08 h | E1 | E1 quitte family_home à 8 h. |
| J1, 08 h | E2 | E2 quitte family_home à 8 h. |
| J1, 09 h | F | F arrive à studio à 9 h. |
| J1, 09 h | C | C arrive à studio à 9 h. |
| J1, 09 h | E1 | E1 arrive à school à 9 h. |
| J1, 09 h | E2 | E2 arrive à school à 9 h. |
| J1, 10 h | F | F et C travaillent ensemble à studio. |
| J1, 12 h | F | F prend son repas à studio. |
| J1, 12 h | H | H prend son repas à administration. |
| J1, 12 h | A | A prend son repas à flat_a. |
| J1, 12 h | C | C prend son repas à studio. |
| J1, 12 h | E1 | E1 prend son repas à school. |
| J1, 12 h | E2 | E2 prend son repas à school. |
| J1, 14 h | F | F et C travaillent ensemble à studio. |
| J1, 17 h | F | F quitte studio à 17 h. |
| J1, 17 h | H | H quitte administration à 17 h. |
| J1, 18 h | F | F arrive à family_home à 18 h. |
| J1, 18 h | H | H arrive à family_home à 18 h. |
| J1, 18 h | C | C quitte studio à 18 h. |
| J1, 18 h | E1 | E1 quitte school à 18 h. |
| J1, 18 h | E2 | E2 quitte school à 18 h. |
| J1, 19 h | C | C arrive à flat_c à 19 h. |
| J1, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J1, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J1, 19 h | F | F prend son repas à family_home. |
| J1, 19 h | H | H prend son repas à family_home. |
| J1, 19 h | A | A prend son repas à flat_a. |
| J1, 19 h | C | C prend son repas à flat_c. |
| J1, 19 h | E1 | E1 prend son repas à family_home. |
| J1, 19 h | E2 | E2 prend son repas à family_home. |
| J2, 01 h | F | Les provisions de F arrivent après transport. |
| J2, 01 h | H | Les provisions de H arrivent après transport. |
| J2, 01 h | A | Les provisions de A arrivent après transport. |
| J2, 01 h | C | Les provisions de C arrivent après transport. |
| J2, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J2, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J2, 07 h | H | H quitte family_home à 7 h. |
| J2, 07 h | F | F prend son repas à family_home. |
| J2, 07 h | A | A prend son repas à flat_a. |
| J2, 07 h | C | C prend son repas à flat_c. |
| J2, 07 h | E1 | E1 prend son repas à family_home. |
| J2, 07 h | E2 | E2 prend son repas à family_home. |
| J2, 08 h | H | H arrive à administration à 8 h. |
| J2, 08 h | F | F quitte family_home à 8 h. |
| J2, 08 h | C | C quitte flat_c à 8 h. |
| J2, 08 h | E1 | E1 quitte family_home à 8 h. |
| J2, 08 h | E2 | E2 quitte family_home à 8 h. |
| J2, 09 h | F | F arrive à studio à 9 h. |
| J2, 09 h | C | C arrive à studio à 9 h. |
| J2, 09 h | E1 | E1 arrive à school à 9 h. |
| J2, 09 h | E2 | E2 arrive à school à 9 h. |
| J2, 10 h | F | F et C travaillent ensemble à studio. |
| J2, 12 h | F | F prend son repas à studio. |
| J2, 12 h | H | H prend son repas à administration. |
| J2, 12 h | A | A prend son repas à flat_a. |
| J2, 12 h | C | C prend son repas à studio. |
| J2, 12 h | E1 | E1 prend son repas à school. |
| J2, 12 h | E2 | E2 prend son repas à school. |
| J2, 14 h | F | F et C travaillent ensemble à studio. |
| J2, 17 h | F | F quitte studio à 17 h. |
| J2, 17 h | H | H quitte administration à 17 h. |
| J2, 18 h | F | F arrive à family_home à 18 h. |
| J2, 18 h | H | H arrive à family_home à 18 h. |
| J2, 18 h | C | C quitte studio à 18 h. |
| J2, 18 h | E1 | E1 quitte school à 18 h. |
| J2, 18 h | E2 | E2 quitte school à 18 h. |
| J2, 19 h | C | C arrive à flat_c à 19 h. |
| J2, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J2, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J2, 19 h | F | F prend son repas à family_home. |
| J2, 19 h | H | H prend son repas à family_home. |
| J2, 19 h | A | A prend son repas à flat_a. |
| J2, 19 h | C | C prend son repas à flat_c. |
| J2, 19 h | E1 | E1 prend son repas à family_home. |
| J2, 19 h | E2 | E2 prend son repas à family_home. |
| J3, 00 h | A | La candidature de A à studio est acceptée. |
| J3, 01 h | F | Les provisions de F arrivent après transport. |
| J3, 01 h | H | Les provisions de H arrivent après transport. |
| J3, 01 h | A | Les provisions de A arrivent après transport. |
| J3, 01 h | C | Les provisions de C arrivent après transport. |
| J3, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J3, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J3, 07 h | H | H quitte family_home à 7 h. |
| J3, 07 h | F | F prend son repas à family_home. |
| J3, 07 h | A | A prend son repas à flat_a. |
| J3, 07 h | C | C prend son repas à flat_c. |
| J3, 07 h | E1 | E1 prend son repas à family_home. |
| J3, 07 h | E2 | E2 prend son repas à family_home. |
| J3, 08 h | H | H arrive à administration à 8 h. |
| J3, 08 h | F | F quitte family_home à 8 h. |
| J3, 08 h | A | A quitte flat_a à 8 h. |
| J3, 08 h | C | C quitte flat_c à 8 h. |
| J3, 08 h | E1 | E1 quitte family_home à 8 h. |
| J3, 08 h | E2 | E2 quitte family_home à 8 h. |
| J3, 09 h | F | F arrive à studio à 9 h. |
| J3, 09 h | A | A arrive à studio à 9 h. |
| J3, 09 h | C | C arrive à studio à 9 h. |
| J3, 09 h | E1 | E1 arrive à school à 9 h. |
| J3, 09 h | E2 | E2 arrive à school à 9 h. |
| J3, 10 h | F | F et A travaillent ensemble à studio. |
| J3, 10 h | F | F et C travaillent ensemble à studio. |
| J3, 10 h | A | A et C travaillent ensemble à studio. |
| J3, 12 h | F | F prend son repas à studio. |
| J3, 12 h | H | H prend son repas à administration. |
| J3, 12 h | A | A prend son repas à studio. |
| J3, 12 h | C | C prend son repas à studio. |
| J3, 12 h | E1 | E1 prend son repas à school. |
| J3, 12 h | E2 | E2 prend son repas à school. |
| J3, 14 h | F | F et A travaillent ensemble à studio. |
| J3, 14 h | F | F et C travaillent ensemble à studio. |
| J3, 14 h | A | A et C travaillent ensemble à studio. |
| J3, 17 h | F | F quitte studio à 17 h. |
| J3, 17 h | H | H quitte administration à 17 h. |
| J3, 17 h | A | A quitte studio à 17 h. |
| J3, 18 h | F | F arrive à family_home à 18 h. |
| J3, 18 h | H | H arrive à family_home à 18 h. |
| J3, 18 h | A | A arrive à flat_a à 18 h. |
| J3, 18 h | C | C quitte studio à 18 h. |
| J3, 18 h | E1 | E1 quitte school à 18 h. |
| J3, 18 h | E2 | E2 quitte school à 18 h. |
| J3, 19 h | C | C arrive à flat_c à 19 h. |
| J3, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J3, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J3, 19 h | F | F prend son repas à family_home. |
| J3, 19 h | H | H prend son repas à family_home. |
| J3, 19 h | A | A prend son repas à flat_a. |
| J3, 19 h | C | C prend son repas à flat_c. |
| J3, 19 h | E1 | E1 prend son repas à family_home. |
| J3, 19 h | E2 | E2 prend son repas à family_home. |
| J4, 01 h | F | Les provisions de F arrivent après transport. |
| J4, 01 h | H | Les provisions de H arrivent après transport. |
| J4, 01 h | A | Les provisions de A arrivent après transport. |
| J4, 01 h | C | Les provisions de C arrivent après transport. |
| J4, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J4, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J4, 07 h | H | H quitte family_home à 7 h. |
| J4, 07 h | F | F prend son repas à family_home. |
| J4, 07 h | A | A prend son repas à flat_a. |
| J4, 07 h | C | C prend son repas à flat_c. |
| J4, 07 h | E1 | E1 prend son repas à family_home. |
| J4, 07 h | E2 | E2 prend son repas à family_home. |
| J4, 08 h | H | H arrive à administration à 8 h. |
| J4, 08 h | F | F quitte family_home à 8 h. |
| J4, 08 h | A | A quitte flat_a à 8 h. |
| J4, 08 h | C | C quitte flat_c à 8 h. |
| J4, 08 h | E1 | E1 quitte family_home à 8 h. |
| J4, 08 h | E2 | E2 quitte family_home à 8 h. |
| J4, 09 h | F | F arrive à studio à 9 h. |
| J4, 09 h | A | A arrive à studio à 9 h. |
| J4, 09 h | C | C arrive à studio à 9 h. |
| J4, 09 h | E1 | E1 arrive à school à 9 h. |
| J4, 09 h | E2 | E2 arrive à school à 9 h. |
| J4, 10 h | F | F et A travaillent ensemble à studio. |
| J4, 10 h | F | F et C travaillent ensemble à studio. |
| J4, 10 h | A | A et C travaillent ensemble à studio. |
| J4, 12 h | F | F prend son repas à studio. |
| J4, 12 h | H | H prend son repas à administration. |
| J4, 12 h | A | A prend son repas à studio. |
| J4, 12 h | C | C prend son repas à studio. |
| J4, 12 h | E1 | E1 prend son repas à school. |
| J4, 12 h | E2 | E2 prend son repas à school. |
| J4, 14 h | F | F et A travaillent ensemble à studio. |
| J4, 14 h | F | F et C travaillent ensemble à studio. |
| J4, 14 h | A | A et C travaillent ensemble à studio. |
| J4, 17 h | F | F quitte studio à 17 h. |
| J4, 17 h | H | H quitte administration à 17 h. |
| J4, 17 h | A | A quitte studio à 17 h. |
| J4, 18 h | F | F arrive à family_home à 18 h. |
| J4, 18 h | H | H arrive à family_home à 18 h. |
| J4, 18 h | A | A arrive à flat_a à 18 h. |
| J4, 18 h | C | C quitte studio à 18 h. |
| J4, 18 h | E1 | E1 quitte school à 18 h. |
| J4, 18 h | E2 | E2 quitte school à 18 h. |
| J4, 19 h | C | C arrive à flat_c à 19 h. |
| J4, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J4, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J4, 19 h | F | F prend son repas à family_home. |
| J4, 19 h | H | H prend son repas à family_home. |
| J4, 19 h | A | A prend son repas à flat_a. |
| J4, 19 h | C | C prend son repas à flat_c. |
| J4, 19 h | E1 | E1 prend son repas à family_home. |
| J4, 19 h | E2 | E2 prend son repas à family_home. |
| J5, 01 h | F | Les provisions de F arrivent après transport. |
| J5, 01 h | H | Les provisions de H arrivent après transport. |
| J5, 01 h | A | Les provisions de A arrivent après transport. |
| J5, 01 h | C | Les provisions de C arrivent après transport. |
| J5, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J5, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J5, 07 h | H | H quitte family_home à 7 h. |
| J5, 07 h | F | F prend son repas à family_home. |
| J5, 07 h | A | A prend son repas à flat_a. |
| J5, 07 h | C | C prend son repas à flat_c. |
| J5, 07 h | E1 | E1 prend son repas à family_home. |
| J5, 07 h | E2 | E2 prend son repas à family_home. |
| J5, 08 h | H | H arrive à administration à 8 h. |
| J5, 08 h | F | F quitte family_home à 8 h. |
| J5, 08 h | A | A quitte flat_a à 8 h. |
| J5, 08 h | C | C quitte flat_c à 8 h. |
| J5, 08 h | E1 | E1 quitte family_home à 8 h. |
| J5, 08 h | E2 | E2 quitte family_home à 8 h. |
| J5, 09 h | F | F arrive à studio à 9 h. |
| J5, 09 h | A | A arrive à studio à 9 h. |
| J5, 09 h | C | C arrive à studio à 9 h. |
| J5, 09 h | E1 | E1 arrive à school à 9 h. |
| J5, 09 h | E2 | E2 arrive à school à 9 h. |
| J5, 10 h | F | F et A travaillent ensemble à studio. |
| J5, 10 h | F | F et C travaillent ensemble à studio. |
| J5, 10 h | A | A et C travaillent ensemble à studio. |
| J5, 12 h | F | F prend son repas à studio. |
| J5, 12 h | H | H prend son repas à administration. |
| J5, 12 h | A | A prend son repas à studio. |
| J5, 12 h | C | C prend son repas à studio. |
| J5, 12 h | E1 | E1 prend son repas à school. |
| J5, 12 h | E2 | E2 prend son repas à school. |
| J5, 14 h | F | F et A travaillent ensemble à studio. |
| J5, 14 h | F | F souhaite mieux connaître A. |
| J5, 14 h | A | A souhaite mieux connaître F. |
| J5, 14 h | F | F et C travaillent ensemble à studio. |
| J5, 14 h | A | A et C travaillent ensemble à studio. |
| J5, 17 h | F | F quitte studio à 17 h. |
| J5, 17 h | H | H quitte administration à 17 h. |
| J5, 17 h | A | A quitte studio à 17 h. |
| J5, 18 h | F | F arrive à family_home à 18 h. |
| J5, 18 h | H | H arrive à family_home à 18 h. |
| J5, 18 h | A | A arrive à flat_a à 18 h. |
| J5, 18 h | C | C quitte studio à 18 h. |
| J5, 18 h | E1 | E1 quitte school à 18 h. |
| J5, 18 h | E2 | E2 quitte school à 18 h. |
| J5, 19 h | C | C arrive à flat_c à 19 h. |
| J5, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J5, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J5, 19 h | F | F prend son repas à family_home. |
| J5, 19 h | H | H prend son repas à family_home. |
| J5, 19 h | A | A prend son repas à flat_a. |
| J5, 19 h | C | C prend son repas à flat_c. |
| J5, 19 h | E1 | E1 prend son repas à family_home. |
| J5, 19 h | E2 | E2 prend son repas à family_home. |
| J6, 01 h | F | Les provisions de F arrivent après transport. |
| J6, 01 h | H | Les provisions de H arrivent après transport. |
| J6, 01 h | A | Les provisions de A arrivent après transport. |
| J6, 01 h | C | Les provisions de C arrivent après transport. |
| J6, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J6, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J6, 07 h | F | F prend son repas à family_home. |
| J6, 07 h | H | H prend son repas à family_home. |
| J6, 07 h | A | A prend son repas à flat_a. |
| J6, 07 h | C | C prend son repas à flat_c. |
| J6, 07 h | E1 | E1 prend son repas à family_home. |
| J6, 07 h | E2 | E2 prend son repas à family_home. |
| J6, 12 h | F | F prend son repas à family_home. |
| J6, 12 h | H | H prend son repas à family_home. |
| J6, 12 h | A | A prend son repas à flat_a. |
| J6, 12 h | C | C prend son repas à flat_c. |
| J6, 12 h | E1 | E1 prend son repas à family_home. |
| J6, 12 h | E2 | E2 prend son repas à family_home. |
| J6, 19 h | F | F prend son repas à family_home. |
| J6, 19 h | H | H prend son repas à family_home. |
| J6, 19 h | A | A prend son repas à flat_a. |
| J6, 19 h | C | C prend son repas à flat_c. |
| J6, 19 h | E1 | E1 prend son repas à family_home. |
| J6, 19 h | E2 | E2 prend son repas à family_home. |
| J7, 01 h | F | Les provisions de F arrivent après transport. |
| J7, 01 h | H | Les provisions de H arrivent après transport. |
| J7, 01 h | A | Les provisions de A arrivent après transport. |
| J7, 01 h | C | Les provisions de C arrivent après transport. |
| J7, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J7, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J7, 07 h | F | F prend son repas à family_home. |
| J7, 07 h | H | H prend son repas à family_home. |
| J7, 07 h | A | A prend son repas à flat_a. |
| J7, 07 h | C | C prend son repas à flat_c. |
| J7, 07 h | E1 | E1 prend son repas à family_home. |
| J7, 07 h | E2 | E2 prend son repas à family_home. |
| J7, 12 h | F | F prend son repas à family_home. |
| J7, 12 h | H | H prend son repas à family_home. |
| J7, 12 h | A | A prend son repas à flat_a. |
| J7, 12 h | C | C prend son repas à flat_c. |
| J7, 12 h | E1 | E1 prend son repas à family_home. |
| J7, 12 h | E2 | E2 prend son repas à family_home. |
| J7, 19 h | F | F prend son repas à family_home. |
| J7, 19 h | H | H prend son repas à family_home. |
| J7, 19 h | A | A prend son repas à flat_a. |
| J7, 19 h | C | C prend son repas à flat_c. |
| J7, 19 h | E1 | E1 prend son repas à family_home. |
| J7, 19 h | E2 | E2 prend son repas à family_home. |
| J8, 01 h | F | Les provisions de F arrivent après transport. |
| J8, 01 h | H | Les provisions de H arrivent après transport. |
| J8, 01 h | A | Les provisions de A arrivent après transport. |
| J8, 01 h | C | Les provisions de C arrivent après transport. |
| J8, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J8, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J8, 07 h | H | H quitte family_home à 7 h. |
| J8, 07 h | F | F prend son repas à family_home. |
| J8, 07 h | A | A prend son repas à flat_a. |
| J8, 07 h | C | C prend son repas à flat_c. |
| J8, 07 h | E1 | E1 prend son repas à family_home. |
| J8, 07 h | E2 | E2 prend son repas à family_home. |
| J8, 08 h | H | H arrive à administration à 8 h. |
| J8, 08 h | F | F quitte family_home à 8 h. |
| J8, 08 h | A | A quitte flat_a à 8 h. |
| J8, 08 h | C | C quitte flat_c à 8 h. |
| J8, 08 h | E1 | E1 quitte family_home à 8 h. |
| J8, 08 h | E2 | E2 quitte family_home à 8 h. |
| J8, 09 h | F | F arrive à studio à 9 h. |
| J8, 09 h | A | A arrive à studio à 9 h. |
| J8, 09 h | C | C arrive à studio à 9 h. |
| J8, 09 h | E1 | E1 arrive à school à 9 h. |
| J8, 09 h | E2 | E2 arrive à school à 9 h. |
| J8, 10 h | F | F et A travaillent ensemble à studio. |
| J8, 10 h | F | F et C travaillent ensemble à studio. |
| J8, 10 h | A | A et C travaillent ensemble à studio. |
| J8, 12 h | F | F prend son repas à studio. |
| J8, 12 h | H | H prend son repas à administration. |
| J8, 12 h | A | A prend son repas à studio. |
| J8, 12 h | C | C prend son repas à studio. |
| J8, 12 h | E1 | E1 prend son repas à school. |
| J8, 12 h | E2 | E2 prend son repas à school. |
| J8, 14 h | F | F et A travaillent ensemble à studio. |
| J8, 14 h | F | F et C travaillent ensemble à studio. |
| J8, 14 h | A | A et C travaillent ensemble à studio. |
| J8, 17 h | F | F quitte studio à 17 h. |
| J8, 17 h | H | H quitte administration à 17 h. |
| J8, 17 h | A | A quitte studio à 17 h. |
| J8, 18 h | F | F arrive à family_home à 18 h. |
| J8, 18 h | H | H arrive à family_home à 18 h. |
| J8, 18 h | A | A arrive à flat_a à 18 h. |
| J8, 18 h | C | C quitte studio à 18 h. |
| J8, 18 h | E1 | E1 quitte school à 18 h. |
| J8, 18 h | E2 | E2 quitte school à 18 h. |
| J8, 19 h | C | C arrive à flat_c à 19 h. |
| J8, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J8, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J8, 19 h | F | F prend son repas à family_home. |
| J8, 19 h | H | H prend son repas à family_home. |
| J8, 19 h | A | A prend son repas à flat_a. |
| J8, 19 h | C | C prend son repas à flat_c. |
| J8, 19 h | E1 | E1 prend son repas à family_home. |
| J8, 19 h | E2 | E2 prend son repas à family_home. |
| J9, 01 h | F | Les provisions de F arrivent après transport. |
| J9, 01 h | H | Les provisions de H arrivent après transport. |
| J9, 01 h | A | Les provisions de A arrivent après transport. |
| J9, 01 h | C | Les provisions de C arrivent après transport. |
| J9, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J9, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J9, 07 h | H | H quitte family_home à 7 h. |
| J9, 07 h | F | F prend son repas à family_home. |
| J9, 07 h | A | A prend son repas à flat_a. |
| J9, 07 h | C | C prend son repas à flat_c. |
| J9, 07 h | E1 | E1 prend son repas à family_home. |
| J9, 07 h | E2 | E2 prend son repas à family_home. |
| J9, 08 h | H | H arrive à administration à 8 h. |
| J9, 08 h | F | F quitte family_home à 8 h. |
| J9, 08 h | A | A quitte flat_a à 8 h. |
| J9, 08 h | C | C quitte flat_c à 8 h. |
| J9, 08 h | E1 | E1 quitte family_home à 8 h. |
| J9, 08 h | E2 | E2 quitte family_home à 8 h. |
| J9, 09 h | F | F arrive à studio à 9 h. |
| J9, 09 h | A | A arrive à studio à 9 h. |
| J9, 09 h | C | C arrive à studio à 9 h. |
| J9, 09 h | E1 | E1 arrive à school à 9 h. |
| J9, 09 h | E2 | E2 arrive à school à 9 h. |
| J9, 10 h | F | F et A travaillent ensemble à studio. |
| J9, 10 h | F | F et C travaillent ensemble à studio. |
| J9, 10 h | A | A et C travaillent ensemble à studio. |
| J9, 12 h | F | F prend son repas à studio. |
| J9, 12 h | H | H prend son repas à administration. |
| J9, 12 h | A | A prend son repas à studio. |
| J9, 12 h | C | C prend son repas à studio. |
| J9, 12 h | E1 | E1 prend son repas à school. |
| J9, 12 h | E2 | E2 prend son repas à school. |
| J9, 14 h | F | F et A travaillent ensemble à studio. |
| J9, 14 h | F | F et C travaillent ensemble à studio. |
| J9, 14 h | A | A et C travaillent ensemble à studio. |
| J9, 17 h | F | F quitte studio à 17 h. |
| J9, 17 h | H | H quitte administration à 17 h. |
| J9, 17 h | A | A quitte studio à 17 h. |
| J9, 18 h | F | F arrive à family_home à 18 h. |
| J9, 18 h | H | H arrive à family_home à 18 h. |
| J9, 18 h | A | A arrive à flat_a à 18 h. |
| J9, 18 h | C | C quitte studio à 18 h. |
| J9, 18 h | E1 | E1 quitte school à 18 h. |
| J9, 18 h | E2 | E2 quitte school à 18 h. |
| J9, 19 h | C | C arrive à flat_c à 19 h. |
| J9, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J9, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J9, 19 h | F | F prend son repas à family_home. |
| J9, 19 h | H | H prend son repas à family_home. |
| J9, 19 h | A | A prend son repas à flat_a. |
| J9, 19 h | C | C prend son repas à flat_c. |
| J9, 19 h | E1 | E1 prend son repas à family_home. |
| J9, 19 h | E2 | E2 prend son repas à family_home. |
| J10, 01 h | F | Les provisions de F arrivent après transport. |
| J10, 01 h | H | Les provisions de H arrivent après transport. |
| J10, 01 h | A | Les provisions de A arrivent après transport. |
| J10, 01 h | C | Les provisions de C arrivent après transport. |
| J10, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J10, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J10, 07 h | H | H quitte family_home à 7 h. |
| J10, 07 h | F | F prend son repas à family_home. |
| J10, 07 h | A | A prend son repas à flat_a. |
| J10, 07 h | C | C prend son repas à flat_c. |
| J10, 07 h | E1 | E1 prend son repas à family_home. |
| J10, 07 h | E2 | E2 prend son repas à family_home. |
| J10, 08 h | H | H arrive à administration à 8 h. |
| J10, 08 h | F | F quitte family_home à 8 h. |
| J10, 08 h | A | A quitte flat_a à 8 h. |
| J10, 08 h | C | C quitte flat_c à 8 h. |
| J10, 08 h | E1 | E1 quitte family_home à 8 h. |
| J10, 08 h | E2 | E2 quitte family_home à 8 h. |
| J10, 09 h | F | F arrive à studio à 9 h. |
| J10, 09 h | A | A arrive à studio à 9 h. |
| J10, 09 h | C | C arrive à studio à 9 h. |
| J10, 09 h | E1 | E1 arrive à school à 9 h. |
| J10, 09 h | E2 | E2 arrive à school à 9 h. |
| J10, 10 h | F | F et A travaillent ensemble à studio. |
| J10, 10 h | F | F et C travaillent ensemble à studio. |
| J10, 10 h | A | A et C travaillent ensemble à studio. |
| J10, 12 h | F | F prend son repas à studio. |
| J10, 12 h | H | H prend son repas à administration. |
| J10, 12 h | A | A prend son repas à studio. |
| J10, 12 h | C | C prend son repas à studio. |
| J10, 12 h | E1 | E1 prend son repas à school. |
| J10, 12 h | E2 | E2 prend son repas à school. |
| J10, 14 h | F | F et A travaillent ensemble à studio. |
| J10, 14 h | F | F et C travaillent ensemble à studio. |
| J10, 14 h | A | A et C travaillent ensemble à studio. |
| J10, 17 h | F | F quitte studio à 17 h. |
| J10, 17 h | H | H quitte administration à 17 h. |
| J10, 17 h | A | A quitte studio à 17 h. |
| J10, 18 h | F | F arrive à family_home à 18 h. |
| J10, 18 h | H | H arrive à family_home à 18 h. |
| J10, 18 h | A | A arrive à flat_a à 18 h. |
| J10, 18 h | C | C quitte studio à 18 h. |
| J10, 18 h | E1 | E1 quitte school à 18 h. |
| J10, 18 h | E2 | E2 quitte school à 18 h. |
| J10, 19 h | C | C arrive à flat_c à 19 h. |
| J10, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J10, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J10, 19 h | F | F prend son repas à family_home. |
| J10, 19 h | H | H prend son repas à family_home. |
| J10, 19 h | A | A prend son repas à flat_a. |
| J10, 19 h | C | C prend son repas à flat_c. |
| J10, 19 h | E1 | E1 prend son repas à family_home. |
| J10, 19 h | E2 | E2 prend son repas à family_home. |
| J11, 01 h | F | Les provisions de F arrivent après transport. |
| J11, 01 h | H | Les provisions de H arrivent après transport. |
| J11, 01 h | A | Les provisions de A arrivent après transport. |
| J11, 01 h | C | Les provisions de C arrivent après transport. |
| J11, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J11, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J11, 07 h | H | H quitte family_home à 7 h. |
| J11, 07 h | F | F prend son repas à family_home. |
| J11, 07 h | A | A prend son repas à flat_a. |
| J11, 07 h | C | C prend son repas à flat_c. |
| J11, 07 h | E1 | E1 prend son repas à family_home. |
| J11, 07 h | E2 | E2 prend son repas à family_home. |
| J11, 08 h | H | H arrive à administration à 8 h. |
| J11, 08 h | F | F quitte family_home à 8 h. |
| J11, 08 h | A | A quitte flat_a à 8 h. |
| J11, 08 h | C | C quitte flat_c à 8 h. |
| J11, 08 h | E1 | E1 quitte family_home à 8 h. |
| J11, 08 h | E2 | E2 quitte family_home à 8 h. |
| J11, 09 h | F | F arrive à studio à 9 h. |
| J11, 09 h | A | A arrive à studio à 9 h. |
| J11, 09 h | C | C arrive à studio à 9 h. |
| J11, 09 h | E1 | E1 arrive à school à 9 h. |
| J11, 09 h | E2 | E2 arrive à school à 9 h. |
| J11, 10 h | F | F et A travaillent ensemble à studio. |
| J11, 10 h | F | F et C travaillent ensemble à studio. |
| J11, 10 h | A | A et C travaillent ensemble à studio. |
| J11, 12 h | F | F prend son repas à studio. |
| J11, 12 h | H | H prend son repas à administration. |
| J11, 12 h | A | A prend son repas à studio. |
| J11, 12 h | C | C prend son repas à studio. |
| J11, 12 h | E1 | E1 prend son repas à school. |
| J11, 12 h | E2 | E2 prend son repas à school. |
| J11, 14 h | F | F et A travaillent ensemble à studio. |
| J11, 14 h | F | F et C travaillent ensemble à studio. |
| J11, 14 h | A | A et C travaillent ensemble à studio. |
| J11, 17 h | F | F quitte studio à 17 h. |
| J11, 17 h | H | H quitte administration à 17 h. |
| J11, 17 h | A | A quitte studio à 17 h. |
| J11, 18 h | F | F arrive à family_home à 18 h. |
| J11, 18 h | H | H arrive à family_home à 18 h. |
| J11, 18 h | A | A arrive à flat_a à 18 h. |
| J11, 18 h | C | C quitte studio à 18 h. |
| J11, 18 h | E1 | E1 quitte school à 18 h. |
| J11, 18 h | E2 | E2 quitte school à 18 h. |
| J11, 19 h | C | C arrive à flat_c à 19 h. |
| J11, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J11, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J11, 19 h | F | F prend son repas à family_home. |
| J11, 19 h | H | H prend son repas à family_home. |
| J11, 19 h | A | A prend son repas à flat_a. |
| J11, 19 h | C | C prend son repas à flat_c. |
| J11, 19 h | E1 | E1 prend son repas à family_home. |
| J11, 19 h | E2 | E2 prend son repas à family_home. |
| J12, 01 h | F | Les provisions de F arrivent après transport. |
| J12, 01 h | H | Les provisions de H arrivent après transport. |
| J12, 01 h | A | Les provisions de A arrivent après transport. |
| J12, 01 h | C | Les provisions de C arrivent après transport. |
| J12, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J12, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J12, 07 h | H | H quitte family_home à 7 h. |
| J12, 07 h | F | F prend son repas à family_home. |
| J12, 07 h | A | A prend son repas à flat_a. |
| J12, 07 h | C | C prend son repas à flat_c. |
| J12, 07 h | E1 | E1 prend son repas à family_home. |
| J12, 07 h | E2 | E2 prend son repas à family_home. |
| J12, 08 h | H | H arrive à administration à 8 h. |
| J12, 08 h | F | F quitte family_home à 8 h. |
| J12, 08 h | A | A quitte flat_a à 8 h. |
| J12, 08 h | C | C quitte flat_c à 8 h. |
| J12, 08 h | E1 | E1 quitte family_home à 8 h. |
| J12, 08 h | E2 | E2 quitte family_home à 8 h. |
| J12, 09 h | F | F arrive à studio à 9 h. |
| J12, 09 h | A | A arrive à studio à 9 h. |
| J12, 09 h | C | C arrive à studio à 9 h. |
| J12, 09 h | E1 | E1 arrive à school à 9 h. |
| J12, 09 h | E2 | E2 arrive à school à 9 h. |
| J12, 10 h | F | F et A travaillent ensemble à studio. |
| J12, 10 h | F | F et C travaillent ensemble à studio. |
| J12, 10 h | A | A et C travaillent ensemble à studio. |
| J12, 12 h | F | F prend son repas à studio. |
| J12, 12 h | H | H prend son repas à administration. |
| J12, 12 h | A | A prend son repas à studio. |
| J12, 12 h | C | C prend son repas à studio. |
| J12, 12 h | E1 | E1 prend son repas à school. |
| J12, 12 h | E2 | E2 prend son repas à school. |
| J12, 14 h | F | F et A travaillent ensemble à studio. |
| J12, 14 h | F | F et C travaillent ensemble à studio. |
| J12, 14 h | A | A et C travaillent ensemble à studio. |
| J12, 17 h | F | F quitte studio à 17 h. |
| J12, 17 h | H | H quitte administration à 17 h. |
| J12, 17 h | A | A quitte studio à 17 h. |
| J12, 18 h | F | F arrive à family_home à 18 h. |
| J12, 18 h | H | H arrive à family_home à 18 h. |
| J12, 18 h | A | A arrive à flat_a à 18 h. |
| J12, 18 h | C | C quitte studio à 18 h. |
| J12, 18 h | E1 | E1 quitte school à 18 h. |
| J12, 18 h | E2 | E2 quitte school à 18 h. |
| J12, 19 h | C | C arrive à flat_c à 19 h. |
| J12, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J12, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J12, 19 h | F | F prend son repas à family_home. |
| J12, 19 h | H | H prend son repas à family_home. |
| J12, 19 h | A | A prend son repas à flat_a. |
| J12, 19 h | C | C prend son repas à flat_c. |
| J12, 19 h | E1 | E1 prend son repas à family_home. |
| J12, 19 h | E2 | E2 prend son repas à family_home. |
| J13, 01 h | F | Les provisions de F arrivent après transport. |
| J13, 01 h | H | Les provisions de H arrivent après transport. |
| J13, 01 h | A | Les provisions de A arrivent après transport. |
| J13, 01 h | C | Les provisions de C arrivent après transport. |
| J13, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J13, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J13, 07 h | F | F prend son repas à family_home. |
| J13, 07 h | H | H prend son repas à family_home. |
| J13, 07 h | A | A prend son repas à flat_a. |
| J13, 07 h | C | C prend son repas à flat_c. |
| J13, 07 h | E1 | E1 prend son repas à family_home. |
| J13, 07 h | E2 | E2 prend son repas à family_home. |
| J13, 12 h | F | F prend son repas à family_home. |
| J13, 12 h | H | H prend son repas à family_home. |
| J13, 12 h | A | A prend son repas à flat_a. |
| J13, 12 h | C | C prend son repas à flat_c. |
| J13, 12 h | E1 | E1 prend son repas à family_home. |
| J13, 12 h | E2 | E2 prend son repas à family_home. |
| J13, 19 h | F | F prend son repas à family_home. |
| J13, 19 h | H | H prend son repas à family_home. |
| J13, 19 h | A | A prend son repas à flat_a. |
| J13, 19 h | C | C prend son repas à flat_c. |
| J13, 19 h | E1 | E1 prend son repas à family_home. |
| J13, 19 h | E2 | E2 prend son repas à family_home. |
| J14, 01 h | F | Les provisions de F arrivent après transport. |
| J14, 01 h | H | Les provisions de H arrivent après transport. |
| J14, 01 h | A | Les provisions de A arrivent après transport. |
| J14, 01 h | C | Les provisions de C arrivent après transport. |
| J14, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J14, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J14, 07 h | F | F prend son repas à family_home. |
| J14, 07 h | H | H prend son repas à family_home. |
| J14, 07 h | A | A prend son repas à flat_a. |
| J14, 07 h | C | C prend son repas à flat_c. |
| J14, 07 h | E1 | E1 prend son repas à family_home. |
| J14, 07 h | E2 | E2 prend son repas à family_home. |
| J14, 12 h | F | F prend son repas à family_home. |
| J14, 12 h | H | H prend son repas à family_home. |
| J14, 12 h | A | A prend son repas à flat_a. |
| J14, 12 h | C | C prend son repas à flat_c. |
| J14, 12 h | E1 | E1 prend son repas à family_home. |
| J14, 12 h | E2 | E2 prend son repas à family_home. |
| J14, 19 h | F | F prend son repas à family_home. |
| J14, 19 h | H | H prend son repas à family_home. |
| J14, 19 h | A | A prend son repas à flat_a. |
| J14, 19 h | C | C prend son repas à flat_c. |
| J14, 19 h | E1 | E1 prend son repas à family_home. |
| J14, 19 h | E2 | E2 prend son repas à family_home. |
| J15, 01 h | F | Les provisions de F arrivent après transport. |
| J15, 01 h | H | Les provisions de H arrivent après transport. |
| J15, 01 h | A | Les provisions de A arrivent après transport. |
| J15, 01 h | C | Les provisions de C arrivent après transport. |
| J15, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J15, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J15, 07 h | H | H quitte family_home à 7 h. |
| J15, 07 h | F | F prend son repas à family_home. |
| J15, 07 h | A | A prend son repas à flat_a. |
| J15, 07 h | C | C prend son repas à flat_c. |
| J15, 07 h | E1 | E1 prend son repas à family_home. |
| J15, 07 h | E2 | E2 prend son repas à family_home. |
| J15, 08 h | H | H arrive à administration à 8 h. |
| J15, 08 h | F | F quitte family_home à 8 h. |
| J15, 08 h | A | A quitte flat_a à 8 h. |
| J15, 08 h | C | C quitte flat_c à 8 h. |
| J15, 08 h | E1 | E1 quitte family_home à 8 h. |
| J15, 08 h | E2 | E2 quitte family_home à 8 h. |
| J15, 09 h | F | F arrive à studio à 9 h. |
| J15, 09 h | A | A arrive à studio à 9 h. |
| J15, 09 h | C | C arrive à studio à 9 h. |
| J15, 09 h | E1 | E1 arrive à school à 9 h. |
| J15, 09 h | E2 | E2 arrive à school à 9 h. |
| J15, 10 h | F | F et A travaillent ensemble à studio. |
| J15, 10 h | F | F et C travaillent ensemble à studio. |
| J15, 10 h | A | A et C travaillent ensemble à studio. |
| J15, 12 h | F | F prend son repas à studio. |
| J15, 12 h | H | H prend son repas à administration. |
| J15, 12 h | A | A prend son repas à studio. |
| J15, 12 h | C | C prend son repas à studio. |
| J15, 12 h | E1 | E1 prend son repas à school. |
| J15, 12 h | E2 | E2 prend son repas à school. |
| J15, 14 h | F | F et A travaillent ensemble à studio. |
| J15, 14 h | F | F et C travaillent ensemble à studio. |
| J15, 14 h | A | A et C travaillent ensemble à studio. |
| J15, 17 h | F | F quitte studio à 17 h. |
| J15, 17 h | H | H quitte administration à 17 h. |
| J15, 17 h | A | A quitte studio à 17 h. |
| J15, 18 h | F | F arrive à family_home à 18 h. |
| J15, 18 h | H | H arrive à family_home à 18 h. |
| J15, 18 h | A | A arrive à flat_a à 18 h. |
| J15, 18 h | C | C quitte studio à 18 h. |
| J15, 18 h | E1 | E1 quitte school à 18 h. |
| J15, 18 h | E2 | E2 quitte school à 18 h. |
| J15, 19 h | C | C arrive à flat_c à 19 h. |
| J15, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J15, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J15, 19 h | F | F prend son repas à family_home. |
| J15, 19 h | H | H prend son repas à family_home. |
| J15, 19 h | A | A prend son repas à flat_a. |
| J15, 19 h | C | C prend son repas à flat_c. |
| J15, 19 h | E1 | E1 prend son repas à family_home. |
| J15, 19 h | E2 | E2 prend son repas à family_home. |
| J16, 01 h | F | Les provisions de F arrivent après transport. |
| J16, 01 h | H | Les provisions de H arrivent après transport. |
| J16, 01 h | A | Les provisions de A arrivent après transport. |
| J16, 01 h | C | Les provisions de C arrivent après transport. |
| J16, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J16, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J16, 07 h | H | H quitte family_home à 7 h. |
| J16, 07 h | F | F prend son repas à family_home. |
| J16, 07 h | A | A prend son repas à flat_a. |
| J16, 07 h | C | C prend son repas à flat_c. |
| J16, 07 h | E1 | E1 prend son repas à family_home. |
| J16, 07 h | E2 | E2 prend son repas à family_home. |
| J16, 08 h | H | H arrive à administration à 8 h. |
| J16, 08 h | F | F quitte family_home à 8 h. |
| J16, 08 h | A | A quitte flat_a à 8 h. |
| J16, 08 h | C | C quitte flat_c à 8 h. |
| J16, 08 h | E1 | E1 quitte family_home à 8 h. |
| J16, 08 h | E2 | E2 quitte family_home à 8 h. |
| J16, 09 h | F | F arrive à studio à 9 h. |
| J16, 09 h | A | A arrive à studio à 9 h. |
| J16, 09 h | C | C arrive à studio à 9 h. |
| J16, 09 h | E1 | E1 arrive à school à 9 h. |
| J16, 09 h | E2 | E2 arrive à school à 9 h. |
| J16, 10 h | F | F et A travaillent ensemble à studio. |
| J16, 10 h | F | F et C travaillent ensemble à studio. |
| J16, 10 h | A | A et C travaillent ensemble à studio. |
| J16, 12 h | F | F prend son repas à studio. |
| J16, 12 h | H | H prend son repas à administration. |
| J16, 12 h | A | A prend son repas à studio. |
| J16, 12 h | C | C prend son repas à studio. |
| J16, 12 h | E1 | E1 prend son repas à school. |
| J16, 12 h | E2 | E2 prend son repas à school. |
| J16, 14 h | F | F et A travaillent ensemble à studio. |
| J16, 14 h | F | F et C travaillent ensemble à studio. |
| J16, 14 h | A | A et C travaillent ensemble à studio. |
| J16, 17 h | F | F quitte studio à 17 h. |
| J16, 17 h | H | H quitte administration à 17 h. |
| J16, 17 h | A | A quitte studio à 17 h. |
| J16, 18 h | F | F arrive à family_home à 18 h. |
| J16, 18 h | H | H arrive à family_home à 18 h. |
| J16, 18 h | A | A arrive à flat_a à 18 h. |
| J16, 18 h | C | C quitte studio à 18 h. |
| J16, 18 h | E1 | E1 quitte school à 18 h. |
| J16, 18 h | E2 | E2 quitte school à 18 h. |
| J16, 19 h | C | C arrive à flat_c à 19 h. |
| J16, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J16, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J16, 19 h | F | F prend son repas à family_home. |
| J16, 19 h | H | H prend son repas à family_home. |
| J16, 19 h | A | A prend son repas à flat_a. |
| J16, 19 h | C | C prend son repas à flat_c. |
| J16, 19 h | E1 | E1 prend son repas à family_home. |
| J16, 19 h | E2 | E2 prend son repas à family_home. |
| J17, 01 h | F | Les provisions de F arrivent après transport. |
| J17, 01 h | H | Les provisions de H arrivent après transport. |
| J17, 01 h | A | Les provisions de A arrivent après transport. |
| J17, 01 h | C | Les provisions de C arrivent après transport. |
| J17, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J17, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J17, 07 h | H | H quitte family_home à 7 h. |
| J17, 07 h | F | F prend son repas à family_home. |
| J17, 07 h | A | A prend son repas à flat_a. |
| J17, 07 h | C | C prend son repas à flat_c. |
| J17, 07 h | E1 | E1 prend son repas à family_home. |
| J17, 07 h | E2 | E2 prend son repas à family_home. |
| J17, 08 h | H | H arrive à administration à 8 h. |
| J17, 08 h | F | F quitte family_home à 8 h. |
| J17, 08 h | A | A quitte flat_a à 8 h. |
| J17, 08 h | C | C quitte flat_c à 8 h. |
| J17, 08 h | E1 | E1 quitte family_home à 8 h. |
| J17, 08 h | E2 | E2 quitte family_home à 8 h. |
| J17, 09 h | F | F arrive à studio à 9 h. |
| J17, 09 h | A | A arrive à studio à 9 h. |
| J17, 09 h | C | C arrive à studio à 9 h. |
| J17, 09 h | E1 | E1 arrive à school à 9 h. |
| J17, 09 h | E2 | E2 arrive à school à 9 h. |
| J17, 10 h | F | F et A travaillent ensemble à studio. |
| J17, 10 h | F | F et C travaillent ensemble à studio. |
| J17, 10 h | A | A et C travaillent ensemble à studio. |
| J17, 12 h | F | F prend son repas à studio. |
| J17, 12 h | H | H prend son repas à administration. |
| J17, 12 h | A | A prend son repas à studio. |
| J17, 12 h | C | C prend son repas à studio. |
| J17, 12 h | E1 | E1 prend son repas à school. |
| J17, 12 h | E2 | E2 prend son repas à school. |
| J17, 14 h | F | F et A travaillent ensemble à studio. |
| J17, 14 h | F | F et C travaillent ensemble à studio. |
| J17, 14 h | A | A et C travaillent ensemble à studio. |
| J17, 17 h | F | F quitte studio à 17 h. |
| J17, 17 h | H | H quitte administration à 17 h. |
| J17, 17 h | A | A quitte studio à 17 h. |
| J17, 18 h | F | F arrive à family_home à 18 h. |
| J17, 18 h | H | H arrive à family_home à 18 h. |
| J17, 18 h | A | A arrive à flat_a à 18 h. |
| J17, 18 h | C | C quitte studio à 18 h. |
| J17, 18 h | E1 | E1 quitte school à 18 h. |
| J17, 18 h | E2 | E2 quitte school à 18 h. |
| J17, 19 h | C | C arrive à flat_c à 19 h. |
| J17, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J17, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J17, 19 h | F | F prend son repas à family_home. |
| J17, 19 h | H | H prend son repas à family_home. |
| J17, 19 h | A | A prend son repas à flat_a. |
| J17, 19 h | C | C prend son repas à flat_c. |
| J17, 19 h | E1 | E1 prend son repas à family_home. |
| J17, 19 h | E2 | E2 prend son repas à family_home. |
| J18, 01 h | F | Les provisions de F arrivent après transport. |
| J18, 01 h | H | Les provisions de H arrivent après transport. |
| J18, 01 h | A | Les provisions de A arrivent après transport. |
| J18, 01 h | C | Les provisions de C arrivent après transport. |
| J18, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J18, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J18, 07 h | H | H quitte family_home à 7 h. |
| J18, 07 h | F | F prend son repas à family_home. |
| J18, 07 h | A | A prend son repas à flat_a. |
| J18, 07 h | C | C prend son repas à flat_c. |
| J18, 07 h | E1 | E1 prend son repas à family_home. |
| J18, 07 h | E2 | E2 prend son repas à family_home. |
| J18, 08 h | H | H arrive à administration à 8 h. |
| J18, 08 h | F | F quitte family_home à 8 h. |
| J18, 08 h | A | A quitte flat_a à 8 h. |
| J18, 08 h | C | C quitte flat_c à 8 h. |
| J18, 08 h | E1 | E1 quitte family_home à 8 h. |
| J18, 08 h | E2 | E2 quitte family_home à 8 h. |
| J18, 09 h | F | F arrive à studio à 9 h. |
| J18, 09 h | A | A arrive à studio à 9 h. |
| J18, 09 h | C | C arrive à studio à 9 h. |
| J18, 09 h | E1 | E1 arrive à school à 9 h. |
| J18, 09 h | E2 | E2 arrive à school à 9 h. |
| J18, 10 h | F | F et A travaillent ensemble à studio. |
| J18, 10 h | F | F et C travaillent ensemble à studio. |
| J18, 10 h | A | A et C travaillent ensemble à studio. |
| J18, 12 h | F | F prend son repas à studio. |
| J18, 12 h | H | H prend son repas à administration. |
| J18, 12 h | A | A prend son repas à studio. |
| J18, 12 h | C | C prend son repas à studio. |
| J18, 12 h | E1 | E1 prend son repas à school. |
| J18, 12 h | E2 | E2 prend son repas à school. |
| J18, 14 h | F | F et A travaillent ensemble à studio. |
| J18, 14 h | F | F et C travaillent ensemble à studio. |
| J18, 14 h | A | A et C travaillent ensemble à studio. |
| J18, 17 h | F | F quitte studio à 17 h. |
| J18, 17 h | H | H quitte administration à 17 h. |
| J18, 17 h | A | A quitte studio à 17 h. |
| J18, 18 h | F | F arrive à family_home à 18 h. |
| J18, 18 h | H | H arrive à family_home à 18 h. |
| J18, 18 h | A | A arrive à flat_a à 18 h. |
| J18, 18 h | C | C quitte studio à 18 h. |
| J18, 18 h | E1 | E1 quitte school à 18 h. |
| J18, 18 h | E2 | E2 quitte school à 18 h. |
| J18, 19 h | C | C arrive à flat_c à 19 h. |
| J18, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J18, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J18, 19 h | F | F prend son repas à family_home. |
| J18, 19 h | H | H prend son repas à family_home. |
| J18, 19 h | A | A prend son repas à flat_a. |
| J18, 19 h | C | C prend son repas à flat_c. |
| J18, 19 h | E1 | E1 prend son repas à family_home. |
| J18, 19 h | E2 | E2 prend son repas à family_home. |
| J19, 01 h | F | Les provisions de F arrivent après transport. |
| J19, 01 h | H | Les provisions de H arrivent après transport. |
| J19, 01 h | A | Les provisions de A arrivent après transport. |
| J19, 01 h | C | Les provisions de C arrivent après transport. |
| J19, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J19, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J19, 07 h | H | H quitte family_home à 7 h. |
| J19, 07 h | F | F prend son repas à family_home. |
| J19, 07 h | A | A prend son repas à flat_a. |
| J19, 07 h | C | C prend son repas à flat_c. |
| J19, 07 h | E1 | E1 prend son repas à family_home. |
| J19, 07 h | E2 | E2 prend son repas à family_home. |
| J19, 08 h | H | H arrive à administration à 8 h. |
| J19, 08 h | F | F quitte family_home à 8 h. |
| J19, 08 h | A | A quitte flat_a à 8 h. |
| J19, 08 h | C | C quitte flat_c à 8 h. |
| J19, 08 h | E1 | E1 quitte family_home à 8 h. |
| J19, 08 h | E2 | E2 quitte family_home à 8 h. |
| J19, 09 h | F | F arrive à studio à 9 h. |
| J19, 09 h | A | A arrive à studio à 9 h. |
| J19, 09 h | C | C arrive à studio à 9 h. |
| J19, 09 h | E1 | E1 arrive à school à 9 h. |
| J19, 09 h | E2 | E2 arrive à school à 9 h. |
| J19, 10 h | F | F et A travaillent ensemble à studio. |
| J19, 10 h | F | F et C travaillent ensemble à studio. |
| J19, 10 h | A | A et C travaillent ensemble à studio. |
| J19, 12 h | F | F prend son repas à studio. |
| J19, 12 h | H | H prend son repas à administration. |
| J19, 12 h | A | A prend son repas à studio. |
| J19, 12 h | C | C prend son repas à studio. |
| J19, 12 h | E1 | E1 prend son repas à school. |
| J19, 12 h | E2 | E2 prend son repas à school. |
| J19, 14 h | F | F et A travaillent ensemble à studio. |
| J19, 14 h | F | F et C travaillent ensemble à studio. |
| J19, 14 h | A | A et C travaillent ensemble à studio. |
| J19, 17 h | F | F quitte studio à 17 h. |
| J19, 17 h | H | H quitte administration à 17 h. |
| J19, 17 h | A | A quitte studio à 17 h. |
| J19, 18 h | F | F arrive à family_home à 18 h. |
| J19, 18 h | H | H arrive à family_home à 18 h. |
| J19, 18 h | A | A arrive à flat_a à 18 h. |
| J19, 18 h | C | C quitte studio à 18 h. |
| J19, 18 h | E1 | E1 quitte school à 18 h. |
| J19, 18 h | E2 | E2 quitte school à 18 h. |
| J19, 19 h | C | C arrive à flat_c à 19 h. |
| J19, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J19, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J19, 19 h | F | F prend son repas à family_home. |
| J19, 19 h | H | H prend son repas à family_home. |
| J19, 19 h | A | A prend son repas à flat_a. |
| J19, 19 h | C | C prend son repas à flat_c. |
| J19, 19 h | E1 | E1 prend son repas à family_home. |
| J19, 19 h | E2 | E2 prend son repas à family_home. |
| J20, 01 h | F | Les provisions de F arrivent après transport. |
| J20, 01 h | H | Les provisions de H arrivent après transport. |
| J20, 01 h | A | Les provisions de A arrivent après transport. |
| J20, 01 h | C | Les provisions de C arrivent après transport. |
| J20, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J20, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J20, 07 h | F | F prend son repas à family_home. |
| J20, 07 h | H | H prend son repas à family_home. |
| J20, 07 h | A | A prend son repas à flat_a. |
| J20, 07 h | C | C prend son repas à flat_c. |
| J20, 07 h | E1 | E1 prend son repas à family_home. |
| J20, 07 h | E2 | E2 prend son repas à family_home. |
| J20, 12 h | F | F prend son repas à family_home. |
| J20, 12 h | H | H prend son repas à family_home. |
| J20, 12 h | A | A prend son repas à flat_a. |
| J20, 12 h | C | C prend son repas à flat_c. |
| J20, 12 h | E1 | E1 prend son repas à family_home. |
| J20, 12 h | E2 | E2 prend son repas à family_home. |
| J20, 19 h | F | F prend son repas à family_home. |
| J20, 19 h | H | H prend son repas à family_home. |
| J20, 19 h | A | A prend son repas à flat_a. |
| J20, 19 h | C | C prend son repas à flat_c. |
| J20, 19 h | E1 | E1 prend son repas à family_home. |
| J20, 19 h | E2 | E2 prend son repas à family_home. |
| J21, 01 h | F | Les provisions de F arrivent après transport. |
| J21, 01 h | H | Les provisions de H arrivent après transport. |
| J21, 01 h | A | Les provisions de A arrivent après transport. |
| J21, 01 h | C | Les provisions de C arrivent après transport. |
| J21, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J21, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J21, 07 h | F | F prend son repas à family_home. |
| J21, 07 h | H | H prend son repas à family_home. |
| J21, 07 h | A | A prend son repas à flat_a. |
| J21, 07 h | C | C prend son repas à flat_c. |
| J21, 07 h | E1 | E1 prend son repas à family_home. |
| J21, 07 h | E2 | E2 prend son repas à family_home. |
| J21, 12 h | F | F prend son repas à family_home. |
| J21, 12 h | H | H prend son repas à family_home. |
| J21, 12 h | A | A prend son repas à flat_a. |
| J21, 12 h | C | C prend son repas à flat_c. |
| J21, 12 h | E1 | E1 prend son repas à family_home. |
| J21, 12 h | E2 | E2 prend son repas à family_home. |
| J21, 19 h | F | F prend son repas à family_home. |
| J21, 19 h | H | H prend son repas à family_home. |
| J21, 19 h | A | A prend son repas à flat_a. |
| J21, 19 h | C | C prend son repas à flat_c. |
| J21, 19 h | E1 | E1 prend son repas à family_home. |
| J21, 19 h | E2 | E2 prend son repas à family_home. |
| J22, 01 h | F | Les provisions de F arrivent après transport. |
| J22, 01 h | H | Les provisions de H arrivent après transport. |
| J22, 01 h | A | Les provisions de A arrivent après transport. |
| J22, 01 h | C | Les provisions de C arrivent après transport. |
| J22, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J22, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J22, 07 h | H | H quitte family_home à 7 h. |
| J22, 07 h | F | F prend son repas à family_home. |
| J22, 07 h | A | A prend son repas à flat_a. |
| J22, 07 h | C | C prend son repas à flat_c. |
| J22, 07 h | E1 | E1 prend son repas à family_home. |
| J22, 07 h | E2 | E2 prend son repas à family_home. |
| J22, 08 h | H | H arrive à administration à 8 h. |
| J22, 08 h | F | F quitte family_home à 8 h. |
| J22, 08 h | A | A quitte flat_a à 8 h. |
| J22, 08 h | C | C quitte flat_c à 8 h. |
| J22, 08 h | E1 | E1 quitte family_home à 8 h. |
| J22, 08 h | E2 | E2 quitte family_home à 8 h. |
| J22, 09 h | F | F arrive à studio à 9 h. |
| J22, 09 h | A | A arrive à studio à 9 h. |
| J22, 09 h | C | C arrive à studio à 9 h. |
| J22, 09 h | E1 | E1 arrive à school à 9 h. |
| J22, 09 h | E2 | E2 arrive à school à 9 h. |
| J22, 10 h | F | F et A travaillent ensemble à studio. |
| J22, 10 h | F | F et C travaillent ensemble à studio. |
| J22, 10 h | A | A et C travaillent ensemble à studio. |
| J22, 12 h | F | F prend son repas à studio. |
| J22, 12 h | H | H prend son repas à administration. |
| J22, 12 h | A | A prend son repas à studio. |
| J22, 12 h | C | C prend son repas à studio. |
| J22, 12 h | E1 | E1 prend son repas à school. |
| J22, 12 h | E2 | E2 prend son repas à school. |
| J22, 14 h | F | F et A travaillent ensemble à studio. |
| J22, 14 h | F | F et C travaillent ensemble à studio. |
| J22, 14 h | A | A et C travaillent ensemble à studio. |
| J22, 17 h | F | F quitte studio à 17 h. |
| J22, 17 h | H | H quitte administration à 17 h. |
| J22, 17 h | A | A quitte studio à 17 h. |
| J22, 18 h | F | F arrive à family_home à 18 h. |
| J22, 18 h | H | H arrive à family_home à 18 h. |
| J22, 18 h | A | A arrive à flat_a à 18 h. |
| J22, 18 h | C | C quitte studio à 18 h. |
| J22, 18 h | E1 | E1 quitte school à 18 h. |
| J22, 18 h | E2 | E2 quitte school à 18 h. |
| J22, 19 h | C | C arrive à flat_c à 19 h. |
| J22, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J22, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J22, 19 h | F | F prend son repas à family_home. |
| J22, 19 h | H | H prend son repas à family_home. |
| J22, 19 h | A | A prend son repas à flat_a. |
| J22, 19 h | C | C prend son repas à flat_c. |
| J22, 19 h | E1 | E1 prend son repas à family_home. |
| J22, 19 h | E2 | E2 prend son repas à family_home. |
| J23, 01 h | F | Les provisions de F arrivent après transport. |
| J23, 01 h | H | Les provisions de H arrivent après transport. |
| J23, 01 h | A | Les provisions de A arrivent après transport. |
| J23, 01 h | C | Les provisions de C arrivent après transport. |
| J23, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J23, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J23, 07 h | H | H quitte family_home à 7 h. |
| J23, 07 h | F | F prend son repas à family_home. |
| J23, 07 h | A | A prend son repas à flat_a. |
| J23, 07 h | C | C prend son repas à flat_c. |
| J23, 07 h | E1 | E1 prend son repas à family_home. |
| J23, 07 h | E2 | E2 prend son repas à family_home. |
| J23, 08 h | H | H arrive à administration à 8 h. |
| J23, 08 h | F | F quitte family_home à 8 h. |
| J23, 08 h | A | A quitte flat_a à 8 h. |
| J23, 08 h | C | C quitte flat_c à 8 h. |
| J23, 08 h | E1 | E1 quitte family_home à 8 h. |
| J23, 08 h | E2 | E2 quitte family_home à 8 h. |
| J23, 09 h | F | F arrive à studio à 9 h. |
| J23, 09 h | A | A arrive à studio à 9 h. |
| J23, 09 h | C | C arrive à studio à 9 h. |
| J23, 09 h | E1 | E1 arrive à school à 9 h. |
| J23, 09 h | E2 | E2 arrive à school à 9 h. |
| J23, 10 h | F | F et A travaillent ensemble à studio. |
| J23, 10 h | F | F et C travaillent ensemble à studio. |
| J23, 10 h | A | A et C travaillent ensemble à studio. |
| J23, 12 h | F | F prend son repas à studio. |
| J23, 12 h | H | H prend son repas à administration. |
| J23, 12 h | A | A prend son repas à studio. |
| J23, 12 h | C | C prend son repas à studio. |
| J23, 12 h | E1 | E1 prend son repas à school. |
| J23, 12 h | E2 | E2 prend son repas à school. |
| J23, 14 h | F | F et A travaillent ensemble à studio. |
| J23, 14 h | F | F et C travaillent ensemble à studio. |
| J23, 14 h | A | A et C travaillent ensemble à studio. |
| J23, 17 h | F | F quitte studio à 17 h. |
| J23, 17 h | H | H quitte administration à 17 h. |
| J23, 17 h | A | A quitte studio à 17 h. |
| J23, 18 h | F | F arrive à family_home à 18 h. |
| J23, 18 h | H | H arrive à family_home à 18 h. |
| J23, 18 h | A | A arrive à flat_a à 18 h. |
| J23, 18 h | C | C quitte studio à 18 h. |
| J23, 18 h | E1 | E1 quitte school à 18 h. |
| J23, 18 h | E2 | E2 quitte school à 18 h. |
| J23, 19 h | C | C arrive à flat_c à 19 h. |
| J23, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J23, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J23, 19 h | F | F prend son repas à family_home. |
| J23, 19 h | H | H prend son repas à family_home. |
| J23, 19 h | A | A prend son repas à flat_a. |
| J23, 19 h | C | C prend son repas à flat_c. |
| J23, 19 h | E1 | E1 prend son repas à family_home. |
| J23, 19 h | E2 | E2 prend son repas à family_home. |
| J24, 01 h | F | Les provisions de F arrivent après transport. |
| J24, 01 h | H | Les provisions de H arrivent après transport. |
| J24, 01 h | A | Les provisions de A arrivent après transport. |
| J24, 01 h | C | Les provisions de C arrivent après transport. |
| J24, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J24, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J24, 07 h | H | H quitte family_home à 7 h. |
| J24, 07 h | F | F prend son repas à family_home. |
| J24, 07 h | A | A prend son repas à flat_a. |
| J24, 07 h | C | C prend son repas à flat_c. |
| J24, 07 h | E1 | E1 prend son repas à family_home. |
| J24, 07 h | E2 | E2 prend son repas à family_home. |
| J24, 08 h | H | H arrive à administration à 8 h. |
| J24, 08 h | F | F quitte family_home à 8 h. |
| J24, 08 h | A | A quitte flat_a à 8 h. |
| J24, 08 h | C | C quitte flat_c à 8 h. |
| J24, 08 h | E1 | E1 quitte family_home à 8 h. |
| J24, 08 h | E2 | E2 quitte family_home à 8 h. |
| J24, 09 h | F | F arrive à studio à 9 h. |
| J24, 09 h | A | A arrive à studio à 9 h. |
| J24, 09 h | C | C arrive à studio à 9 h. |
| J24, 09 h | E1 | E1 arrive à school à 9 h. |
| J24, 09 h | E2 | E2 arrive à school à 9 h. |
| J24, 10 h | F | F et A travaillent ensemble à studio. |
| J24, 10 h | F | F et C travaillent ensemble à studio. |
| J24, 10 h | A | A et C travaillent ensemble à studio. |
| J24, 12 h | F | F prend son repas à studio. |
| J24, 12 h | H | H prend son repas à administration. |
| J24, 12 h | A | A prend son repas à studio. |
| J24, 12 h | C | C prend son repas à studio. |
| J24, 12 h | E1 | E1 prend son repas à school. |
| J24, 12 h | E2 | E2 prend son repas à school. |
| J24, 14 h | F | F et A travaillent ensemble à studio. |
| J24, 14 h | F | F et C travaillent ensemble à studio. |
| J24, 14 h | A | A et C travaillent ensemble à studio. |
| J24, 17 h | F | F quitte studio à 17 h. |
| J24, 17 h | H | H quitte administration à 17 h. |
| J24, 17 h | A | A quitte studio à 17 h. |
| J24, 18 h | F | F arrive à family_home à 18 h. |
| J24, 18 h | H | H arrive à family_home à 18 h. |
| J24, 18 h | A | A arrive à flat_a à 18 h. |
| J24, 18 h | C | C quitte studio à 18 h. |
| J24, 18 h | E1 | E1 quitte school à 18 h. |
| J24, 18 h | E2 | E2 quitte school à 18 h. |
| J24, 19 h | C | C arrive à flat_c à 19 h. |
| J24, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J24, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J24, 19 h | F | F prend son repas à family_home. |
| J24, 19 h | H | H prend son repas à family_home. |
| J24, 19 h | A | A prend son repas à flat_a. |
| J24, 19 h | C | C prend son repas à flat_c. |
| J24, 19 h | E1 | E1 prend son repas à family_home. |
| J24, 19 h | E2 | E2 prend son repas à family_home. |
| J25, 01 h | F | Les provisions de F arrivent après transport. |
| J25, 01 h | H | Les provisions de H arrivent après transport. |
| J25, 01 h | A | Les provisions de A arrivent après transport. |
| J25, 01 h | C | Les provisions de C arrivent après transport. |
| J25, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J25, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J25, 07 h | H | H quitte family_home à 7 h. |
| J25, 07 h | F | F prend son repas à family_home. |
| J25, 07 h | A | A prend son repas à flat_a. |
| J25, 07 h | C | C prend son repas à flat_c. |
| J25, 07 h | E1 | E1 prend son repas à family_home. |
| J25, 07 h | E2 | E2 prend son repas à family_home. |
| J25, 08 h | H | H arrive à administration à 8 h. |
| J25, 08 h | F | F quitte family_home à 8 h. |
| J25, 08 h | A | A quitte flat_a à 8 h. |
| J25, 08 h | C | C quitte flat_c à 8 h. |
| J25, 08 h | E1 | E1 quitte family_home à 8 h. |
| J25, 08 h | E2 | E2 quitte family_home à 8 h. |
| J25, 09 h | F | F arrive à studio à 9 h. |
| J25, 09 h | A | A arrive à studio à 9 h. |
| J25, 09 h | C | C arrive à studio à 9 h. |
| J25, 09 h | E1 | E1 arrive à school à 9 h. |
| J25, 09 h | E2 | E2 arrive à school à 9 h. |
| J25, 10 h | F | F et A travaillent ensemble à studio. |
| J25, 10 h | F | F et C travaillent ensemble à studio. |
| J25, 10 h | A | A et C travaillent ensemble à studio. |
| J25, 12 h | F | F prend son repas à studio. |
| J25, 12 h | H | H prend son repas à administration. |
| J25, 12 h | A | A prend son repas à studio. |
| J25, 12 h | C | C prend son repas à studio. |
| J25, 12 h | E1 | E1 prend son repas à school. |
| J25, 12 h | E2 | E2 prend son repas à school. |
| J25, 14 h | F | F et A travaillent ensemble à studio. |
| J25, 14 h | F | F et C travaillent ensemble à studio. |
| J25, 14 h | A | A et C travaillent ensemble à studio. |
| J25, 17 h | F | F quitte studio à 17 h. |
| J25, 17 h | H | H quitte administration à 17 h. |
| J25, 17 h | A | A quitte studio à 17 h. |
| J25, 18 h | F | F arrive à family_home à 18 h. |
| J25, 18 h | H | H arrive à family_home à 18 h. |
| J25, 18 h | A | A arrive à flat_a à 18 h. |
| J25, 18 h | C | C quitte studio à 18 h. |
| J25, 18 h | E1 | E1 quitte school à 18 h. |
| J25, 18 h | E2 | E2 quitte school à 18 h. |
| J25, 19 h | C | C arrive à flat_c à 19 h. |
| J25, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J25, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J25, 19 h | F | F prend son repas à family_home. |
| J25, 19 h | H | H prend son repas à family_home. |
| J25, 19 h | A | A prend son repas à flat_a. |
| J25, 19 h | C | C prend son repas à flat_c. |
| J25, 19 h | E1 | E1 prend son repas à family_home. |
| J25, 19 h | E2 | E2 prend son repas à family_home. |
| J26, 01 h | F | Les provisions de F arrivent après transport. |
| J26, 01 h | H | Les provisions de H arrivent après transport. |
| J26, 01 h | A | Les provisions de A arrivent après transport. |
| J26, 01 h | C | Les provisions de C arrivent après transport. |
| J26, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J26, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J26, 07 h | H | H quitte family_home à 7 h. |
| J26, 07 h | F | F prend son repas à family_home. |
| J26, 07 h | A | A prend son repas à flat_a. |
| J26, 07 h | C | C prend son repas à flat_c. |
| J26, 07 h | E1 | E1 prend son repas à family_home. |
| J26, 07 h | E2 | E2 prend son repas à family_home. |
| J26, 08 h | H | H arrive à administration à 8 h. |
| J26, 08 h | F | F quitte family_home à 8 h. |
| J26, 08 h | A | A quitte flat_a à 8 h. |
| J26, 08 h | C | C quitte flat_c à 8 h. |
| J26, 08 h | E1 | E1 quitte family_home à 8 h. |
| J26, 08 h | E2 | E2 quitte family_home à 8 h. |
| J26, 09 h | F | F arrive à studio à 9 h. |
| J26, 09 h | A | A arrive à studio à 9 h. |
| J26, 09 h | C | C arrive à studio à 9 h. |
| J26, 09 h | E1 | E1 arrive à school à 9 h. |
| J26, 09 h | E2 | E2 arrive à school à 9 h. |
| J26, 10 h | F | F et A travaillent ensemble à studio. |
| J26, 10 h | F | F et C travaillent ensemble à studio. |
| J26, 10 h | A | A et C travaillent ensemble à studio. |
| J26, 12 h | F | F prend son repas à studio. |
| J26, 12 h | H | H prend son repas à administration. |
| J26, 12 h | A | A prend son repas à studio. |
| J26, 12 h | C | C prend son repas à studio. |
| J26, 12 h | E1 | E1 prend son repas à school. |
| J26, 12 h | E2 | E2 prend son repas à school. |
| J26, 14 h | F | F et A travaillent ensemble à studio. |
| J26, 14 h | F | F et C travaillent ensemble à studio. |
| J26, 14 h | A | A et C travaillent ensemble à studio. |
| J26, 17 h | F | F quitte studio à 17 h. |
| J26, 17 h | H | H quitte administration à 17 h. |
| J26, 17 h | A | A quitte studio à 17 h. |
| J26, 18 h | F | F arrive à family_home à 18 h. |
| J26, 18 h | H | H arrive à family_home à 18 h. |
| J26, 18 h | A | A arrive à flat_a à 18 h. |
| J26, 18 h | C | C quitte studio à 18 h. |
| J26, 18 h | E1 | E1 quitte school à 18 h. |
| J26, 18 h | E2 | E2 quitte school à 18 h. |
| J26, 19 h | C | C arrive à flat_c à 19 h. |
| J26, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J26, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J26, 19 h | F | F prend son repas à family_home. |
| J26, 19 h | H | H prend son repas à family_home. |
| J26, 19 h | A | A prend son repas à flat_a. |
| J26, 19 h | C | C prend son repas à flat_c. |
| J26, 19 h | E1 | E1 prend son repas à family_home. |
| J26, 19 h | E2 | E2 prend son repas à family_home. |
| J27, 01 h | F | Les provisions de F arrivent après transport. |
| J27, 01 h | H | Les provisions de H arrivent après transport. |
| J27, 01 h | A | Les provisions de A arrivent après transport. |
| J27, 01 h | C | Les provisions de C arrivent après transport. |
| J27, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J27, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J27, 07 h | F | F prend son repas à family_home. |
| J27, 07 h | H | H prend son repas à family_home. |
| J27, 07 h | A | A prend son repas à flat_a. |
| J27, 07 h | C | C prend son repas à flat_c. |
| J27, 07 h | E1 | E1 prend son repas à family_home. |
| J27, 07 h | E2 | E2 prend son repas à family_home. |
| J27, 12 h | F | F prend son repas à family_home. |
| J27, 12 h | H | H prend son repas à family_home. |
| J27, 12 h | A | A prend son repas à flat_a. |
| J27, 12 h | C | C prend son repas à flat_c. |
| J27, 12 h | E1 | E1 prend son repas à family_home. |
| J27, 12 h | E2 | E2 prend son repas à family_home. |
| J27, 19 h | F | F prend son repas à family_home. |
| J27, 19 h | H | H prend son repas à family_home. |
| J27, 19 h | A | A prend son repas à flat_a. |
| J27, 19 h | C | C prend son repas à flat_c. |
| J27, 19 h | E1 | E1 prend son repas à family_home. |
| J27, 19 h | E2 | E2 prend son repas à family_home. |
| J28, 01 h | F | Les provisions de F arrivent après transport. |
| J28, 01 h | H | Les provisions de H arrivent après transport. |
| J28, 01 h | C | Les provisions de C arrivent après transport. |
| J28, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J28, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J28, 07 h | F | F prend son repas à family_home. |
| J28, 07 h | H | H prend son repas à family_home. |
| J28, 07 h | A | A prend son repas à flat_a. |
| J28, 07 h | C | C prend son repas à flat_c. |
| J28, 07 h | E1 | E1 prend son repas à family_home. |
| J28, 07 h | E2 | E2 prend son repas à family_home. |
| J28, 12 h | F | F prend son repas à family_home. |
| J28, 12 h | H | H prend son repas à family_home. |
| J28, 12 h | A | A prend son repas à flat_a. |
| J28, 12 h | C | C prend son repas à flat_c. |
| J28, 12 h | E1 | E1 prend son repas à family_home. |
| J28, 12 h | E2 | E2 prend son repas à family_home. |
| J28, 19 h | F | F prend son repas à family_home. |
| J28, 19 h | H | H prend son repas à family_home. |
| J28, 19 h | A | A prend son repas à flat_a. |
| J28, 19 h | C | C prend son repas à flat_c. |
| J28, 19 h | E1 | E1 prend son repas à family_home. |
| J28, 19 h | E2 | E2 prend son repas à family_home. |
| J29, 01 h | F | Les provisions de F arrivent après transport. |
| J29, 01 h | H | Les provisions de H arrivent après transport. |
| J29, 01 h | C | Les provisions de C arrivent après transport. |
| J29, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J29, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J29, 07 h | H | H quitte family_home à 7 h. |
| J29, 07 h | F | F prend son repas à family_home. |
| J29, 07 h | A | A prend son repas à flat_a. |
| J29, 07 h | C | C prend son repas à flat_c. |
| J29, 07 h | E1 | E1 prend son repas à family_home. |
| J29, 07 h | E2 | E2 prend son repas à family_home. |
| J29, 08 h | H | H arrive à administration à 8 h. |
| J29, 08 h | F | F quitte family_home à 8 h. |
| J29, 08 h | A | A quitte flat_a à 8 h. |
| J29, 08 h | C | C quitte flat_c à 8 h. |
| J29, 08 h | E1 | E1 quitte family_home à 8 h. |
| J29, 08 h | E2 | E2 quitte family_home à 8 h. |
| J29, 09 h | F | F arrive à studio à 9 h. |
| J29, 09 h | A | A arrive à studio à 9 h. |
| J29, 09 h | C | C arrive à studio à 9 h. |
| J29, 09 h | E1 | E1 arrive à school à 9 h. |
| J29, 09 h | E2 | E2 arrive à school à 9 h. |
| J29, 10 h | F | F et A travaillent ensemble à studio. |
| J29, 10 h | F | F et C travaillent ensemble à studio. |
| J29, 10 h | A | A et C travaillent ensemble à studio. |
| J29, 12 h | F | F prend son repas à studio. |
| J29, 12 h | H | H prend son repas à administration. |
| J29, 12 h | A | A prend son repas à studio. |
| J29, 12 h | C | C prend son repas à studio. |
| J29, 12 h | E1 | E1 prend son repas à school. |
| J29, 12 h | E2 | E2 prend son repas à school. |
| J29, 14 h | F | F et A travaillent ensemble à studio. |
| J29, 14 h | F | F et C travaillent ensemble à studio. |
| J29, 14 h | A | A et C travaillent ensemble à studio. |
| J29, 17 h | F | F quitte studio à 17 h. |
| J29, 17 h | H | H quitte administration à 17 h. |
| J29, 17 h | A | A quitte studio à 17 h. |
| J29, 18 h | F | F arrive à family_home à 18 h. |
| J29, 18 h | H | H arrive à family_home à 18 h. |
| J29, 18 h | A | A arrive à flat_a à 18 h. |
| J29, 18 h | C | C quitte studio à 18 h. |
| J29, 18 h | E1 | E1 quitte school à 18 h. |
| J29, 18 h | E2 | E2 quitte school à 18 h. |
| J29, 19 h | C | C arrive à flat_c à 19 h. |
| J29, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J29, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J29, 19 h | F | F prend son repas à family_home. |
| J29, 19 h | H | H prend son repas à family_home. |
| J29, 19 h | A | A prend son repas à flat_a. |
| J29, 19 h | C | C prend son repas à flat_c. |
| J29, 19 h | E1 | E1 prend son repas à family_home. |
| J29, 19 h | E2 | E2 prend son repas à family_home. |
| J30, 01 h | F | Les provisions de F arrivent après transport. |
| J30, 01 h | H | Les provisions de H arrivent après transport. |
| J30, 01 h | A | Les provisions de A arrivent après transport. |
| J30, 01 h | C | Les provisions de C arrivent après transport. |
| J30, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J30, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J30, 07 h | H | H quitte family_home à 7 h. |
| J30, 07 h | F | F prend son repas à family_home. |
| J30, 07 h | A | A prend son repas à flat_a. |
| J30, 07 h | C | C prend son repas à flat_c. |
| J30, 07 h | E1 | E1 prend son repas à family_home. |
| J30, 07 h | E2 | E2 prend son repas à family_home. |
| J30, 08 h | H | H arrive à administration à 8 h. |
| J30, 08 h | F | F quitte family_home à 8 h. |
| J30, 08 h | A | A quitte flat_a à 8 h. |
| J30, 08 h | C | C quitte flat_c à 8 h. |
| J30, 08 h | E1 | E1 quitte family_home à 8 h. |
| J30, 08 h | E2 | E2 quitte family_home à 8 h. |
| J30, 09 h | F | F arrive à studio à 9 h. |
| J30, 09 h | A | A arrive à studio à 9 h. |
| J30, 09 h | C | C arrive à studio à 9 h. |
| J30, 09 h | E1 | E1 arrive à school à 9 h. |
| J30, 09 h | E2 | E2 arrive à school à 9 h. |
| J30, 10 h | F | F et A travaillent ensemble à studio. |
| J30, 10 h | F | F et C travaillent ensemble à studio. |
| J30, 10 h | A | A et C travaillent ensemble à studio. |
| J30, 12 h | F | F prend son repas à studio. |
| J30, 12 h | H | H prend son repas à administration. |
| J30, 12 h | A | A prend son repas à studio. |
| J30, 12 h | C | C prend son repas à studio. |
| J30, 12 h | E1 | E1 prend son repas à school. |
| J30, 12 h | E2 | E2 prend son repas à school. |
| J30, 14 h | F | F et A travaillent ensemble à studio. |
| J30, 14 h | F | F et C travaillent ensemble à studio. |
| J30, 14 h | A | A et C travaillent ensemble à studio. |
| J30, 17 h | F | F quitte studio à 17 h. |
| J30, 17 h | H | H quitte administration à 17 h. |
| J30, 17 h | A | A quitte studio à 17 h. |
| J30, 18 h | F | F arrive à family_home à 18 h. |
| J30, 18 h | H | H arrive à family_home à 18 h. |
| J30, 18 h | A | A arrive à flat_a à 18 h. |
| J30, 18 h | C | C quitte studio à 18 h. |
| J30, 18 h | E1 | E1 quitte school à 18 h. |
| J30, 18 h | E2 | E2 quitte school à 18 h. |
| J30, 19 h | C | C arrive à flat_c à 19 h. |
| J30, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J30, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J30, 19 h | F | F prend son repas à family_home. |
| J30, 19 h | H | H prend son repas à family_home. |
| J30, 19 h | A | A prend son repas à flat_a. |
| J30, 19 h | C | C prend son repas à flat_c. |
| J30, 19 h | E1 | E1 prend son repas à family_home. |
| J30, 19 h | E2 | E2 prend son repas à family_home. |

Le lecteur HTML permet de sélectionner un point de vue et d'inspecter les données et causes enregistrées. Les JSON des observations sont les projections effectivement produites par le moteur.
