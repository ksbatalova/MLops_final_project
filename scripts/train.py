import os,json
from pathlib import Path
from datetime import datetime,timezone
import joblib,numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score,precision_score,recall_score,f1_score
from scripts.generate_data import generate_dataset
def encode(x):
    p=x["plan_type"]
    return [x["days_since_last_session"],x["sessions_last_30d"],x["feature_usage_ratio"],x["support_tickets_90d"],
      x["failed_payments_90d"],x["subscription_months"],int(p=="basic"),int(p=="standard"),int(p=="premium")]
def train():
    rows=generate_dataset(5000,42); X=np.asarray([encode(x) for x in rows],float); y=np.asarray([x["churned"] for x in rows])
    xt,xv,yt,yv=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    model=HistGradientBoostingClassifier(max_iter=120,learning_rate=.08,max_leaf_nodes=15,random_state=42).fit(xt,yt)
    prob=model.predict_proba(xv)[:,1]; pred=(prob>=.5).astype(int)
    metrics={"roc_auc":float(roc_auc_score(yv,prob)),"precision":float(precision_score(yv,pred,zero_division=0)),
      "recall":float(recall_score(yv,pred,zero_division=0)),"f1":float(f1_score(yv,pred,zero_division=0)),
      "test_size":int(len(yv)),"trained_at":datetime.now(timezone.utc).isoformat()}
    version=datetime.now(timezone.utc).strftime("churn-%Y%m%dT%H%M%SZ")
    path=Path(os.getenv("MODEL_PATH","artifacts/churn_model.joblib")); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(".tmp"); joblib.dump({"model":model,"version":version,"metrics":metrics},tmp); os.replace(tmp,path)
    (path.parent/"model_metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    print(json.dumps({"model_version":version,"metrics":metrics},indent=2)); return metrics
if __name__=="__main__": train()
