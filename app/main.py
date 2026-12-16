import json, time, subprocess, sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Response
from sqlalchemy import text
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from app.database import engine, init_db
from app.schemas import UserFeatures
from app.queue import publish_prediction
from app.model import load_model, predict
from app.metrics import MODEL_INFO, HTTP_REQUESTS
@asynccontextmanager
async def lifespan(app):
    init_db()
    try:
        MODEL_INFO.labels(version=load_model()["version"]).set(1)
    except FileNotFoundError:
        pass
    yield

app=FastAPI(title="ChurnGuard API",version="1.0.0",description="Asynchronous churn inference service",lifespan=lifespan)
@app.middleware("http")
async def collect_http_metrics(request, call_next):
    response = await call_next(request)
    route = request.scope.get("route")
    endpoint = route.path if route else request.url.path
    HTTP_REQUESTS.labels(method=request.method, endpoint=endpoint, status=str(response.status_code)).inc()
    return response
@app.get("/health")
def health():
    try: v=load_model()["version"]; ready=True
    except Exception: v=None; ready=False
    with engine.connect() as c: c.execute(text("SELECT 1"))
    return {"status":"ok","database":"connected","model_ready":ready,"model_version":v}
@app.post("/predict",status_code=202)
def create_prediction(payload:UserFeatures):
    x=payload.model_dump()
    with engine.begin() as c:
        pid=c.execute(text("INSERT INTO predictions(user_id,features,status) VALUES(:u,CAST(:f AS JSONB),'queued') RETURNING id"),
                      {"u":x["user_id"],"f":json.dumps(x)}).scalar_one()
    try: publish_prediction(pid,x)
    except Exception as e:
        with engine.begin() as c: c.execute(text("UPDATE predictions SET status='failed',error=:e WHERE id=:i"),{"e":str(e),"i":pid})
        raise HTTPException(503,"Message broker unavailable")
    return {"prediction_id":pid,"status":"queued"}
@app.get("/predictions/{pid}")
def get_prediction(pid:int):
    with engine.connect() as c:
        r=c.execute(text("SELECT id,user_id,status,churn_probability,risk_level,model_version,error,created_at FROM predictions WHERE id=:i"),{"i":pid}).mappings().first()
    if not r: raise HTTPException(404,"Prediction not found")
    return dict(r)
@app.get("/predictions")
def list_predictions(limit:int=100):
    limit=max(1,min(limit,500))
    with engine.connect() as c:
        rows=c.execute(text("SELECT id,user_id,status,churn_probability,risk_level,model_version,created_at FROM predictions ORDER BY created_at DESC LIMIT :n"),{"n":limit}).mappings().all()
    return [dict(r) for r in rows]
@app.get("/analytics/summary")
def summary():
    with engine.connect() as c:
        r=c.execute(text("SELECT COUNT(*) total,COUNT(*) FILTER(WHERE status='completed') completed,COUNT(*) FILTER(WHERE status='failed') failed,COUNT(*) FILTER(WHERE risk_level='high') high_risk,AVG(churn_probability) avg_probability FROM predictions")).mappings().one()
    return dict(r)
@app.post("/internal/etl")
def etl():
    from scripts.generate_data import generate_dataset
    rows=generate_dataset(100,seed=int(time.time())%100000); high=0
    for x in rows:
        p,r,v=predict(x); high+=int(r=="high")
        with engine.begin() as c:
            c.execute(text("INSERT INTO predictions(user_id,features,status,churn_probability,risk_level,model_version,completed_at) VALUES(:u,CAST(:f AS JSONB),'completed',:p,:r,:v,NOW())"),
                {"u":x["user_id"],"f":json.dumps(x),"p":p,"r":r,"v":v})
    with engine.begin() as c: c.execute(text("INSERT INTO etl_runs(rows_processed,high_risk_count) VALUES(:n,:h)"),{"n":len(rows),"h":high})
    return {"status":"completed","rows_processed":len(rows),"high_risk_count":high}
@app.post("/admin/retrain")
def retrain():
    result=subprocess.run([sys.executable,"-m","scripts.train"],capture_output=True,text=True,timeout=180)
    if result.returncode: raise HTTPException(500,result.stderr[-2000:])
    b=load_model(); MODEL_INFO.labels(version=b["version"]).set(1)
    return {"status":"model_updated","model_version":b["version"],"training_output":result.stdout[-1000:]}
@app.get("/metrics")
def metrics(): return Response(generate_latest(),media_type=CONTENT_TYPE_LATEST)
