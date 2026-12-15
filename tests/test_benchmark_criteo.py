import numpy as np
import pandas as pd
from benchmark_criteo import benchmark

def test_benchmark_pipeline(tmp_path):
    rng=np.random.default_rng(42)
    x=rng.normal(size=(4000,12))
    t=rng.binomial(1,.5,len(x))
    y=rng.binomial(1,.3+t*np.where(x[:,0]>0,.2,-.15))
    df=pd.DataFrame(x,columns=[f"f{i}" for i in range(12)])
    df["treatment"]=t
    df["conversion"]=y
    path=tmp_path/"fixture.csv"
    df.to_csv(path,index=False)
    result=benchmark(path,.5)
    assert result["test_rows"]==1200
    for model in result["models"].values():
        assert np.isfinite(model["auuc"])
        assert np.isfinite(model["qini_area_above_random"])
        assert 0<=model["target_fraction"]<=1
        assert len(model["calibration_bins"])==10
        assert sum(b["n"] for b in model["calibration_bins"])==1200
        assert np.isclose(model["qini_area_above_random"],model["auuc"]-result["ate"]/2)
