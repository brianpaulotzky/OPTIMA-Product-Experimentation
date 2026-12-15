import numpy as np
from advanced import bayesian_conversion,cuped,sequential_decision,guardrail

def test_bayes():
    assert bayesian_conversion([0]*80+[1]*20,[0]*50+[1]*50)['probability_positive']>.99

def test_cuped():
    rng=np.random.default_rng(42)
    x=rng.normal(size=2000);a=rng.integers(0,2,2000);y=2*x+.5*a+rng.normal(size=2000)
    r=cuped(y,x,a)
    assert abs(r['effect']-.5)<.15

def test_sequential():
    assert not sequential_decision(.02,1)['reject_null']
    assert sequential_decision(.005,2)['reject_null']

def test_guardrail():
    assert guardrail([1,1,1],[1,1,1],.1)['passed']
    assert not guardrail([1,1,1],[2,2,2],.1)['passed']
