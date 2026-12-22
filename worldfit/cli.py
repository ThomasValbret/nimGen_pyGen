from __future__ import annotations
import argparse
import json
from pathlib import Path
from .runtime import evaluate,decimal_text,ratio,sample_table

def json_argument(value):
    """Accept inline JSON or an explicit @file path for larger typed inputs."""
    return json.loads(Path(value[1:]).read_text(encoding='utf-8')) if value.startswith('@') else json.loads(value)

def main(argv=None):
    p=argparse.ArgumentParser(description='Atelier local : calibrer une sortie, simuler les individus, vérifier les interactions et exporter.')
    sub=p.add_subparsers(dest='command',required=True)
    runp=sub.add_parser('run',help='Exécuter le lot empirique fourni et compiler le statut des 158 items')
    runp.add_argument('--data');runp.add_argument('--output');runp.add_argument('--jobs-dir',help='Répertoire de nouvelles fiches de sortie JSON à traiter automatiquement')
    fitp=sub.add_parser('fit',help='Ajuster une seule sortie ; les autres modèles sont conservés')
    fitp.add_argument('job');fitp.add_argument('--data',required=True);fitp.add_argument('--output',required=True);fitp.add_argument('--lower-model')
    evalp=sub.add_parser('evaluate',help='Évaluer exactement un modèle exporté sans dépendance scientifique')
    evalp.add_argument('model');evalp.add_argument('--values',required=True,help='Objet JSON des entrées dans les unités du modèle')
    sp=sub.add_parser('sample',help='Tirage conditionnel reproductible depuis une table exportée')
    sp.add_argument('model');sp.add_argument('--context',required=True);sp.add_argument('--seed',required=True);sp.add_argument('--entity',required=True);sp.add_argument('--phenomenon',required=True);sp.add_argument('--occurrence',default='0')
    ap=sub.add_parser('audit',help='Vérifier le paquet, exécuter les cas de contrat et produire la file des relations non résolues')
    ap.add_argument('--data');ap.add_argument('--output')
    cp=sub.add_parser('compile',help='Régénérer les 158 fiches depuis les choix sémantiques versionnés')
    cp.add_argument('--data')
    kp=sub.add_parser('kernel',help='Exécuter un opérateur mathématique avec ses entrées et paramètres explicites')
    kp.add_argument('id');kp.add_argument('--inputs',required=True);kp.add_argument('--params',default='{}')
    ip=sub.add_parser('item',help='Exécuter le kernel et la requête définis par une fiche du catalogue')
    ip.add_argument('id');ip.add_argument('--inputs',required=True);ip.add_argument('--params');ip.add_argument('--data')
    sim=sub.add_parser('simulate',help='Faire évoluer le modèle de jeu individuel et exporter le livre, les états et les événements')
    sim.add_argument('--seed',default='village-a');sim.add_argument('--population',type=int,default=40)
    sim.add_argument('--steps',type=int,default=168,help='Nombre de pas horaires simulés')
    sim.add_argument('--scenario',default='village');sim.add_argument('--actions',default='[]',help='Liste JSON ou @fichier des interventions')
    sim.add_argument('--parameters',help='Paramètres de prototype JSON ou @fichier')
    sim.add_argument('--sample-every',type=int,default=6);sim.add_argument('--output',default='results/game/manual')
    campaign=sub.add_parser('campaign',help='Exécuter les comparaisons contrefactuelles sur plusieurs graines avec le simulateur raccordé')
    campaign.add_argument('--seeds',default='village-a,village-b,village-c')
    campaign.add_argument('--population',type=int,default=40);campaign.add_argument('--steps',type=int,default=168)
    campaign.add_argument('--output',default='results/game')
    links=sub.add_parser('links',help='Exporter les 158 liaisons du modèle de jeu avec leurs limites explicites')
    links.add_argument('--output',default='results/game/individual_links.json')
    chronicle=sub.add_parser('chronicle',help='Simuler horaires, relations adressées, observations et enquêtes ; exporter un lecteur causal')
    chronicle.add_argument('--seed',default='foyer-a');chronicle.add_argument('--days',type=int,default=30)
    chronicle.add_argument('--config',help='Configuration de foyer JSON ou @fichier')
    chronicle.add_argument('--parameters',help='Paramètres sociaux de jeu JSON ou @fichier')
    chronicle.add_argument('--actions',default='[]',help='Interventions JSON ou @fichier')
    chronicle.add_argument('--output',default='results/social/manual')
    town=sub.add_parser('town',help='Simuler une ville procédurale avec économie, objets, relations et déplacements')
    town.add_argument('--seed',default='town-a');town.add_argument('--population',type=int,default=166)
    town.add_argument('--days',type=int,default=30);town.add_argument('--output',default='results/town/manual')
    town.add_argument('--actions',default='[]');town.add_argument('--parameters')
    play = sub.add_parser('play', help='Jouer dans un foyer et reprendre une sauvegarde locale')
    play.add_argument('--db', required=True, help='Fichier SQLite de la partie')
    play.add_argument('--seed', default='foyer-a', help='Graine du foyer')
    play.add_argument('--port', type=int, default=8765, help='Port local (0 pour un port libre)')
    play.add_argument('--resume', action='store_true', help='Reprendre avec la graine enregistrée')
    args=p.parse_args(argv)
    if args.command=='run':
        from .pipeline import run
        s=run(args.data,args.output,args.jobs_dir)
        failures=len(s['job_failures'])
        print(json.dumps({'status':'FITTING_BATCH_PARTIAL' if failures else 'FITTING_BATCH_COMPLETE','rejected_or_blocked_fitting_jobs':failures,'model_count':s['manifest']['model_count'],'fitted_output_count':s['manifest']['fitted_output_count'],'published_equations_executed':s['manifest']['published_equations_executed'],'conditional_tables_compiled':s['manifest']['conditional_tables_compiled'],'output':str(Path(args.output or 'results').resolve())},ensure_ascii=False,indent=2))
        if failures:raise SystemExit(2)
    elif args.command=='fit':
        from .pipeline import refit_one,read_json
        m,r=refit_one(read_json(args.job),args.data,args.output,read_json(args.lower_model) if args.lower_model else None)
        print(json.dumps({'id':m['id'],'status':r['status'],'test':r['test'],'stale_dependents':r['stale_dependents']},ensure_ascii=False,indent=2))
    elif args.command=='evaluate':
        m=json.loads(Path(args.model).read_text());v=evaluate(m,json_argument(args.values))
        print(json.dumps({'exact':ratio(v),'decimal':decimal_text(v),'unit':m['output_unit']},ensure_ascii=False))
    elif args.command=='sample':
        m=json.loads(Path(args.model).read_text())
        print(json.dumps({'category':sample_table(m,args.context,args.seed,args.entity,args.phenomenon,args.occurrence),'usage':m.get('usage')},ensure_ascii=False))
    elif args.command=='audit':
        from .catalogue import audit_bundle
        result=audit_bundle(args.data,args.output)
        print(json.dumps({k:v for k,v in result.items() if k!='checks'},ensure_ascii=False,indent=2))
        if result['software_contract_status']!='PASS':raise SystemExit(1)
    elif args.command=='compile':
        from .catalogue import compile_inputs
        result=compile_inputs(args.data)
        print(json.dumps({k:result[k] for k in ['item_count','kernel_count','counts','blocked_item_count','fixture_count','fixture_status','overall_contract_gate']},ensure_ascii=False,indent=2))
    elif args.command=='kernel':
        from .kernels import run_kernel
        print(json.dumps(run_kernel(args.id,json_argument(args.inputs),json_argument(args.params)),ensure_ascii=False,indent=2))
    elif args.command=='item':
        from .catalogue import execute_catalogue_item
        result=execute_catalogue_item(args.id,json_argument(args.inputs),json_argument(args.params) if args.params else None,args.data)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    elif args.command=='simulate':
        from .game_campaign import simulate_to_directory
        result=simulate_to_directory(args.output,seed=args.seed,steps=args.steps,population=args.population,
            scenario=args.scenario,actions=json_argument(args.actions),sample_every=args.sample_every,
            parameters=json_argument(args.parameters) if args.parameters else None)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    elif args.command=='campaign':
        from .game_campaign import run_campaign
        result=run_campaign(args.output,[s for s in args.seeds.split(',') if s],args.population,args.steps)
        print(json.dumps({key:result[key] for key in ['status','scope','world_status','seeds','population_per_run',
            'baseline_hours_per_seed','checks_passed','checks_total','counterfactual_count','exposed_item_count',
            'items_without_change_witness_in_this_campaign','elapsed_seconds_observed']},ensure_ascii=False,indent=2))
        if result['status']!='PASS':raise SystemExit(1)
    elif args.command=='links':
        from .game_links import export_registry
        export_registry(args.output)
        print(json.dumps({'status':'EXPORTED','output':str(Path(args.output).resolve())},ensure_ascii=False))
    elif args.command=='chronicle':
        from .social_report import simulate_social_to_directory
        result=simulate_social_to_directory(args.output,seed=args.seed,days=args.days,
            actions=json_argument(args.actions),config=json_argument(args.config) if args.config else None,
            parameters=json_argument(args.parameters) if args.parameters else None)
        print(json.dumps(result,ensure_ascii=False,indent=2))


    elif args.command=='town':
        from .town_life import simulate_town
        result=simulate_town(args.output,seed=args.seed,population=args.population,days=args.days,
            actions=json_argument(args.actions),
            parameters=json_argument(args.parameters) if args.parameters else None)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    elif args.command == 'play':
        from .play import launch
        if not 0 <= args.port <= 65535:
            p.error('--port doit être compris entre 0 et 65535')
        launch(args.db, args.seed, args.port, args.resume)
