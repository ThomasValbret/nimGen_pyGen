"""Rebuild the empirical batch, audit artifacts, run regression tests and save the receipt.

Run from the delivered project directory: python verify_delivery.py
"""
from __future__ import annotations

import io
import json
from pathlib import Path
import sys
import unittest

from worldfit.pipeline import ROOT,run,write_json,digest
from worldfit.catalogue import audit_bundle


class RecordedResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.records=[]
    def addSuccess(self,test):
        super().addSuccess(test);self.records.append({'id':test.id(),'status':'PASS'})
    def addFailure(self,test,error):
        super().addFailure(test,error);self.records.append({'id':test.id(),'status':'FAIL'})
    def addError(self,test,error):
        super().addError(test,error);self.records.append({'id':test.id(),'status':'ERROR'})
    def addSkip(self,test,reason):
        super().addSkip(test,reason);self.records.append({'id':test.id(),'status':'SKIP','reason':reason})


def main():
    summary=run(ROOT/'data',ROOT/'results')
    audit=audit_bundle(ROOT/'data',ROOT/'results')
    suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
    stream=io.StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2,resultclass=RecordedResult).run(suite)
    (ROOT/'results/test_execution.txt').write_text(stream.getvalue(),encoding='utf-8')
    success=result.wasSuccessful() and audit['software_contract_status']=='PASS' and not summary['job_failures']
    receipt={
        'status':'PASS' if success else 'FAIL',
        'scope':'offline workshop software plus discovered contract tests; the multi-seed individual game campaign has a separate receipt; no empirical causal validation',
        'model_count':summary['manifest']['model_count'],
        'fitted_outputs':summary['manifest']['fitted_output_count'],
        'unit_tests_run':result.testsRun,
        'unit_test_results':result.records,
        'kernel_fixture_count':audit['kernel_fixture_count'],
        'item_bindings_tested':audit['item_binding_fixture_count'],
        'executable_items_without_individual_fixture':len(audit['executable_items_without_individual_fixture']),
        'catalogue_item_count':audit['catalogue_item_count'],
        'catalogue_counts':audit['catalogue_counts'],
        'kernel_count':audit['executable_kernel_count'],
        'manifest_sha256':digest(ROOT/'results/manifest.json'),
        'audit_sha256':digest(ROOT/'results/checks/bundle_audit.json'),
        'full_test_log':'test_execution.txt',
        'world_engine_status':audit['world_engine_status'],
        'individual_game_adapter':audit.get('individual_game_adapter'),
        'scientific_causal_validation':False,
        'cross_platform_optimizer_byte_reproducibility':False,
    }
    write_json(ROOT/'results/verification.json',receipt)
    from worldfit.report import render_delivery_report
    render_delivery_report(summary,audit,receipt,ROOT/'results')
    print(json.dumps({k:v for k,v in receipt.items() if k!='unit_test_results'},ensure_ascii=False,indent=2))
    if not success:
        print(stream.getvalue(),file=sys.stderr)
        return 1
    return 0


if __name__=='__main__':raise SystemExit(main())
