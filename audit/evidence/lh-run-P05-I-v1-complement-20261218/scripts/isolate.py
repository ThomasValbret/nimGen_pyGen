"""Clean-process replay of one output; cannot fit or overwrite another output."""
import argparse,sys
from pathlib import Path
from calibrate_complement import run
p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--output',choices=['access_ratio','team_exploration','team_development','discovery_rate'],required=True);a=p.parse_args()
sys.path.insert(0,str(a.base.resolve()))
from worldfit.fitter import fit_constrained
a.out.mkdir()
for d in ('models','recipes','fixtures','results'):(a.out/d).mkdir()
run(a.out,fit_constrained,only=a.output)
