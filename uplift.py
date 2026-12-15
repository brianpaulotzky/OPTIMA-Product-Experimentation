"""Randomized experiment uplift modeling with held-out policy evaluation."""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

def evaluate_uplift(X, treatment, outcome, propensity=.5, seed=42):
    X=np.asarray(X,dtype=float); t=np.asarray(treatment); y=np.asarray(outcome,dtype=float)
    if X.ndim!=2 or t.ndim!=1 or y.ndim!=1 or not len(X)==len(t)==len(y) or set(t)!={0,1} or not 0<propensity<1 or not np.isfinite(X).all() or not np.isfinite(y).all():
        raise ValueError("Invalid randomized experiment inputs")
    train,test=train_test_split(np.arange(len(y)),test_size=.3,random_state=seed,stratify=t)
    models=[]
    for arm in (0,1):
        idx=train[t[train]==arm]
        model=RandomForestRegressor(n_estimators=100,min_samples_leaf=30,random_state=seed,n_jobs=1)
        model.fit(X[idx],y[idx]);models.append(model)
    score=models[1].predict(X[test])-models[0].predict(X[test])
    # Known randomization probability; inverse propensity weighted outcomes.
    z=y[test]*(t[test]/propensity-(1-t[test])/(1-propensity))
    order=np.argsort(-score); fractions=np.linspace(.1,1,10)
    curve=[]
    for f in fractions:
        k=max(1,int(len(test)*f));idx=order[:k]
        curve.append(dict(fraction=k/len(test),incremental_per_eligible=float(z[idx].sum()/len(test)),segment_effect=float(z[idx].mean())))
    policy=score>0
    weights=np.where(policy,t[test]/propensity,(1-t[test])/(1-propensity))
    return dict(test_n=len(test),ate=float(z.mean()),policy_value=float(np.mean(weights*y[test])),treat_all_value=float(np.mean(t[test]*y[test]/propensity)),treat_none_value=float(np.mean((1-t[test])*y[test]/(1-propensity))),target_fraction=float(policy.mean()),uplift_curve=curve)
