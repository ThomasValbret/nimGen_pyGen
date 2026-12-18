# Chronique sociale exécutée

Graine : `foyer-a`. Durée : 30 jours de simulation horaire.

Les horaires, profils et paramètres sont des conventions de scénario. Les événements ci-dessous proviennent de l'exécution ; la vue complète inclut des faits inconnus de certains personnages.

## Résumé mécanique

```json
{
  "tick": 720,
  "days": 30,
  "alive": 6,
  "romances": [
    {
      "actors": [
        "person-0000",
        "person-0002"
      ],
      "intimacy": 1000
    }
  ],
  "separated": [],
  "knowledge_counts": {
    "person-0000": 0,
    "person-0001": 26,
    "person-0002": 0,
    "person-0003": 0,
    "person-0004": 6,
    "person-0005": 6
  },
  "attendance_hours": {
    "person-0000": 159,
    "person-0001": 195,
    "person-0002": 143,
    "person-0003": 198,
    "person-0004": 198,
    "person-0005": 198
  },
  "missed_work_hours": {
    "person-0000": 17,
    "person-0001": 3,
    "person-0002": 17,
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
    "institution": 1994843,
    "person-0000": 154,
    "person-0001": 15593,
    "person-0002": 168,
    "person-0003": 2042,
    "person-0004": 0,
    "person-0005": 0
  },
  "event_counts": {
    "social_arrival": 297,
    "social_care_missing": 4,
    "social_confrontation": 6,
    "social_departure": 297,
    "social_employment_started": 1,
    "social_exit_checked": 1,
    "social_expected_return_missing": 15,
    "social_household_choice": 14,
    "social_household_response": 5,
    "social_intention": 1,
    "social_interest": 2,
    "social_investigation_choice": 8,
    "social_meal": 482,
    "social_meeting_agreed": 17,
    "social_meeting_choice": 34,
    "social_observation": 38,
    "social_private_meeting": 17,
    "social_provisions_arrived": 179,
    "social_question_sent": 2,
    "social_repair_commitment_observed": 5,
    "social_repair_offer_answer": 5,
    "social_routine_revised": 1,
    "social_shared_task": 124,
    "social_statement_sent": 2,
    "social_testimony_sent": 1
  },
  "conservation": {
    "energy_kj": {
      "initial": 4115200,
      "current": 3132541,
      "external": 0,
      "sink": 982659,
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
      "current": 1424757,
      "external": 0,
      "sink": 414043,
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
| J8, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J8, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J8, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J8, 16 h | F | F quitte studio à 16 h. |
| J8, 16 h | A | A quitte studio à 16 h. |
| J8, 17 h | F | F arrive à garden à 17 h. |
| J8, 17 h | A | A arrive à garden à 17 h. |
| J8, 17 h | H | H quitte administration à 17 h. |
| J8, 17 h | F | F et A passent un moment ensemble. |
| J8, 18 h | H | H arrive à family_home à 18 h. |
| J8, 18 h | C | C quitte studio à 18 h. |
| J8, 18 h | E1 | E1 quitte school à 18 h. |
| J8, 18 h | E2 | E2 quitte school à 18 h. |
| J8, 18 h | H | H constate l'absence de F à l'heure habituelle. |
| J8, 18 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J8, 19 h | H | H décide : confront. |
| J8, 19 h | C | C arrive à flat_c à 19 h. |
| J8, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J8, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J8, 19 h | F | F quitte garden à 19 h. |
| J8, 19 h | A | A quitte garden à 19 h. |
| J8, 19 h | H | H prend son repas à family_home. |
| J8, 19 h | C | C prend son repas à flat_c. |
| J8, 19 h | E1 | E1 prend son repas à family_home. |
| J8, 19 h | E2 | E2 prend son repas à family_home. |
| J8, 20 h | F | F arrive à family_home à 20 h. |
| J8, 20 h | A | A arrive à flat_a à 20 h. |
| J8, 20 h | H | H confronte F à ses doutes. |
| J8, 20 h | H | H demande à F d'expliquer ses horaires. |
| J8, 20 h | E1 | E1 entend une dispute entre adultes. |
| J8, 20 h | E2 | E2 entend une dispute entre adultes. |
| J8, 21 h | F | F déclare terminer le travail à 17 h. |
| J8, 22 h | H | F dit à H terminer le travail à 17 h. |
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
| J9, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J9, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J9, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J9, 16 h | F | F quitte studio à 16 h. |
| J9, 16 h | A | A quitte studio à 16 h. |
| J9, 17 h | F | F arrive à garden à 17 h. |
| J9, 17 h | A | A arrive à garden à 17 h. |
| J9, 17 h | H | H quitte administration à 17 h. |
| J9, 17 h | F | F et A passent un moment ensemble. |
| J9, 18 h | H | H arrive à family_home à 18 h. |
| J9, 18 h | C | C quitte studio à 18 h. |
| J9, 18 h | E1 | E1 quitte school à 18 h. |
| J9, 18 h | E2 | E2 quitte school à 18 h. |
| J9, 18 h | H | H constate l'absence de F à l'heure habituelle. |
| J9, 18 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J9, 19 h | C | C arrive à flat_c à 19 h. |
| J9, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J9, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J9, 19 h | F | F quitte garden à 19 h. |
| J9, 19 h | A | A quitte garden à 19 h. |
| J9, 19 h | H | H prend son repas à family_home. |
| J9, 19 h | C | C prend son repas à flat_c. |
| J9, 19 h | E1 | E1 prend son repas à family_home. |
| J9, 19 h | E2 | E2 prend son repas à family_home. |
| J9, 20 h | F | F arrive à family_home à 20 h. |
| J9, 20 h | A | A arrive à flat_a à 20 h. |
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
| J10, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J10, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J10, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J10, 16 h | F | F quitte studio à 16 h. |
| J10, 16 h | A | A quitte studio à 16 h. |
| J10, 17 h | F | F arrive à garden à 17 h. |
| J10, 17 h | A | A arrive à garden à 17 h. |
| J10, 17 h | H | H quitte administration à 17 h. |
| J10, 17 h | F | F et A passent un moment ensemble. |
| J10, 18 h | H | H arrive à family_home à 18 h. |
| J10, 18 h | C | C quitte studio à 18 h. |
| J10, 18 h | E1 | E1 quitte school à 18 h. |
| J10, 18 h | E2 | E2 quitte school à 18 h. |
| J10, 18 h | H | H constate l'absence de F à l'heure habituelle. |
| J10, 18 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J10, 19 h | C | C arrive à flat_c à 19 h. |
| J10, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J10, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J10, 19 h | F | F quitte garden à 19 h. |
| J10, 19 h | A | A quitte garden à 19 h. |
| J10, 19 h | H | H prend son repas à family_home. |
| J10, 19 h | C | C prend son repas à flat_c. |
| J10, 19 h | E1 | E1 prend son repas à family_home. |
| J10, 19 h | E2 | E2 prend son repas à family_home. |
| J10, 20 h | F | F arrive à family_home à 20 h. |
| J10, 20 h | A | A arrive à flat_a à 20 h. |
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
| J11, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J11, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J11, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J11, 16 h | F | F quitte studio à 16 h. |
| J11, 16 h | A | A quitte studio à 16 h. |
| J11, 17 h | F | F arrive à garden à 17 h. |
| J11, 17 h | A | A arrive à garden à 17 h. |
| J11, 17 h | H | H quitte administration à 17 h. |
| J11, 17 h | F | F et A passent un moment ensemble. |
| J11, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J11, 18 h | H | H arrive à family_home à 18 h. |
| J11, 18 h | C | C quitte studio à 18 h. |
| J11, 18 h | E1 | E1 quitte school à 18 h. |
| J11, 18 h | E2 | E2 quitte school à 18 h. |
| J11, 18 h | H | H constate l'absence de F à l'heure habituelle. |
| J11, 18 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J11, 19 h | C | C arrive à flat_c à 19 h. |
| J11, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J11, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J11, 19 h | F | F quitte garden à 19 h. |
| J11, 19 h | A | A quitte garden à 19 h. |
| J11, 19 h | H | H prend son repas à family_home. |
| J11, 19 h | C | C prend son repas à flat_c. |
| J11, 19 h | E1 | E1 prend son repas à family_home. |
| J11, 19 h | E2 | E2 prend son repas à family_home. |
| J11, 20 h | F | F arrive à family_home à 20 h. |
| J11, 20 h | A | A arrive à flat_a à 20 h. |
| J12, 01 h | F | Les provisions de F arrivent après transport. |
| J12, 01 h | H | Les provisions de H arrivent après transport. |
| J12, 01 h | A | Les provisions de A arrivent après transport. |
| J12, 01 h | C | Les provisions de C arrivent après transport. |
| J12, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J12, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J12, 06 h | H | H choisit check_exit à partir de ses observations. |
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
| J12, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J12, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J12, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J12, 16 h | F | F quitte studio à 16 h. |
| J12, 16 h | H | H quitte administration à 16 h. |
| J12, 16 h | A | A quitte studio à 16 h. |
| J12, 17 h | F | F arrive à garden à 17 h. |
| J12, 17 h | H | H arrive à studio à 17 h. |
| J12, 17 h | A | A arrive à garden à 17 h. |
| J12, 17 h | H | H attend à la sortie ; ne la voit pas. |
| J12, 17 h | C | C répond sur un départ qu'il a observé. |
| J12, 17 h | F | F et A passent un moment ensemble. |
| J12, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J12, 18 h | H | C rapporte avoir vu F partir à 16 h. |
| J12, 18 h | C | C quitte studio à 18 h. |
| J12, 18 h | E1 | E1 quitte school à 18 h. |
| J12, 18 h | E2 | E2 quitte school à 18 h. |
| J12, 19 h | C | C arrive à flat_c à 19 h. |
| J12, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J12, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J12, 19 h | F | F quitte garden à 19 h. |
| J12, 19 h | A | A quitte garden à 19 h. |
| J12, 19 h | C | C prend son repas à flat_c. |
| J12, 19 h | E1 | E1 prend son repas à family_home. |
| J12, 19 h | E2 | E2 prend son repas à family_home. |
| J12, 19 h | E1 | E1 attend un adulte au domicile. |
| J12, 19 h | E2 | E2 attend un adulte au domicile. |
| J12, 20 h | F | F arrive à family_home à 20 h. |
| J12, 20 h | A | A arrive à flat_a à 20 h. |
| J12, 20 h | H | H quitte studio à 20 h. |
| J12, 21 h | H | H arrive à family_home à 21 h. |
| J13, 01 h | F | Les provisions de F arrivent après transport. |
| J13, 01 h | H | Les provisions de H arrivent après transport. |
| J13, 01 h | A | Les provisions de A arrivent après transport. |
| J13, 01 h | C | Les provisions de C arrivent après transport. |
| J13, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J13, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J13, 06 h | H | H choisit ask à partir de ses observations. |
| J13, 06 h | H | H demande à F d'expliquer ses horaires. |
| J13, 07 h | F | F déclare terminer le travail à 18 h. |
| J13, 07 h | F | F prend son repas à family_home. |
| J13, 07 h | H | H prend son repas à family_home. |
| J13, 07 h | A | A prend son repas à flat_a. |
| J13, 07 h | C | C prend son repas à flat_c. |
| J13, 07 h | E1 | E1 prend son repas à family_home. |
| J13, 07 h | E2 | E2 prend son repas à family_home. |
| J13, 08 h | H | F dit à H terminer le travail à 18 h. |
| J13, 08 h | H | H s'attend désormais à ce que F termine le travail à 18 h, d'après sa déclaration reçue. |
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
| J14, 06 h | H | H choisit follow à partir de ses observations. |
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
| J15, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J15, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J15, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J15, 15 h | H | H quitte administration à 15 h. |
| J15, 16 h | H | H arrive à studio à 16 h. |
| J15, 16 h | F | F quitte studio à 16 h. |
| J15, 16 h | H | H voit F partir. |
| J15, 16 h | H | H quitte studio à 16 h. |
| J15, 16 h | A | A quitte studio à 16 h. |
| J15, 17 h | F | F arrive à garden à 17 h. |
| J15, 17 h | H | H arrive à garden à 17 h. |
| J15, 17 h | A | A arrive à garden à 17 h. |
| J15, 17 h | F | F et A passent un moment ensemble. |
| J15, 17 h | H | H voit un geste intime entre F et A. |
| J15, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J15, 18 h | C | C quitte studio à 18 h. |
| J15, 18 h | E1 | E1 quitte school à 18 h. |
| J15, 18 h | E2 | E2 quitte school à 18 h. |
| J15, 19 h | C | C arrive à flat_c à 19 h. |
| J15, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J15, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J15, 19 h | F | F quitte garden à 19 h. |
| J15, 19 h | H | H voit F partir. |
| J15, 19 h | H | H quitte garden à 19 h. |
| J15, 19 h | A | A quitte garden à 19 h. |
| J15, 19 h | C | C prend son repas à flat_c. |
| J15, 19 h | E1 | E1 prend son repas à family_home. |
| J15, 19 h | E2 | E2 prend son repas à family_home. |
| J15, 19 h | E1 | E1 attend un adulte au domicile. |
| J15, 19 h | E2 | E2 attend un adulte au domicile. |
| J15, 20 h | F | F arrive à family_home à 20 h. |
| J15, 20 h | H | H arrive à family_home à 20 h. |
| J15, 20 h | A | A arrive à flat_a à 20 h. |
| J16, 01 h | F | Les provisions de F arrivent après transport. |
| J16, 01 h | H | Les provisions de H arrivent après transport. |
| J16, 01 h | A | Les provisions de A arrivent après transport. |
| J16, 01 h | C | Les provisions de C arrivent après transport. |
| J16, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J16, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J16, 06 h | H | H choisit confront à partir de ses observations. |
| J16, 06 h | H | H confronte F à ce qu’il a observé. |
| J16, 06 h | H | H choisit une négociation. |
| J16, 06 h | E1 | E1 entend une dispute entre adultes. |
| J16, 06 h | E2 | E2 entend une dispute entre adultes. |
| J16, 07 h | F | F accepte de réserver une soirée familiale. |
| J16, 07 h | H | H quitte family_home à 7 h. |
| J16, 07 h | F | F prend son repas à family_home. |
| J16, 07 h | A | A prend son repas à flat_a. |
| J16, 07 h | C | C prend son repas à flat_c. |
| J16, 07 h | E1 | E1 prend son repas à family_home. |
| J16, 07 h | E2 | E2 prend son repas à family_home. |
| J16, 08 h | H | H arrive à administration à 8 h. |
| J16, 08 h | H | F répond à la proposition de soirée familiale. |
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
| J16, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J16, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J16, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J16, 16 h | F | F quitte studio à 16 h. |
| J16, 16 h | A | A quitte studio à 16 h. |
| J16, 17 h | F | F arrive à garden à 17 h. |
| J16, 17 h | A | A arrive à garden à 17 h. |
| J16, 17 h | H | H quitte administration à 17 h. |
| J16, 17 h | F | F et A passent un moment ensemble. |
| J16, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J16, 18 h | H | H arrive à family_home à 18 h. |
| J16, 18 h | C | C quitte studio à 18 h. |
| J16, 18 h | E1 | E1 quitte school à 18 h. |
| J16, 18 h | E2 | E2 quitte school à 18 h. |
| J16, 19 h | C | C arrive à flat_c à 19 h. |
| J16, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J16, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J16, 19 h | F | F quitte garden à 19 h. |
| J16, 19 h | A | A quitte garden à 19 h. |
| J16, 19 h | H | H prend son repas à family_home. |
| J16, 19 h | C | C prend son repas à flat_c. |
| J16, 19 h | E1 | E1 prend son repas à family_home. |
| J16, 19 h | E2 | E2 prend son repas à family_home. |
| J16, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J16, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J16, 20 h | F | F arrive à family_home à 20 h. |
| J16, 20 h | A | A arrive à flat_a à 20 h. |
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
| J17, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J17, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J17, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J17, 16 h | F | F quitte studio à 16 h. |
| J17, 16 h | A | A quitte studio à 16 h. |
| J17, 17 h | F | F arrive à garden à 17 h. |
| J17, 17 h | A | A arrive à garden à 17 h. |
| J17, 17 h | H | H quitte administration à 17 h. |
| J17, 17 h | F | F et A passent un moment ensemble. |
| J17, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J17, 18 h | H | H arrive à family_home à 18 h. |
| J17, 18 h | C | C quitte studio à 18 h. |
| J17, 18 h | E1 | E1 quitte school à 18 h. |
| J17, 18 h | E2 | E2 quitte school à 18 h. |
| J17, 19 h | C | C arrive à flat_c à 19 h. |
| J17, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J17, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J17, 19 h | F | F quitte garden à 19 h. |
| J17, 19 h | A | A quitte garden à 19 h. |
| J17, 19 h | H | H prend son repas à family_home. |
| J17, 19 h | C | C prend son repas à flat_c. |
| J17, 19 h | E1 | E1 prend son repas à family_home. |
| J17, 19 h | E2 | E2 prend son repas à family_home. |
| J17, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J17, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J17, 19 h | H | H constate que la soirée promise est manquée. |
| J17, 20 h | F | F arrive à family_home à 20 h. |
| J17, 20 h | A | A arrive à flat_a à 20 h. |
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
| J18, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J18, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J18, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J18, 16 h | F | F quitte studio à 16 h. |
| J18, 16 h | A | A quitte studio à 16 h. |
| J18, 17 h | F | F arrive à garden à 17 h. |
| J18, 17 h | A | A arrive à garden à 17 h. |
| J18, 17 h | H | H quitte administration à 17 h. |
| J18, 17 h | F | F et A passent un moment ensemble. |
| J18, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J18, 18 h | H | H arrive à family_home à 18 h. |
| J18, 18 h | C | C quitte studio à 18 h. |
| J18, 18 h | E1 | E1 quitte school à 18 h. |
| J18, 18 h | E2 | E2 quitte school à 18 h. |
| J18, 19 h | C | C arrive à flat_c à 19 h. |
| J18, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J18, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J18, 19 h | F | F quitte garden à 19 h. |
| J18, 19 h | A | A quitte garden à 19 h. |
| J18, 19 h | H | H prend son repas à family_home. |
| J18, 19 h | C | C prend son repas à flat_c. |
| J18, 19 h | E1 | E1 prend son repas à family_home. |
| J18, 19 h | E2 | E2 prend son repas à family_home. |
| J18, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J18, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J18, 20 h | F | F arrive à family_home à 20 h. |
| J18, 20 h | A | A arrive à flat_a à 20 h. |
| J19, 01 h | F | Les provisions de F arrivent après transport. |
| J19, 01 h | H | Les provisions de H arrivent après transport. |
| J19, 01 h | A | Les provisions de A arrivent après transport. |
| J19, 01 h | C | Les provisions de C arrivent après transport. |
| J19, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J19, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J19, 06 h | H | H choisit confront à partir de ses observations. |
| J19, 06 h | H | H confronte F à ce qu’il a observé. |
| J19, 06 h | H | H choisit une négociation. |
| J19, 06 h | E1 | E1 entend une dispute entre adultes. |
| J19, 06 h | E2 | E2 entend une dispute entre adultes. |
| J19, 07 h | F | F accepte de réserver une soirée familiale. |
| J19, 07 h | H | H quitte family_home à 7 h. |
| J19, 07 h | F | F prend son repas à family_home. |
| J19, 07 h | A | A prend son repas à flat_a. |
| J19, 07 h | C | C prend son repas à flat_c. |
| J19, 07 h | E1 | E1 prend son repas à family_home. |
| J19, 07 h | E2 | E2 prend son repas à family_home. |
| J19, 08 h | H | H arrive à administration à 8 h. |
| J19, 08 h | H | F répond à la proposition de soirée familiale. |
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
| J19, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J19, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J19, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J19, 16 h | F | F quitte studio à 16 h. |
| J19, 16 h | A | A quitte studio à 16 h. |
| J19, 17 h | F | F arrive à garden à 17 h. |
| J19, 17 h | A | A arrive à garden à 17 h. |
| J19, 17 h | H | H quitte administration à 17 h. |
| J19, 17 h | F | F et A passent un moment ensemble. |
| J19, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J19, 18 h | H | H arrive à family_home à 18 h. |
| J19, 18 h | C | C quitte studio à 18 h. |
| J19, 18 h | E1 | E1 quitte school à 18 h. |
| J19, 18 h | E2 | E2 quitte school à 18 h. |
| J19, 19 h | C | C arrive à flat_c à 19 h. |
| J19, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J19, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J19, 19 h | F | F quitte garden à 19 h. |
| J19, 19 h | A | A quitte garden à 19 h. |
| J19, 19 h | H | H prend son repas à family_home. |
| J19, 19 h | C | C prend son repas à flat_c. |
| J19, 19 h | E1 | E1 prend son repas à family_home. |
| J19, 19 h | E2 | E2 prend son repas à family_home. |
| J19, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J19, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J19, 20 h | F | F arrive à family_home à 20 h. |
| J19, 20 h | A | A arrive à flat_a à 20 h. |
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
| J20, 19 h | H | H constate que la soirée promise est tenue. |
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
| J22, 06 h | H | H choisit confront à partir de ses observations. |
| J22, 06 h | H | H confronte F à ce qu’il a observé. |
| J22, 06 h | H | H choisit une négociation. |
| J22, 06 h | E1 | E1 entend une dispute entre adultes. |
| J22, 06 h | E2 | E2 entend une dispute entre adultes. |
| J22, 07 h | F | F accepte de réserver une soirée familiale. |
| J22, 07 h | H | H quitte family_home à 7 h. |
| J22, 07 h | F | F prend son repas à family_home. |
| J22, 07 h | A | A prend son repas à flat_a. |
| J22, 07 h | C | C prend son repas à flat_c. |
| J22, 07 h | E1 | E1 prend son repas à family_home. |
| J22, 07 h | E2 | E2 prend son repas à family_home. |
| J22, 08 h | H | H arrive à administration à 8 h. |
| J22, 08 h | H | F répond à la proposition de soirée familiale. |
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
| J22, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J22, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J22, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J22, 16 h | F | F quitte studio à 16 h. |
| J22, 16 h | A | A quitte studio à 16 h. |
| J22, 17 h | F | F arrive à garden à 17 h. |
| J22, 17 h | A | A arrive à garden à 17 h. |
| J22, 17 h | H | H quitte administration à 17 h. |
| J22, 17 h | F | F et A passent un moment ensemble. |
| J22, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J22, 18 h | H | H arrive à family_home à 18 h. |
| J22, 18 h | C | C quitte studio à 18 h. |
| J22, 18 h | E1 | E1 quitte school à 18 h. |
| J22, 18 h | E2 | E2 quitte school à 18 h. |
| J22, 19 h | C | C arrive à flat_c à 19 h. |
| J22, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J22, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J22, 19 h | F | F quitte garden à 19 h. |
| J22, 19 h | A | A quitte garden à 19 h. |
| J22, 19 h | H | H prend son repas à family_home. |
| J22, 19 h | C | C prend son repas à flat_c. |
| J22, 19 h | E1 | E1 prend son repas à family_home. |
| J22, 19 h | E2 | E2 prend son repas à family_home. |
| J22, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J22, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J22, 20 h | F | F arrive à family_home à 20 h. |
| J22, 20 h | A | A arrive à flat_a à 20 h. |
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
| J23, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J23, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J23, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J23, 16 h | F | F quitte studio à 16 h. |
| J23, 16 h | A | A quitte studio à 16 h. |
| J23, 17 h | F | F arrive à garden à 17 h. |
| J23, 17 h | A | A arrive à garden à 17 h. |
| J23, 17 h | H | H quitte administration à 17 h. |
| J23, 17 h | F | F et A passent un moment ensemble. |
| J23, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J23, 18 h | H | H arrive à family_home à 18 h. |
| J23, 18 h | C | C quitte studio à 18 h. |
| J23, 18 h | E1 | E1 quitte school à 18 h. |
| J23, 18 h | E2 | E2 quitte school à 18 h. |
| J23, 19 h | C | C arrive à flat_c à 19 h. |
| J23, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J23, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J23, 19 h | F | F quitte garden à 19 h. |
| J23, 19 h | A | A quitte garden à 19 h. |
| J23, 19 h | H | H prend son repas à family_home. |
| J23, 19 h | C | C prend son repas à flat_c. |
| J23, 19 h | E1 | E1 prend son repas à family_home. |
| J23, 19 h | E2 | E2 prend son repas à family_home. |
| J23, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J23, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J23, 19 h | H | H constate que la soirée promise est manquée. |
| J23, 20 h | F | F arrive à family_home à 20 h. |
| J23, 20 h | A | A arrive à flat_a à 20 h. |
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
| J24, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J24, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J24, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J24, 16 h | F | F quitte studio à 16 h. |
| J24, 16 h | A | A quitte studio à 16 h. |
| J24, 17 h | F | F arrive à garden à 17 h. |
| J24, 17 h | A | A arrive à garden à 17 h. |
| J24, 17 h | H | H quitte administration à 17 h. |
| J24, 17 h | F | F et A passent un moment ensemble. |
| J24, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J24, 18 h | H | H arrive à family_home à 18 h. |
| J24, 18 h | C | C quitte studio à 18 h. |
| J24, 18 h | E1 | E1 quitte school à 18 h. |
| J24, 18 h | E2 | E2 quitte school à 18 h. |
| J24, 19 h | C | C arrive à flat_c à 19 h. |
| J24, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J24, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J24, 19 h | F | F quitte garden à 19 h. |
| J24, 19 h | A | A quitte garden à 19 h. |
| J24, 19 h | H | H prend son repas à family_home. |
| J24, 19 h | C | C prend son repas à flat_c. |
| J24, 19 h | E1 | E1 prend son repas à family_home. |
| J24, 19 h | E2 | E2 prend son repas à family_home. |
| J24, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J24, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J24, 20 h | F | F arrive à family_home à 20 h. |
| J24, 20 h | A | A arrive à flat_a à 20 h. |
| J25, 01 h | F | Les provisions de F arrivent après transport. |
| J25, 01 h | H | Les provisions de H arrivent après transport. |
| J25, 01 h | A | Les provisions de A arrivent après transport. |
| J25, 01 h | C | Les provisions de C arrivent après transport. |
| J25, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J25, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J25, 06 h | H | H choisit confront à partir de ses observations. |
| J25, 06 h | H | H confronte F à ce qu’il a observé. |
| J25, 06 h | H | H choisit une négociation. |
| J25, 06 h | E1 | E1 entend une dispute entre adultes. |
| J25, 06 h | E2 | E2 entend une dispute entre adultes. |
| J25, 07 h | F | F accepte de réserver une soirée familiale. |
| J25, 07 h | H | H quitte family_home à 7 h. |
| J25, 07 h | F | F prend son repas à family_home. |
| J25, 07 h | A | A prend son repas à flat_a. |
| J25, 07 h | C | C prend son repas à flat_c. |
| J25, 07 h | E1 | E1 prend son repas à family_home. |
| J25, 07 h | E2 | E2 prend son repas à family_home. |
| J25, 08 h | H | H arrive à administration à 8 h. |
| J25, 08 h | H | F répond à la proposition de soirée familiale. |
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
| J25, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J25, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J25, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J25, 16 h | F | F quitte studio à 16 h. |
| J25, 16 h | A | A quitte studio à 16 h. |
| J25, 17 h | F | F arrive à garden à 17 h. |
| J25, 17 h | A | A arrive à garden à 17 h. |
| J25, 17 h | H | H quitte administration à 17 h. |
| J25, 17 h | F | F et A passent un moment ensemble. |
| J25, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J25, 18 h | H | H arrive à family_home à 18 h. |
| J25, 18 h | C | C quitte studio à 18 h. |
| J25, 18 h | E1 | E1 quitte school à 18 h. |
| J25, 18 h | E2 | E2 quitte school à 18 h. |
| J25, 19 h | C | C arrive à flat_c à 19 h. |
| J25, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J25, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J25, 19 h | F | F quitte garden à 19 h. |
| J25, 19 h | A | A quitte garden à 19 h. |
| J25, 19 h | H | H prend son repas à family_home. |
| J25, 19 h | C | C prend son repas à flat_c. |
| J25, 19 h | E1 | E1 prend son repas à family_home. |
| J25, 19 h | E2 | E2 prend son repas à family_home. |
| J25, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J25, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J25, 20 h | F | F arrive à family_home à 20 h. |
| J25, 20 h | A | A arrive à flat_a à 20 h. |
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
| J26, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J26, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J26, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J26, 16 h | F | F quitte studio à 16 h. |
| J26, 16 h | A | A quitte studio à 16 h. |
| J26, 17 h | F | F arrive à garden à 17 h. |
| J26, 17 h | A | A arrive à garden à 17 h. |
| J26, 17 h | H | H quitte administration à 17 h. |
| J26, 17 h | F | F et A passent un moment ensemble. |
| J26, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J26, 18 h | H | H arrive à family_home à 18 h. |
| J26, 18 h | C | C quitte studio à 18 h. |
| J26, 18 h | E1 | E1 quitte school à 18 h. |
| J26, 18 h | E2 | E2 quitte school à 18 h. |
| J26, 19 h | C | C arrive à flat_c à 19 h. |
| J26, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J26, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J26, 19 h | F | F quitte garden à 19 h. |
| J26, 19 h | A | A quitte garden à 19 h. |
| J26, 19 h | H | H prend son repas à family_home. |
| J26, 19 h | C | C prend son repas à flat_c. |
| J26, 19 h | E1 | E1 prend son repas à family_home. |
| J26, 19 h | E2 | E2 prend son repas à family_home. |
| J26, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J26, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J26, 19 h | H | H constate que la soirée promise est manquée. |
| J26, 20 h | F | F arrive à family_home à 20 h. |
| J26, 20 h | A | A arrive à flat_a à 20 h. |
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
| J28, 01 h | A | Les provisions de A arrivent après transport. |
| J28, 01 h | C | Les provisions de C arrivent après transport. |
| J28, 01 h | E1 | Les provisions de E1 arrivent après transport. |
| J28, 01 h | E2 | Les provisions de E2 arrivent après transport. |
| J28, 06 h | H | H choisit confront à partir de ses observations. |
| J28, 06 h | H | H confronte F à ce qu’il a observé. |
| J28, 06 h | H | H choisit une négociation. |
| J28, 06 h | E1 | E1 entend une dispute entre adultes. |
| J28, 06 h | E2 | E2 entend une dispute entre adultes. |
| J28, 07 h | F | F accepte de réserver une soirée familiale. |
| J28, 07 h | F | F prend son repas à family_home. |
| J28, 07 h | H | H prend son repas à family_home. |
| J28, 07 h | A | A prend son repas à flat_a. |
| J28, 07 h | C | C prend son repas à flat_c. |
| J28, 07 h | E1 | E1 prend son repas à family_home. |
| J28, 07 h | E2 | E2 prend son repas à family_home. |
| J28, 08 h | H | F répond à la proposition de soirée familiale. |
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
| J29, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J29, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J29, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J29, 16 h | F | F quitte studio à 16 h. |
| J29, 16 h | A | A quitte studio à 16 h. |
| J29, 17 h | F | F arrive à garden à 17 h. |
| J29, 17 h | A | A arrive à garden à 17 h. |
| J29, 17 h | H | H quitte administration à 17 h. |
| J29, 17 h | F | F et A passent un moment ensemble. |
| J29, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J29, 18 h | H | H arrive à family_home à 18 h. |
| J29, 18 h | C | C quitte studio à 18 h. |
| J29, 18 h | E1 | E1 quitte school à 18 h. |
| J29, 18 h | E2 | E2 quitte school à 18 h. |
| J29, 19 h | C | C arrive à flat_c à 19 h. |
| J29, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J29, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J29, 19 h | F | F quitte garden à 19 h. |
| J29, 19 h | A | A quitte garden à 19 h. |
| J29, 19 h | H | H prend son repas à family_home. |
| J29, 19 h | C | C prend son repas à flat_c. |
| J29, 19 h | E1 | E1 prend son repas à family_home. |
| J29, 19 h | E2 | E2 prend son repas à family_home. |
| J29, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J29, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J29, 19 h | H | H constate que la soirée promise est manquée. |
| J29, 20 h | F | F arrive à family_home à 20 h. |
| J29, 20 h | A | A arrive à flat_a à 20 h. |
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
| J30, 14 h | F | F choisit de rencontrer A après avoir comparé ses engagements. |
| J30, 14 h | A | A choisit de rencontrer F après avoir comparé ses engagements. |
| J30, 14 h | F | F et A conviennent d'un rendez-vous à 17 h. |
| J30, 16 h | F | F quitte studio à 16 h. |
| J30, 16 h | A | A quitte studio à 16 h. |
| J30, 17 h | F | F arrive à garden à 17 h. |
| J30, 17 h | A | A arrive à garden à 17 h. |
| J30, 17 h | H | H quitte administration à 17 h. |
| J30, 17 h | F | F et A passent un moment ensemble. |
| J30, 17 h | F | F choisit conceal en tenant compte du foyer et de ses autres liens. |
| J30, 18 h | H | H arrive à family_home à 18 h. |
| J30, 18 h | C | C quitte studio à 18 h. |
| J30, 18 h | E1 | E1 quitte school à 18 h. |
| J30, 18 h | E2 | E2 quitte school à 18 h. |
| J30, 19 h | C | C arrive à flat_c à 19 h. |
| J30, 19 h | E1 | E1 arrive à family_home à 19 h. |
| J30, 19 h | E2 | E2 arrive à family_home à 19 h. |
| J30, 19 h | F | F quitte garden à 19 h. |
| J30, 19 h | A | A quitte garden à 19 h. |
| J30, 19 h | H | H prend son repas à family_home. |
| J30, 19 h | C | C prend son repas à flat_c. |
| J30, 19 h | E1 | E1 prend son repas à family_home. |
| J30, 19 h | E2 | E2 prend son repas à family_home. |
| J30, 19 h | H | H constate l'absence de F à l'heure habituelle. |
| J30, 19 h | H | F n'est pas rentré à l'heure habituelle ; la raison reste inconnue. |
| J30, 20 h | F | F arrive à family_home à 20 h. |
| J30, 20 h | A | A arrive à flat_a à 20 h. |

Le lecteur HTML permet de sélectionner un point de vue et d'inspecter les données et causes enregistrées. Les JSON des observations sont les projections effectivement produites par le moteur.
