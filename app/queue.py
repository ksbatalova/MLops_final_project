import json
from app.config import RABBITMQ_URL, QUEUE_NAME
def publish_prediction(pid, features):
    import pika
    conn=pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    try:
        ch=conn.channel()
        ch.queue_declare(queue=QUEUE_NAME,durable=True)
        ch.basic_publish(exchange="",routing_key=QUEUE_NAME,body=json.dumps({"prediction_id":pid,"features":features}),
            properties=pika.BasicProperties(delivery_mode=2))
    finally: conn.close()
