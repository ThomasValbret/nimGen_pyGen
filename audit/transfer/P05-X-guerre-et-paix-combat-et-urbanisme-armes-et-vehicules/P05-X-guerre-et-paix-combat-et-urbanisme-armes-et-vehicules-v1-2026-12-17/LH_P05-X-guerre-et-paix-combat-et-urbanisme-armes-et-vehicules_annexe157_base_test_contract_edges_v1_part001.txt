"""Regression tests for the four concrete contract holes found in review."""
import copy
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from worldfit.runtime import ModelError,evaluate,sample_table,project_feasible,witnesses_hold
from worldfit.pipeline import exact_domain_checks,model_constraints,check_witness_contract,basis_for,fit_job,joint_quantile_check,object_digest


class ContractEdgeTests(unittest.TestCase):
    def numeric_model(self):
        return {'kind':'rational_regression',
                'inputs':{'x':{'minimum':'0','maximum':'1'},'y':{'minimum':'0','maximum':'1'}},
                'basis':[{'kind':'constant'},{'kind':'linear','feature':'x'}],
                'coefficients':['0','1'],'output_bounds':['0','1']}

    def witness(self):
        return {'id':'x_effect','kind':'effect','factor':'x','minimum_effect':'1/10',
                'before':{'x':'0','y':'0'},'after':{'x':'1','y':'0'}}

    def test_numeric_category_spike_cannot_receive_a_vertex_certificate(self):
        model={'kind':'rational_regression','inputs':{'x':{'minimum':'0','maximum':'1'}},
               'basis':[{'kind':'category','feature':'x','value':'0.5'}],
               'coefficients':['2'],'output_bounds':['0','1']}
        with self.assertRaisesRegex(ModelError,'categorical input'):
            exact_domain_checks(model)
        with self.assertRaisesRegex(ModelError,'categorical input'):
            evaluate(model,{'x':'0'})

    def test_declared_category_indicator_is_supported(self):
        model={'kind':'rational_regression','inputs':{'colour':{'categories':['red','blue']}},
               'basis':[{'kind':'category','feature':'colour','value':'red'}],
               'coefficients':['1'],'output_bounds':['0','1']}
        self.assertEqual(len(exact_domain_checks(model)['critical_contexts']),2)
        self.assertEqual(evaluate(model,{'colour':'red'}),1)
        self.assertEqual(evaluate(model,{'colour':'blue'}),0)

    def test_product_requires_two_distinct_numeric_inputs(self):
        model=self.numeric_model()
        model['inputs']['y']={'categories':['0','1']}
        for first,second in [('x','y'),('y','x')]:
            with self.subTest(first=first,second=second):
                model['basis']=[{'kind':'product','feature':first,'other_feature':second}]
                model['coefficients']=['1']
                with self.assertRaisesRegex(ModelError,'numeric inputs'):
                    exact_domain_checks(model)
        model=self.numeric_model()
        model['basis']=[{'kind':'product','feature':'x','other_feature':'x'}]
        model['coefficients']=['1']
        with self.assertRaisesRegex(ModelError,'multi-affine'):
            exact_domain_checks(model)

    def test_second_product_scale_must_be_positive(self):
        model=self.numeric_model()
        model['basis']=[{'kind':'product','feature':'x','other_feature':'y','other_scale':'-1'}]
        model['coefficients']=['1']
        with self.assertRaisesRegex(ModelError,'positive'):
            exact_domain_checks(model)

    def test_zero_and_negative_minimum_effect_rejected_before_and_after_fit(self):
        model=self.numeric_model()
        for minimum in ['0','-1']:
            witness=self.witness();witness['minimum_effect']=minimum
            job={'inputs':model['inputs'],'output_bounds':['0','1'],'witnesses':[witness]}
            with self.subTest(minimum=minimum):
                with self.assertRaisesRegex(ModelError,'strictly positive'):
                    model_constraints(job,model['basis'])
                with self.assertRaisesRegex(ModelError,'strictly positive'):
                    witnesses_hold(model,[witness])

    def test_emitter_cannot_certify_zero_effect_for_two_factors(self):
        model=self.numeric_model()
        witnesses=[]
        for factor in ['x','y']:
            w=self.witness();w['factor']=factor;w['id']=factor;w['minimum_effect']='0'
            w['after']={'x':'1' if factor=='x' else '0','y':'1' if factor=='y' else '0'}
            witnesses.append(w)
        job={'inputs':model['inputs'],'emits_observable_event':True,
             'required_effective_factors':['x','y'],'player_entries':['set_x','set_y'],
             'witnesses':witnesses}
        with self.assertRaisesRegex(ModelError,'strictly positive'):
            check_witness_contract(job)

    def test_coupled_closure_is_not_two_local_effective_factors(self):
        model=self.numeric_model()
        witnesses=[]
        for factor in ['x','y']:
            w=self.witness();w.update(id=factor,factor=factor,intervention_closure=['x','y'])
            w['after']={'x':'1','y':'1'};witnesses.append(w)
        # Both numerical effects exist for f=x, but the y witness also changes x.
        self.assertTrue(all(r['passed'] for r in witnesses_hold(model,witnesses)))
        job={'inputs':model['inputs'],'emits_observable_event':True,
             'required_effective_factors':['x','y'],'player_entries':['set_x','set_y'],
             'witnesses':witnesses}
        with self.assertRaisesRegex(ValueError,'exactly the declared factor'):
            check_witness_contract(job)

    def test_unknown_family_cannot_silently_become_linear(self):
        job={'feature':'x','domain':['0','1'],'input_unit':'1'}
        with self.assertRaisesRegex(ValueError,'Unknown model family'):
            basis_for(job,{'kind':'hinge_typo','knots':['0.5']})

    def test_effect_direction_is_signed_and_restricted(self):
        model=self.numeric_model()
        for direction in [0,2,True]:
            witness=self.witness();witness['direction']=direction
            with self.subTest(direction=direction),self.assertRaises(ModelError):
                witnesses_hold(model,[witness])
        decreasing=copy.deepcopy(model);decreasing['coefficients']=['1','-1']
        witness=self.witness()
        self.assertFalse(witnesses_hold(decreasing,[witness])[0]['passed'])
        witness['direction']=-1
        self.assertTrue(witnesses_hold(decreasing,[witness])[0]['passed'])

    def test_witness_contexts_cannot_omit_or_add_inputs(self):
        model=self.numeric_model()
        for side in ['before','after']:
            for operation in ['omit','add']:
                w=self.witness()
                if operation=='omit':del w[side]['y']
                else:w[side]['unmodelled_factor']='1'
                with self.subTest(side=side,operation=operation):
                    with self.assertRaisesRegex(ModelError,'exactly all declared inputs'):
                        witnesses_hold(model,[w])
                    with self.assertRaisesRegex(ModelError,'exactly all declared inputs'):
                        model_constraints({'inputs':model['inputs'],'output_bounds':['0','1'],'witnesses':[w]},model['basis'])

    def categorical_model(self):
        return {'kind':'categorical_table','category_order':['a','b'],
                'contexts':{'c':{'probabilities':{'a':'1/2','b':'1/2'}}}}

    def test_category_order_is_unique_and_matches_support(self):
        for order in [['a','a','b'],['a'],['a','b','c'],'ab']:
            model=self.categorical_model();model['category_order']=order
            with self.subTest(order=order),self.assertRaisesRegex(ModelError,'exactly once'):
                sample_table(model,'c',4,'u','p',0)
        self.assertEqual(sample_table(self.categorical_model(),'c',4,'u','p',0),'b')

    def test_mask_cannot_hide_invalid_source_probabilities(self):
        for probabilities in [{'a':'-1','b':'2'},{'a':'NaN','b':'1'},{'a':'2','b':'2'}]:
            with self.subTest(probabilities=probabilities):
                with self.assertRaises(ModelError):
                    project_feasible(probabilities,{'a':False,'b':True})
                model=self.categorical_model();model['contexts']['c']['probabilities']=probabilities
                with self.assertRaises(ModelError):
                    sample_table(model,'c',4,'u','p',0,{'a':False,'b':True})

    def test_valid_feasibility_projection_still_normalizes(self):
        self.assertEqual(project_feasible({'a':'1/4','b':'3/4'},{'a':False,'b':True}),
                         {'a':'0','b':'1'})


class DependencyPartitionTests(unittest.TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        with (self.root/'data.csv').open('w',newline='') as handle:
            writer=csv.writer(handle)
            writer.writerow(['group','group_alias','x','lower','upper','alternate_split'])
            for i in range(10):
                writer.writerow([i,i,i,i,5+i,['test','train','validation'][i%3]])
        self.base={'id':'lower','target':'lower','target_scale':'1','data_file':'data.csv','group_field':'group',
                   'feature':'x','source_feature':'x','input_unit':'1','domain':['0','9'],
                   'output_unit':'score','output_bounds':['0','100'],'families':[{'kind':'linear'}],
                   'regularizations':['0.00000001'],'evidence_kind':'synthetic_partition_test',
                   'usage':'software verification','forbidden_claims':['empirical_validation']}
        self.previous,_=fit_job(self.base,self.root,self.root/'out')
        self.upper=copy.deepcopy(self.base)
        self.upper.update(id='upper',target='upper',lower_quantile_model='lower')

    def test_contract_is_exported_and_matching_dependency_is_accepted(self):
        before=object_digest(self.previous)
        model,report=fit_job(self.upper,self.root,self.root/'out',self.previous)
        self.assertEqual(model['partition_contract'],self.previous['partition_contract'])
        self.assertEqual(report['partition_contract'],model['partition_contract'])
        self.assertEqual(model['partition_contract']['source_sha256'],model['source_sha256'])
        self.assertEqual(before,object_digest(self.previous))

    def test_cross_source_dependency_requires_bridge(self):
        text=(self.root/'data.csv').read_text()
        (self.root/'other.csv').write_text(text+'\n')
        self.upper['data_file']='other.csv'
        with self.assertRaisesRegex(ValueError,'cross-source partition bridge required'):
            fit_job(self.upper,self.root,self.root/'out',self.previous)

    def test_different_group_field_requires_bridge(self):
        self.upper['group_field']='group_alias'
        with self.assertRaisesRegex(ValueError,'same group_field'):
            fit_job(self.upper,self.root,self.root/'out',self.previous)

    def test_different_assignments_require_bridge(self):
        self.upper['split_field']='alternate_split'
        with self.assertRaisesRegex(ValueError,'same partition assignments'):
            fit_job(self.upper,self.root,self.root/'out',self.previous)

    def test_legacy_dependency_without_contract_is_rejected(self):
        del self.previous['partition_contract']
        with self.assertRaisesRegex(ValueError,'exported partition contract'):
            fit_job(self.upper,self.root,self.root/'out',self.previous)


class QuantileMeanConsistencyTests(unittest.TestCase):
    def test_separate_mean_knot_is_checked_without_modifying_models(self):
        models={};jobs=[]
        ranks={'q10':'10','q20':'20','q25':'25','median':'50','q75':'75','q80':'80','q90':'90'}
        for prefix in ['insee1990','insee1989_1992']:
            for suffix,value in ranks.items():
                name=prefix+'_'+suffix
                models[name]={'id':name,'kind':'rational_regression',
                              'inputs':{'parent_rank':{'minimum':'0','maximum':'1','unit':'rank'}},
                              'basis':[{'kind':'constant'}],'coefficients':[value],
                              'output_bounds':['0','100'],'output_unit':'percentile_rank'}
                jobs.append({'id':name})
            mean=copy.deepcopy(models[prefix+'_median']);mean['id']=prefix+'_mean'
            if prefix=='insee1990':
                mean['basis']=[{'kind':'constant'},{'kind':'linear','feature':'parent_rank'},
                               {'kind':'hinge','feature':'parent_rank','knot':'0.5'}]
                mean['coefficients']=['50','2','-4']
            models[mean['id']]=mean;jobs.append({'id':mean['id']})
        before=object_digest(models)
        reports={r['group']:r for r in joint_quantile_check(models,jobs)}
        mismatch=reports['insee1990']
        self.assertFalse(mismatch['mean_consistency_certified'])
        self.assertEqual(mismatch['maximum_absolute_mean_gap'],'1')
        self.assertEqual(mismatch['mean_gap_context']['parent_rank'],'1/2')
        self.assertEqual(mismatch['mean_gap_context']['inverse_cdf_mean'],'50')
        self.assertEqual(mismatch['mean_gap_context']['separately_fitted_mean'],'51')
        self.assertTrue(reports['insee1989_1992']['mean_consistency_certified'])
        self.assertEqual(reports['insee1989_1992']['maximum_absolute_mean_gap'],'0')
        self.assertEqual(before,object_digest(models))


if __name__=='__main__':unittest.main()
