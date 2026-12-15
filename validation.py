"""Run python validation.py to benchmark synthetic randomized experiments."""
import json
import numpy as np
from scipy.stats import norm
from advanced import cuped

def benchmark(reps=10000,n=2000,seed=42):
    rng=np.random.default_rng(seed)
    def pvalues(p,q):
        a=rng.binomial(n,p,reps)/n
        b=rng.binomial(n,q,reps)/n
        pooled=(a+b)/2
        se=np.sqrt(pooled*(1-pooled)*2/n)
        return 2*norm.sf(np.divide(abs(b-a),se,out=np.zeros_like(a),where=se>0))
    null=pvalues(.12,.12)
    alt=pvalues(.12,.15)
    # Prespecified five cumulative looks under the null.
    a=np.cumsum(rng.binomial(n//5,.12,(reps,5)),axis=1)
    b=np.cumsum(rng.binomial(n//5,.12,(reps,5)),axis=1)
    sizes=np.arange(1,6)*(n//5)
    p=(a+b)/(2*sizes)
    se=np.sqrt(p*(1-p)*2/sizes)
    z=np.divide(abs(b-a)/sizes,se,out=np.zeros_like(p),where=se>0)
    seq=(2*norm.sf(z)<=.01).any(axis=1)
    ratios=[]
    for _ in range(200):
        x=rng.normal(size=n); arm=rng.integers(0,2,n)
        y=2*x+.3*arm+rng.normal(size=n)
        raw=np.sqrt(y[arm==0].var(ddof=1)/sum(arm==0)+y[arm==1].var(ddof=1)/sum(arm==1))
        ratios.append((cuped(y,x,arm)['adjusted_se']/raw)**2)
    return dict(repetitions=reps,users_per_arm=n,false_positive_rate=float((null<.05).mean()),power=float((alt<.05).mean()),sequential_false_positive_rate=float(seq.mean()),cuped_mean_estimated_variance_reduction=float(1-np.mean(ratios)),cuped_repetitions=200,seed=seed)

if __name__=='__main__':
    print(json.dumps(benchmark(),indent=2))
