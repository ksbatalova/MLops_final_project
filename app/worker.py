import json,time,pika
from sqlalchemy import text
from app.config import RABBITMQ_URL,QUEUE_NAME
from app.database import engine,init_db
from app.model import predict
from app.metrics import PREDICTIONS,LATENCY,SCORES,WORKER_DONE
from prometheus_client import start_http_server
def main():
    start_http_server(8001)
    init_db(); params=pika.URLParameters(RABBITMQ_URL)
    while True:
        try:
            conn=pika.BlockingConnection(params); ch=conn.channel()
            ch.queue_declare(queue=QUEUE_NAME,durable=True); ch.basic_qos(prefetch_count=1)
            def callback(channel,method,props,body):
                started=time.time(); msg=json.loads(body)
                try:
                    p,r,v=predict(msg["features"])
                    with engine.begin() as c:
                        c.execute(text("UPDATE predictions SET status='completed',churn_probability=:p,risk_level=:r,model_version=:v,completed_at=NOW() WHERE id=:i"),
                                  {"p":p,"r":r,"v":v,"i":msg["prediction_id"]})
                    PREDICTIONS.labels(status="completed",risk=r).inc(); SCORES.observe(p); WORKER_DONE.inc()
                except Exception as e:
                    with engine.begin() as c: c.execute(text("UPDATE predictions SET status='failed',error=:e WHERE id=:i"),{"e":str(e),"i":msg.get("prediction_id")})
                    PREDICTIONS.labels(status="failed",risk="unknown").inc()
                finally:
                    LATENCY.observe(time.time()-started); channel.basic_ack(delivery_tag=method.delivery_tag)
            ch.basic_consume(queue=QUEUE_NAME,on_message_callback=callback); print("Worker listening",flush=True); ch.start_consuming()
        except Exception as e: print(f"Worker retry: {e}",flush=True); time.sleep(5)
if __name__=="__main__": main()
