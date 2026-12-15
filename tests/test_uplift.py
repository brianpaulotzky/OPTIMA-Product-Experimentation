import numpy as np
from uplift import evaluate_uplift

def test_heterogeneous_effect():
    rng=np.random.default_rng(42)
    x=rng.normal(size=(12000,2));t=rng.integers(0,2,len(x))
    y=rng.binomial(1,.3+t*np.where(x[:,0]>0,.25,-.2))
    r=evaluate_uplift(x,t,y)
    assert r['policy_value']>r['treat_all_value']
    assert r['policy_value']>r['treat_none_value']
    assert r['uplift_curve'][0]['segment_effect']>r['ate']
