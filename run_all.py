"""Run the entire manuscript or collect the latest completed paper outputs.
Use a fresh source folder for a new reproduction. No shell commands required.
"""
import os
import sys
import csv
import json
from pathlib import Path
import subprocess
import shutil
import argparse
from datetime import datetime

HERE=Path(__file__).resolve().parent
ROOT=HERE/"result"

def rows(p):
    with p.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def select(folder,pattern,n):
    for p in sorted(ROOT.glob(folder+"/**/"+pattern),key=lambda p:p.stat().st_mtime,reverse=True):
        if len(rows(p))==n:
            return p
    raise FileNotFoundError((folder,pattern,n))

def collect():
    fixed="*fixed_mean_heterogeneity_paired_scan.csv"
    scan={}
    for n in [196,2500]:
        fp=select("experiment5*",fixed,n)
        data=rows(fp)
        positive=[r for r in data if float(r["c_alpha"])>0]
        stages=rows(next(fp.parent.glob("*peak_stages.csv")))
        assert len(stages)==21 and all(int(r["second"])==0 for r in stages)
        assert len(positive)=={196:168,2500:2400}[n]
        assert all(r["rising_risk_rebound"]=="True" and float(r["delta_C_geo1"])<0<float(r["delta_C_geo2"]) for r in positive)
        matched=rows(next(fp.parent.glob("*R0_matched_paired_scan.csv")))
        asym=rows(next(fp.parent.glob("*asymmetric_fatigue_paired_scan.csv")))
        assert len(matched)=={196:34,2500:118}[n] and len(asym)=={196:50,2500:882}[n]
        assert all(float(r["delta_C_geo1"])<0<float(r["delta_C_geo2"]) for r in matched)
        scan[n]={"positive":len(positive),"positive_total":sum(float(r["delta_C_total"])>0 for r in positive),
                 "peak_stages":stages,"matched_pairs":len(matched),"asymmetric_pairs":len(asym)}
    d5=fp.parent
    for n in [273,4536]:
        path=select("experiment6*","equilibrium_stability_scan.csv",n)
        data=rows(path)
        assert all(float(r["spectral_abscissa"])<0 and all(float(r["Delta"+str(j)])>0 for j in range(1,7)) for r in data)
        scan[n]={"minimum":min(float(r["spectral_abscissa"]) for r in data),"maximum":max(float(r["spectral_abscissa"]) for r in data)}
    d6=path.parent
    def latest(pattern,root=ROOT):
        return max(root.rglob(pattern),key=lambda p:p.stat().st_mtime)
    figs=[latest("two_patch_sis_model_mechanism.pdf"), latest("*transient_mobility_rebound.pdf"),
          latest("*_baseline.pdf",d5),latest("time_controls.pdf"),latest("basic_model_validation_fixed.pdf"),
          latest("experiment1_invasion_threshold.pdf"),latest("*comparison_p_matrix.pdf"),
          latest("*equilibrium_stability.pdf",d6),latest("*fatigue_equilibrium_sensitivity.pdf"),
          latest("*asymmetric_fatigue.pdf",d5),latest("*fixed_mean.pdf",d5),latest("*r0_matched.pdf",d5),
          latest("*person_time.pdf",d5),latest("*comparison_region.pdf")]
    dest=HERE/"paper"/datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    for ext in ("pdf","png","eps"):
        output=dest/("figures" if ext=="pdf" else ext)
        output.mkdir(parents=True)
        for i,path in enumerate(figs,1):
            shutil.copyfile(path.with_suffix("."+ext),output/f"Fig{i:02d}.{ext}")
    (dest/"verification.json").write_text(json.dumps(scan,indent=2),encoding="utf8")
    (dest/"figure_sources.txt").write_text("\n".join(f"Fig{i:02d}  {p.relative_to(ROOT)}" for i,p in enumerate(figs,1)),encoding="utf8")
    print("Paper figures and checks:",dest)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--collect-only",action="store_true")
    args=parser.parse_args()
    if not args.collect_only:
        env=dict(os.environ,PYTHONUTF8="1",OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
        for k in list(env):
            if k.startswith(("EXPERIMENT5_","EXPERIMENT6_")) or k=="EXPERIMENT_RESULT_ROOT":
                env.pop(k)
        for name in ["model"]+["experiment"+str(i) for i in range(7)]+["contrasts"]:
            for ref in ([1,0] if name in ("experiment5","experiment6") else [0]):
                runenv=env.copy()
                if ref:
                    runenv[name.upper()+"_REFERENCE_GRID"]="1"
                subprocess.run([sys.executable,str(HERE/(name+".py"))],cwd=HERE,env=runenv,check=True)
    collect()

if __name__=="__main__":
    main()
