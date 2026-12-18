# P02 — sous-compilation historique vérifiée

G2 PARTIAL. Les données originales du catalogue, les 197 déclarations et le registre individuel complet sont préservés. Le graphe documentaire de 5153 participations n'entre pas dans les SCC. Les 158 fiches sont identiques aux deux parties Notion et au blob Git. Les quatre AUDIT ne sont pas des mécanismes. Aucun nouveau D, aucune fusion ni sélection finale.

## Comptes

```json
{
  "base_schemas": 693,
  "interaction_declarations": 197,
  "protected_individual": 158,
  "individual_authority": {
    "vue": 93,
    "canonique": 60,
    "instrument": 2,
    "parametre": 3
  },
  "candidates": 967,
  "crosswalk": 1421,
  "mechanism_contracts": 212,
  "matrix_rows": 1272,
  "edges": 7304,
  "edge_types": {
    "participation": 5153,
    "audit_reference": 4,
    "transition_read": 319,
    "initialization": 123,
    "initialization_context": 193,
    "previous_state": 60,
    "projection": 377,
    "compiled_port_read": 425,
    "compiled_dependency": 412,
    "read": 75,
    "write_proposal": 35,
    "design_path": 24,
    "operator_binding": 104
  },
  "documentary_M_participations": 5153,
  "M_variables": 689,
  "unresolved_ports": 0,
  "scc": {
    "structural": {
      "nontrivial_sizes": [
        152
      ],
      "self_loop_count": 6,
      "component_count": 816
    },
    "instantaneous_projection": {
      "nontrivial_sizes": [
        2,
        4,
        26,
        3
      ],
      "self_loop_count": 14,
      "component_count": 936
    },
    "initialization": {
      "nontrivial_sizes": [],
      "self_loop_count": 1,
      "component_count": 967
    }
  }
}
```

Les dépendances structurelles (lectures, projections, écritures proposées, mémoire) sont distinctes des projections instantanées et des initialisations. Un SCC ne prouve ni convergence ni causalité. Les sources complémentaires P00 (1945 occurrences), les recettes et les liens de jeu Git ne figurent pas dans cette sous-compilation locale; elles ne doivent pas être considérées comme rejetées. Les contrats d'autorité/portée, preuves de médiation, tests d'ablation et fermeture des producteurs restent ouverts.
