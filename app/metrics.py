from prometheus_client import Counter, Histogram, Gauge
HTTP_REQUESTS=Counter("churnguard_http_requests_total","HTTP requests",["method","endpoint","status"])
PREDICTIONS=Counter("churnguard_predictions_total","Prediction jobs",["status","risk"])
LATENCY=Histogram("churnguard_prediction_processing_seconds","Prediction processing time")
SCORES=Histogram("churnguard_churn_probability","Churn probability")
WORKER_DONE=Counter("churnguard_worker_processed_total","Worker messages processed")
MODEL_INFO=Gauge("churnguard_model_info","Model version",["version"])
