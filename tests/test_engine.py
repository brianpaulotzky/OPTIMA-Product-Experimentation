import pytest
from engine import simulate, analyze, sample_size

def test_positive():
    r=analyze(simulate()); assert r['absolute_lift']>0 and r['p_value']<.05

def test_reproducible():
    assert simulate(1000).equals(simulate(1000))

def test_duplicates():
    d=simulate(1000);d.loc[1,'user_id']=0
    with pytest.raises(ValueError): analyze(d)

def test_power():
    assert sample_size(.1,.05)>sample_size(.1,.1)

def test_srm():
    d=simulate(10000);d.loc[:4000,'arm']='control';assert analyze(d)['srm_p']<.01
