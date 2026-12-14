import copy
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from worldfit.runtime import ModelError,evaluate,number,ratio,witnesses_hold,sample_table,project_feasible
from worldfit.pipeline import ROOT,read_json,digest,run,fit_job,refit_one,partition,exact_domain_checks,check_witness_contract,default_jobs,job_order


class FrozenRuntimeTests(unittest.TestCase):
    def model(self):
        return {'kind':'rational_regression','inputs':{'x':{'minimum':'0','maximum':'1','unit':'1'},'y':{'minimum':'0','maximum':'1','unit':'1'}},
          'basis':[{'kind':'constant'},{'kind':'linear','feature':'x'},{'kind':'linear','feature':'y'}],
          'coefficients':['49.996','0.002','0.002'],'output_bounds':['0','100'],'output_unit':'score'}

    def test_rounding_can_erase_two_real_effects(self):
        model=self.model()
        witnesses=[
          {'id':'x_effect','kind':'threshold','threshold':'50','before':{'x':0,'y':1},'after':{'x':1,'y':1}},
          {'id':'y_effect','kind':'threshold','threshold':'50','before':{'x':1,'y':0},'after':{'x':1,'y':1}}]
        self.assertTrue(all(x['passed'] for x in witnesses_hold(model,witnesses)))
        rounded=copy.deepcopy(model);rounded['coefficients']=['50','0','0']
        self.assertFalse(any(x['passed'] for x in witnesses_hold(rounded,witnesses)))
        with self.assertRaisesRegex(ModelError,'EXPORT_BREAKS_INCIDENCE'):
            exact_domain_checks(rounded,witnesses=witnesses)

    def test_interior_bound_violation_detected(self):
        model={'kind':'rational_regression','inputs':{'x':{'minimum':'0','maximum':'1','unit':'1'}},
          'basis':[{'kind':'constant'},{'kind':'linear','feature':'x'},{'kind':'hinge','feature':'x','knot':'0.5'}],
          'coefficients':['0','4','-8'],'output_bounds':['0','1'],'output_unit':'1'}
        self.assertEqual(evaluate(model,{'x':0}),0)
        self.assertEqual(evaluate(model,{'x':1}),0)
        with self.assertRaises(ModelError):exact_domain_checks(model)

    def test_extrapolation_and_nonfinite_rejected(self):
        with self.assertRaises(ModelError):evaluate(self.model(),{'x':2,'y':0})
        with self.assertRaises(ModelError):evaluate(self.model(),{'x':'NaN','y':0})

    def test_aliases_do_not_count_as_two_semantic_factors(self):
        job={'emits_observable_event':True,'required_effective_factors':['x','y'],'semantic_factor_ids':{'x':'same','y':'same'}}
        with self.assertRaisesRegex(ValueError,'nonredundant'):check_witness_contract(job)

    def test_no_supported_feasible_outcome_is_not_zero_default(self):
        with self.assertRaises(ModelError):project_feasible({'a':'1','b':'0'},{'a':False,'b':True})

    def test_group_leakage_and_copied_observation_detected(self):
        data=[{'group':'a','split':'train'},{'group':'a','split':'validation'},{'group':'b','split':'test'}]
        with self.assertRaisesRegex(ValueError,'LEAKAGE'):partition(data,'group','split')
        data=[{'group':str(i),'split':s,'observation_uid':uid} for i,s,uid in [(1,'train','copy'),(2,'validation','copy'),(3,'test','new')]]
        with self.assertRaisesRegex(ValueError,'LEAKAGE'):partition(data,'group','split')

    def test_dependency_cycle_rejected(self):
        with self.assertRaisesRegex(ValueError,'cycle'):
            job_order([{'id':'a','lower_quantile_model':'b'},{'id':'b','lower_quantile_model':'a'}])


class FittingIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=TemporaryDirectory();cls.out=Path(cls.temp.name)
        cls.summary=run(ROOT/'data',cls.out)

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def test_actual_evidence_batch_and_quantile_composition(self):
        self.assertEqual(self.summary['manifest']['fitted_output_count'],16)
        self.assertEqual(self.summary['manifest']['model_count'],26)
        self.assertEqual(self.summary['manifest']['rejected_or_blocked_jobs'],[])
        self.assertTrue(all(r['whole_domain_ordered'] for r in self.summary['quantile_composition']))
        self.assertEqual(self.summary['coherence_corrections']['4']['raw_sum'],'249/250')

    def test_same_recipe_produces_identical_frozen_bytes(self):
        before={p.name:digest(p) for p in (self.out/'models').glob('*.json')}
        journal=(self.out/'journal.jsonl').read_bytes()
        run(ROOT/'data',self.out)
        self.assertEqual(before,{p.name:digest(p) for p in (self.out/'models').glob('*.json')})
        self.assertEqual(journal,(self.out/'journal.jsonl').read_bytes())

    def test_one_output_fit_leaves_all_other_outputs_frozen(self):
        with TemporaryDirectory() as d:
            out=Path(d);run(ROOT/'data',out)
            before={p.name:digest(p) for p in (out/'models').glob('*.json')}
            job=next(j for j in default_jobs() if j['id']=='insee1990_mean')
            job=copy.deepcopy(job);job['regularizations']=['0.1']
            fit_job(job,ROOT/'data',out)
            after={p.name:digest(p) for p in (out/'models').glob('*.json')}
            self.assertNotEqual(before['insee1990_mean.json'],after['insee1990_mean.json'])
            self.assertEqual({k:v for k,v in before.items() if k!='insee1990_mean.json'},
                             {k:v for k,v in after.items() if k!='insee1990_mean.json'})

    def test_multivariate_new_relation_fitted_and_labelled_synthetic(self):
        with TemporaryDirectory() as d:
            root=Path(d);data=root/'training.csv'
            with data.open('w',newline='') as f:
                w=csv.writer(f);w.writerow(['group','x','y','value'])
                for i in range(25):
                    x,y=divmod(i,5);w.writerow([i,x,y,5+2*x+3*y])
            job={'id':'synthetic_two_inputs','target':'value','target_scale':'1','data_file':'training.csv','group_field':'group',
              'inputs':{'x':{'minimum':'0','maximum':'4','unit':'1'},'y':{'minimum':'0','maximum':'4','unit':'1'}},
              'output_unit':'test_score','output_bounds':['0','100'],
              'families':[{'kind':'explicit','basis':[{'kind':'constant'},{'kind':'linear','feature':'x'},{'kind':'linear','feature':'y'}]}],
              'regularizations':['0.00000001'],'evidence_kind':'synthetic_known_test_law',
              'usage':'software verification only','forbidden_claims':['empirical_validation']}
            model,report=fit_job(job,root,root/'out')
            self.assertEqual(report['status'],'FITTED_SYNTHETIC')
            self.assertLess(report['test']['rmse'],0.00001)
            self.assertAlmostEqual(float(evaluate(model,{'x':3,'y':2})),17,places=5)

    def test_isolated_refit_marks_descendants_without_retraining(self):
        with TemporaryDirectory() as d:
            out=Path(d);run(ROOT/'data',out)
            before={p.name:digest(p) for p in (out/'models').glob('*.json')}
            prefix=(out/'journal.jsonl').read_bytes()
            job=copy.deepcopy(next(j for j in default_jobs() if j['id']=='insee1990_q10'))
            job['regularizations']=['0.00001']
            model,report=refit_one(job,ROOT/'data',out)
            self.assertIn('insee1990_q90',report['stale_dependents'])
            self.assertNotIn('insee1990_mean',report['stale_dependents'])
            after={p.name:digest(p) for p in (out/'models').glob('*.json')}
            self.assertEqual({k:v for k,v in before.items() if k!='insee1990_q10.json'},
                             {k:v for k,v in after.items() if k!='insee1990_q10.json'})
            manifest=read_json(out/'manifest.json')
            self.assertEqual(manifest['models'][job['id']]['sha256'],after[job['id']+'.json'])
            self.assertEqual(manifest['aggregate_report_status'],'STALE_AFTER_SINGLE_OUTPUT_REFIT')
            self.assertTrue((out/'journal.jsonl').read_bytes().startswith(prefix))
            self.assertTrue(list((out/'history/models').glob('*.json')))
            stale_job=next(j for j in default_jobs() if j['id']=='insee1990_q25')
            with self.assertRaisesRegex(ValueError,'stale'):
                refit_one(stale_job,ROOT/'data',out)
            run(ROOT/'data',out)
            self.assertEqual(read_json(out/'stale_dependencies.json'),{})

    def test_missing_lower_quantile_cannot_bypass_constraint(self):
        job=next(j for j in default_jobs() if j['id']=='insee1990_q20')
        with self.assertRaisesRegex(ValueError,'lower-quantile'):
            fit_job(job,ROOT/'data',self.out)

    def test_seed_replay_cosmetic_name_and_local_intervention(self):
        model=read_json(self.out/'models/path2018_cigarette_endpoint.json')
        context='overall | Overall'
        chosen=None
        for seed in range(100):
            result=sample_table(model,context,seed,'person-uid','phenomenon-uid',0)
            if result.startswith('cigarette_yes'):
                chosen=(seed,result);break
        self.assertIsNotNone(chosen)
        seed,baseline=chosen
        self.assertEqual(baseline,sample_table(model,context,seed,'person-uid','phenomenon-uid',0))
        renamed=copy.deepcopy(model);renamed['display_name']='Cosmetic rename'
        self.assertEqual(baseline,sample_table(renamed,context,seed,'person-uid','phenomenon-uid',0))
        allowed={k:k.startswith('cigarette_no') for k in model['category_order']}
        altered=sample_table(model,context,seed,'person-uid','phenomenon-uid',0,allowed)
        self.assertNotEqual(baseline,altered)
        # This mask tests a declared game feasibility closure, not an empirical price effect.

    def test_missing_region_not_silently_zero(self):
        model=read_json(self.out/'models/income_upward_by_region.json')
        self.assertTrue(model['missing_contexts'])
        with self.assertRaises(ModelError):sample_table(model,'Corse',1,'u','p',0)


if __name__=='__main__':unittest.main()
