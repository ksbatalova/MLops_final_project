import numpy as np
def generate_dataset(n=2500,seed=42):
    rng=np.random.default_rng(seed); rows=[]
    for i in range(n):
        days=int(rng.integers(0,45)); sessions=int(rng.poisson(8)); usage=float(rng.beta(2.2,2))
        tickets=int(rng.poisson(.7)); failed=int(rng.binomial(3,.08)); months=int(rng.integers(1,48))
        plan=str(rng.choice(["basic","standard","premium"],p=[.45,.35,.20]))
        z=-2+.075*days-.13*sessions-1.8*usage+.38*tickets+1.05*failed-.018*months+(.25 if plan=="basic" else 0)
        churn=int(rng.random() < 1/(1+np.exp(-z)))
        rows.append({"user_id":f"synthetic_{i:05d}","days_since_last_session":days,"sessions_last_30d":sessions,
          "feature_usage_ratio":usage,"support_tickets_90d":tickets,"failed_payments_90d":failed,
          "subscription_months":months,"plan_type":plan,"churned":churn})
    return rows
