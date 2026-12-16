import os, joblib, numpy as np
from app.config import MODEL_PATH
def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
    return joblib.load(MODEL_PATH)
def vector(x):
    p=x["plan_type"]
    return np.array([[x["days_since_last_session"],x["sessions_last_30d"],x["feature_usage_ratio"],
        x["support_tickets_90d"],x["failed_payments_90d"],x["subscription_months"],
        int(p=="basic"),int(p=="standard"),int(p=="premium")]], dtype=float)
def predict(x):
    b=load_model()
    score=float(b["model"].predict_proba(vector(x))[0,1])
    risk="high" if score>=.65 else ("medium" if score>=.35 else "low")
    return score,risk,b["version"]
