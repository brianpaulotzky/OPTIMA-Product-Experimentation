import streamlit as st
import pandas as pd
from engine import simulate, analyze, sample_size
st.set_page_config(page_title='OPTIMA',layout='wide')
st.title('OPTIMA | Product Experimentation')
st.caption('V1.0 · Fixed-horizon randomized experiments')
n=st.sidebar.number_input('Synthetic users',1000,1000000,100000,1000)
p=st.sidebar.slider('Baseline conversion',.01,.80,.124,.001)
q=st.sidebar.slider('Treatment conversion',.01,.95,.141,.001)
file=st.file_uploader('Optional CSV: user_id, arm, converted',type='csv')
try:
    df=pd.read_csv(file) if file else simulate(n,p,q)
    r=analyze(df)
    st.caption('Uploaded data' if file else 'Synthetic demonstration — not real business results')
    a,b,c=st.columns(3);a.metric('Control',f"{r['control_rate']:.2%}");b.metric('Treatment',f"{r['treatment_rate']:.2%}");c.metric('Absolute lift',f"{r['absolute_lift']*100:.2f} pp")
    st.bar_chart(pd.Series({'Control':r['control_rate'],'Treatment':r['treatment_rate']}))
    st.subheader(r['decision']);st.json(r)
    value=st.number_input('Assumed revenue per conversion ($)',min_value=0.,value=50.)
    traffic=st.number_input('Future eligible users',min_value=0,value=100000)
    st.write('Illustrative incremental revenue:',f"${r['absolute_lift']*value*traffic:,.2f}")
    st.download_button('Export results',pd.DataFrame([r]).to_csv(index=False),'results.csv')
except (ValueError,KeyError) as e: st.error(str(e))
st.subheader('Power planner');lift=st.slider('Minimum relative lift',.01,.30,.10)
st.write('Required users per arm:',sample_size(p,lift) if p*(1+lift)<1 else 'Invalid target')
st.caption('Do not repeatedly peek at fixed-horizon tests. Validate guardrails, assignment and exposure before rollout.')

from advanced import bayesian_conversion,cuped,sequential_decision,guardrail
st.header("Advanced experimentation | V1.1")
if st.button("Run advanced analysis"):
    try:
        a=df[df.arm=="control"]; b=df[df.arm=="treatment"]
        st.subheader("Bayesian posterior");st.json(bayesian_conversion(a.converted,b.converted))
        if "pre_metric" in df:
            st.subheader("CUPED");st.json(cuped(df.converted,df.pre_metric,(df.arm=="treatment").astype(int)))
        else: st.info("Upload pre_metric for CUPED; must be measured before assignment.")
        if "adverse_metric" in df:
            st.subheader("Guardrail");st.json(guardrail(a.adverse_metric,b.adverse_metric,0.01))
        else: st.info("No guardrail data supplied; rollout not cleared.")
    except (ValueError,KeyError,NameError) as e: st.error(str(e))
st.subheader("Prespecified sequential testing calculator")
looks=st.number_input("Planned looks",1,100,5)
look=st.number_input("Current look",1,looks,1)
pv=st.number_input("Current valid p-value",0.,1.,.05,format="%.6f")
st.json(sequential_decision(pv,look,looks))
st.caption("Set the number of looks before collecting data. Guardrail margin of 0.01 is illustrative and must be defined for the actual metric.")

st.header("V1.2 | Causal uplift demo")
st.caption("Synthetic randomized experiment with heterogeneous effects; not actual customer data.")
if st.button("Train uplift models"):
    import numpy as np
    from uplift import evaluate_uplift
    rng=np.random.default_rng(42)
    x=rng.normal(size=(12000,2));t=rng.integers(0,2,len(x))
    y=rng.binomial(1,.3+t*np.where(x[:,0]>0,.25,-.2))
    result=evaluate_uplift(x,t,y)
    st.bar_chart(pd.Series({"Targeted":result["policy_value"],"Treat all":result["treat_all_value"],"Treat none":result["treat_none_value"]}))
    st.line_chart(pd.DataFrame(result["uplift_curve"]).set_index("fraction")["incremental_per_eligible"])
    st.json(result)
