import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import StratifiedKFold

def fit_predict(X,t,y,X_test,propensity=.5,seed=42):
    X,t,y,X_test=map(np.asarray,(X,t,y,X_test))
    if not 0<propensity<1 or set(t)!={0,1} or min(np.bincount(t.astype(int)))<5:
        raise ValueError("Need both randomized arms and valid propensity")
    def fit(x,z,w=None):
        return RandomForestRegressor(n_estimators=60,min_samples_leaf=30,random_state=seed,n_jobs=2).fit(x,z,sample_weight=w)
    def arms(x,a,z):
        return [fit(x[a==j],z[a==j]) for j in (0,1)]
    m0,m1=arms(X,t,y)
    s=fit(np.column_stack([X,t]),y)
    def aug(a): return np.column_stack([X_test,np.full(len(X_test),a)])
    out={"S":s.predict(aug(1))-s.predict(aug(0)), "T":m1.predict(X_test)-m0.predict(X_test)}
    mu0=np.empty(len(y));mu1=mu0.copy();m=mu0.copy()
    for tr,va in StratifiedKFold(5,shuffle=True,random_state=seed).split(X,t):
        a,b=arms(X[tr],t[tr],y[tr])
        mu0[va]=a.predict(X[va]);mu1[va]=b.predict(X[va])
        m[va]=fit(X[tr],y[tr]).predict(X[va])
    d0=fit(X[t==0],mu1[t==0]-y[t==0])
    d1=fit(X[t==1],y[t==1]-mu0[t==1])
    out["X"]=propensity*d0.predict(X_test)+(1-propensity)*d1.predict(X_test)
    residual=t-propensity
    out["R"]=fit(X,(y-m)/residual,residual**2).predict(X_test)
    pseudo=mu1-mu0+t*(y-mu1)/propensity-(1-t)*(y-mu0)/(1-propensity)
    out["DR"]=fit(X,pseudo).predict(X_test)
    return out
