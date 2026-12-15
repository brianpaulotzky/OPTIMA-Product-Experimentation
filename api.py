from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
import pandas as pd
from engine import analyze, sample_size
from advanced import bayesian_conversion

app=FastAPI(title="OPTIMA Experimentation API",version="2.0.0-alpha")

class Observation(BaseModel):
    user_id: str
    arm: Literal["control","treatment"]
    converted: Literal[0,1]

class Experiment(BaseModel):
    observations: list[Observation]=Field(min_length=2,max_length=100000)

class Plan(BaseModel):
    baseline: float=Field(gt=0,lt=1)
    relative_lift: float=Field(gt=0)
    power: float=Field(default=.8,gt=0,lt=1)

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/experiments/analyze")
def experiment(request: Experiment):
    df=pd.DataFrame([o.model_dump() for o in request.observations])
    try:
        result=analyze(df)
        result["bayesian"]=bayesian_conversion(df[df.arm=="control"].converted,df[df.arm=="treatment"].converted)
        return result
    except ValueError as e:
        raise HTTPException(422,str(e)) from e

@app.post("/experiments/plan")
def plan(request: Plan):
    try:
        n=sample_size(request.baseline,request.relative_lift,request.power)
        return {"users_per_arm":n,"total_users":2*n}
    except ValueError as e:
        raise HTTPException(422,str(e)) from e
