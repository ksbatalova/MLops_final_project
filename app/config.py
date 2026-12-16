import os
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./churnguard.db")
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
MODEL_PATH = os.getenv("MODEL_PATH", "artifacts/churn_model.joblib")
QUEUE_NAME = "churn_predictions"
