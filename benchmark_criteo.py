"""Run with a locally obtained Criteo uplift CSV. Use randomized assignment, not exposure."""
import argparse,json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

def benchmark(path, propensity, limit=200000, seed=42):
    if not 0<propensity<1: raise ValueError("Provide documented assignment probability")
    cols=[f"f{i}" for i in range(12)]
    df=pd.read_csv(path,usecols=cols+["treatment","conversion"])
    if len(df)>limit: df=df.sample(limit,random_state=seed)
    df=df.dropna()
    X=df[cols].to_numpy(); t=df.treatment.to_numpy(); y=df.conversion.to_numpy()
    if set(t)!={0,1} or not np.isin(y,[0,1]).all(): raise ValueError("Invalid binary data")
    tr,te=train_test_split(np.arange(len(y)),test_size=.3,random_state=seed,stratify=t)
    z=y[te]*(t[te]/propensity-(1-t[te])/(1-propensity))
    def metrics(score):
        order=np.argsort(-score,kind="stable")
        # Randomize ties reproducibly before ranking.
        perm=np.random.default_rng(seed).permutation(len(score))
        order=perm[np.argsort(-score[perm],kind="stable")]
        gain=np.r_[0,np.cumsum(z[order])/len(te)]
        x=np.linspace(0,1,len(gain))
        auuc=float(np.sum((gain[1:]+gain[:-1])/2)/len(te))
        policy=score>0
        value=np.mean(y[te]*np.where(policy,t[te]/propensity,(1-t[te])/(1-propensity)))
        bins=[]
        for idx in np.array_split(order,10):
            bins.append({"predicted":float(score[idx].mean()),"observed_ipw":float(z[idx].mean()),"n":len(idx)})
        return {"auuc":auuc,"qini_area_above_random":auuc-float(z.mean())/2,"policy_value":float(value),"target_fraction":float(policy.mean()),"incremental_conversions_per_1000_vs_none":float(1000*(value-np.mean(y[te]*(1-t[te])/(1-propensity)))),"calibration_mae":float(np.mean([abs(b["predicted"]-b["observed_ipw"]) for b in bins])),"calibration_bins":bins}
    predictions={}
    for name in ["forest","logistic"]:
        preds=[]
        for arm in [0,1]:
            idx=tr[t[tr]==arm]
            model=RandomForestRegressor(n_estimators=100,min_samples_leaf=100,n_jobs=2,random_state=seed) if name=="forest" else LogisticRegression(max_iter=1000)
            model.fit(X[idx],y[idx])
            preds.append(model.predict(X[te]) if name=="forest" else model.predict_proba(X[te])[:,1])
        predictions[name]=metrics(preds[1]-preds[0])
    return {"rows":len(df),"test_rows":len(te),"assignment_probability":propensity,"ate":float(z.mean()),"treat_all_value":float(np.mean(y[te]*t[te]/propensity)),"treat_none_value":float(np.mean(y[te]*(1-t[te])/(1-propensity))),"models":predictions}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("csv");p.add_argument("--propensity",type=float,required=True);p.add_argument("--limit",type=int,default=200000)
    a=p.parse_args();print(json.dumps(benchmark(a.csv,a.propensity,a.limit),indent=2))
