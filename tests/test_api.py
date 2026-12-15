from fastapi.testclient import TestClient
from api import app
client=TestClient(app)

def test_health():
    assert client.get("/health").json()=={"status":"ok"}

def test_plan():
    r=client.post("/experiments/plan",json={"baseline":.12,"relative_lift":.1})
    assert r.status_code==200
    assert r.json()["total_users"]==2*r.json()["users_per_arm"]

def test_invalid_plan():
    assert client.post("/experiments/plan",json={"baseline":.9,"relative_lift":.5}).status_code==422

def test_analyze():
    rows=[{"user_id":str(i),"arm":"control" if i<100 else "treatment","converted":int(i%5==0)} for i in range(200)]
    r=client.post("/experiments/analyze",json={"observations":rows})
    assert r.status_code==200
    assert "bayesian" in r.json()
