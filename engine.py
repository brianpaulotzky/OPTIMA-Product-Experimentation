import numpy as np
import pandas as pd
from scipy import stats

def simulate(n=100000, baseline=.124, treatment=.141, seed=42):
    rng=np.random.default_rng(seed)
    arm=rng.integers(0,2,n)
    converted=rng.binomial(1,np.where(arm,treatment,baseline))
    return pd.DataFrame({'user_id':np.arange(n),'arm':np.where(arm,'treatment','control'),'converted':converted})

def analyze(df):
    if df.user_id.duplicated().any(): raise ValueError('Duplicate user IDs')
    if not df.converted.isin([0,1]).all() or set(df.arm)!= {'control','treatment'}: raise ValueError('Invalid experiment data')
    a=df[df.arm=='control'].converted; b=df[df.arm=='treatment'].converted
    n,m=len(a),len(b); p,q=a.mean(),b.mean(); pooled=(a.sum()+b.sum())/(n+m)
    se=np.sqrt(pooled*(1-pooled)*(1/n+1/m)); diff=q-p
    pv=float(2*stats.norm.sf(abs(diff/se))) if se else 1.
    margin=1.96*np.sqrt(p*(1-p)/n+q*(1-q)/m)
    srm=float(stats.chisquare([n,m]).pvalue)
    decision='Hold: allocation mismatch' if srm<.01 else ('Positive effect; review guardrails' if pv<.05 and diff>0 else 'Negative effect; reject' if pv<.05 and diff<0 else 'Inconclusive')
    return dict(control_n=n,treatment_n=m,control_rate=p,treatment_rate=q,absolute_lift=diff,relative_lift=diff/p if p else None,p_value=pv,ci_low=diff-margin,ci_high=diff+margin,srm_p=srm,decision=decision)

def sample_size(baseline,relative_lift,power=.8,alpha=.05):
    p=baseline;q=p*(1+relative_lift)
    if not 0<p<q<1 or not 0<power<1 or not 0<alpha<1: raise ValueError('Invalid planning inputs')
    avg=(p+q)/2
    return int(np.ceil((stats.norm.ppf(1-alpha/2)*np.sqrt(2*avg*(1-avg))+stats.norm.ppf(power)*np.sqrt(p*(1-p)+q*(1-q)))**2/(q-p)**2))
