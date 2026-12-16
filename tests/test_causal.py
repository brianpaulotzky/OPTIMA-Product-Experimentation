import numpy as np
from causal import fit_predict

def test_heterogeneous_effects():
    rng=np.random.default_rng(42)
    X=rng.normal(size=(5000,3))
    t=rng.binomial(1,.5,len(X))
    y=.2*X[:,1]+t*np.where(X[:,0]>0,.6,-.4)+rng.normal(0,.1,len(X))
    test=rng.normal(size=(1000,3))
    out=fit_predict(X,t,y,test)
    assert set(out)=={"S","T","X","R","DR"}
    for pred in out.values():
        assert pred.shape==(1000,)
        assert np.isfinite(pred).all()
        assert pred[test[:,0]>0].mean() > .3
        assert pred[test[:,0]<0].mean() < -.15
