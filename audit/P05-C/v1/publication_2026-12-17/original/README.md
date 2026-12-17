# Lost Humanity P05-C v1 — PARTIAL

Archive autonome pour les preuves P05-C produites. L'entrée G2 est le snapshot `G2_v2_nimGen_pyGen_94fd654.zip`, SHA-256 dans input_manifest.json. Le rapport pass1 est intact. Ne pas écraser les registres historiques, ni appliquer les recettes de fixture comme lois du jeu.

Rejouer dans un répertoire séparé :

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 pytest
python -B scope_build.py /chemin/vers/nimGen_pyGen-94fd654febe73f0c54c094fbd17e37aec80f8662
python -B campaign.py --g2-root /chemin/vers/nimGen_pyGen-94fd654febe73f0c54c094fbd17e37aec80f8662
python -B counterexamples.py
```

Les temps CPU diffèrent; les sorties numériques sont reproductibles dans le même environnement, pas de D3. Vérifier les fichiers avec `python verify_manifest.py`. Le script de vérification ne réécrit rien. Les données générées ne décrivent aucun humain réel.

Pour le contrôle historique, depuis le snapshot G2 :

```sh
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -B -m pytest -q tests/test_game_contracts.py::GameInformationContracts tests/test_game_contracts.py::GameLinkContracts tests/test_game_contracts.py::GameMeaningContracts::test_attachment_action_can_address_an_object_instead_of_a_person tests/test_game_plasticity.py::AttachmentRateContract tests/test_social_contracts.py::SocialReplayContracts::test_pov_and_summary_reads_do_not_change_the_future tests/test_social_contracts.py::SocialKnowledgeContracts
```
