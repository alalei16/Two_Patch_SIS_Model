"""Paired temporal and spatial controls for Sections 4.3–4.4.
Run with experiment5.py in the same directory. All units are days or infection events.
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import experiment5 as e
from datetime import datetime

SPEEDS=(0.4, 1., 2., 4.)
CUTS=(1e-9,1e-7,1e-5)
SEEDS=("high","low")
MODELS=("full","fatigue_free")

def designs():
    for k in SPEEDS:
        p=dict(e.BASE_PARAMS)
        for name in ("alpha1","alpha2","delta1","delta2"):
            p[name]*=k
        yield f"k{k:g}",p
    p=dict(e.BASE_PARAMS,q1=0.08,q2=0.27)
    yield "reverse",p
    m=e.R0_TARGET/e.compute_R0(p)
    yield "reverse_matched",dict(p,beta1=p["beta1"]*m,beta2=p["beta2"]*m)
    for label, a,b in (("group1",.2,0),("group2",0,.25),("group2_equal",0,.2)):
        yield label,dict(e.BASE_PARAMS,alpha1=a,alpha2=b)

def compare(item):
    label,seed,p=item
    rows=[]
    cuts=[]
    for setting,n,rt,at,h in (("standard",2401,1e-9,1e-11,.1),("fine",4801,1e-11,1e-13,.05)):
        f,g=[e.integrate_trajectory(seed,m,p,n,rtol=rt,atol=at,max_step=h) for m in MODELS]
        m=e.mobility_metrics(f)
        row=dict(scenario=label,seed=seed,setting=setting,**p,R0=e.compute_R0(p),
                 capacity=p["N1"]*p["q1"]+p["N2"]*p["q2"],**m)
        for j in ("1","2"):
            key="geo"+j
            cf,c0=[r["d"]["Cum"][key][-1] for r in (f,g)]
            tf,t0=[r["d"]["Cum"]["N"+key][-1] for r in (f,g)]
            sf,s0=[r["d"]["Cum"]["S"+key][-1] for r in (f,g)]
            a=(tf-t0)*c0/t0
            b=tf*(cf/tf-c0/t0)
            assert abs(a+b-(cf-c0))<1e-7
            row.update({k+j:float(v) for k,v in dict(delta=cf-c0,time_term=a,density_term=b,
                    delta_person_days=tf-t0,delta_density_1000_patch=1000*(cf/tf-c0/t0),
                    delta_hazard_1000_patch=1000*(cf/sf-c0/s0),pct=100*(cf-c0)/c0,
                    end_incidence=f["d"]["Inc_"+key][-1]-g["d"]["Inc_"+key][-1]).items()})
        row["delta_total"]=row["delta1"]+row["delta2"]
        row["pct_total"]=100*row["delta_total"]/g["d"]["Cum"]["total"][-1]
        rows.append(row)
        if label=="k1":
            for eps in CUTS:
                for r in e.late_accumulation_rows(f,g,eps):
                    cuts.append(dict(eps=eps,setting=setting,**r))
    assert max(abs(rows[0][key]-rows[1][key]) for key in ("delta1","delta2"))<0.01
    assert rows[0]["fatigue_associated_rebound"]==rows[1]["fatigue_associated_rebound"]
    if label=="reverse_matched":
        assert abs(row["R0"]-e.R0_TARGET)<1e-12
    assert abs(row["capacity"]-3120)<1e-9
    return rows,cuts

def plot(out):
    e.configure_plot_font()
    series={}
    for label,p in designs():
        if label.startswith("k"):
            series[label]=e.integrate_trajectory("high","full",p)
    series["free"]=e.integrate_trajectory("high","fatigue_free",e.BASE_PARAMS)
    t=series["free"]["t"]
    fig,axes=plt.subplots(2,2,figsize=(10.6,6.6),layout="constrained")
    cols=["#00746F","#244D92","#BE6617","#932D52","#50565D"]
    styles=["-","-","--","-.",":"]
    titles=["(a) Outward residence time","(b) Recovery after suppression",
            "(c) Infection events by location","(d) Total infection events"]
    for ax,title in zip(axes.flat,titles):
        ax.set_title(title,loc="left",weight="bold")
        ax.spines[["right","top"]].set_visible(False)
        ax.grid(axis="y",color=".9")
        ax.set_xlabel("Time (days)")
    for i,(key,r) in enumerate(series.items()):
        y=r["d"]["pi12"]
        tag="Fatigue-free" if key=="free" else "$k="+key[1:]+"$"
        axes[0,0].plot(t,y*100,styles[i],color=cols[i],label=tag,lw=1.65)
        if key!="free":
            axes[0,1].plot(t,100*(y-np.minimum.accumulate(y)),styles[i],color=cols[i],label=tag,lw=1.65)
    axes[0,0].set_ylabel(r"$\pi_{12}$ (%)")
    axes[0,1].set_ylabel("Rise from running minimum (pp)")
    axes[0,0].legend(ncol=2,frameon=False)
    axes[0,1].legend(frameon=False)
    for ax in axes[0]:
        ax.set_xlim(0,85)
    for k,c,tag in (("geo1",cols[1],"Patch 1"),("geo2",cols[2],"Patch 2"),("total",cols[0],"Total")):
        ax=axes[1,int(k=="total")]
        for key,sty,mod in (("k1","-","full"),("free","--","fatigue-free")):
            ax.plot(t,series[key]["d"]["Inc_"+k],sty,label=tag+", "+mod,color=c,lw=1.45)
        ax.set_xlim(0,240)
        ax.set_ylabel("Events per day")
        ax.legend(frameon=False,loc="lower right")
    e.save_figure(fig,out/"time_controls")
    e.write_csv(out/"time_controls.csv",[dict(day=t[i],**{
        key+"_"+v:r["d"][v][i] for key,r in series.items()
        for v in ("pi12","pi21","Inc_geo1","Inc_geo2","Inc_total")}) for i in range(len(t))])

def main():
    out=Path(__file__).resolve().parent/"result"/"controls"/datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    out.mkdir(parents=True)
    tasks=[(label,seed,p) for label,p in designs() for seed in SEEDS]
    results=e.run_tasks_parallel(tasks,compare,"Paired controls")
    rows=sorted([r for rr,_ in results for r in rr],key=lambda r:(r["scenario"],r["setting"],r["seed"]))
    e.write_csv(out/"controls.csv",rows)
    e.write_csv(out/"late.csv",[r for _,cc in results for r in cc])
    avg=[]
    for label,_ in designs():
        rs=[r for r in rows if r["scenario"]==label and r["setting"]=="standard"]
        assert len(rs)==2
        avg.append(dict(scenario=label,rebound_count=sum(r["fatigue_associated_rebound"] for r in rs),
            amplitude12_high_pp=100*rs[0]["pi12_rebound_amplitude"],**{
                key:np.mean([r[key] for r in rs]) for key in rs[0]
                if key.startswith(("delta","time_term","density_term","pct","end_incidence","R0"))}))
    e.write_csv(out/"means.csv",avg)
    plot(out)
    print("Verified 18 pairs at both resolutions.",out)

if __name__=="__main__":
    main()
