import numpy as np
from scipy import stats

def bayesian_conversion(a,b,draws=50000,seed=42):
    """Independent Beta(1,1) priors; binary user outcomes."""
    a,b=np.asarray(a),np.asarray(b)
    if not len(a) or not len(b) or not np.isin(a,[0,1]).all() or not np.isin(b,[0,1]).all(): raise ValueError("Expected nonempty binary outcomes")
    rng=np.random.default_rng(seed)
    d=rng.beta(1+b.sum(),1+len(b)-b.sum(),draws)-rng.beta(1+a.sum(),1+len(a)-a.sum(),draws)
    return dict(probability_positive=float((d>0).mean()),mean_lift=float(d.mean()),credible_interval=np.quantile(d,[.025,.975]).tolist())

def cuped(y,x,arm):
    """Common pre-treatment covariate; OLS with HC3 robust uncertainty."""
    import statsmodels.api as sm
    y,x,arm=map(lambda v:np.asarray(v,dtype=float),(y,x,arm))
    if not (len(y)==len(x)==len(arm)) or not np.isfinite(np.column_stack([y,x,arm])).all() or set(arm)!={0.,1.} or np.var(x)==0: raise ValueError("Invalid CUPED inputs")
    model=sm.OLS(y,np.column_stack([np.ones(len(y)),arm,x-x.mean()])).fit(cov_type="HC3")
    return dict(effect=float(model.params[1]),p_value=float(model.pvalues[1]),confidence_interval=model.conf_int()[1].tolist(),adjusted_se=float(model.bse[1]))

def sequential_decision(p_value,look,planned_looks=5,alpha=.05):
    """Bonferroni alpha spending for prespecified cumulative looks."""
    if not 1<=look<=planned_looks or not 0<=p_value<=1 or not 0<alpha<1: raise ValueError("Invalid sequential inputs")
    threshold=alpha/planned_looks
    return dict(threshold=threshold,reject_null=bool(p_value<=threshold),look=look)

def guardrail(control,treatment,max_increase,alpha=.05):
    """Upper one-sided Welch bound for an adverse continuous metric."""
    a,b=np.asarray(control,dtype=float),np.asarray(treatment,dtype=float)
    if min(len(a),len(b))<2 or not np.isfinite(np.r_[a,b]).all() or max_increase<0: raise ValueError("Invalid guardrail data")
    v,w=a.var(ddof=1)/len(a),b.var(ddof=1)/len(b)
    se=np.sqrt(v+w)
    df=(v+w)**2/(v*v/(len(a)-1)+w*w/(len(b)-1)) if se else np.inf
    effect=b.mean()-a.mean()
    upper=effect+stats.t.ppf(1-alpha,df)*se
    return dict(effect=float(effect),upper_bound=float(upper),passed=bool(upper<=max_increase))
