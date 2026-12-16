# ChurnGuard

**MLOps-платформа прогнозирования оттока пользователей подписочного сервиса**

- **Бизнес-задача:** заранее выявлять подписчиков с высоким риском ухода, чтобы CRM/product-команда могла приоритизировать удерживающие действия.
- **ML:** HistGradientBoostingClassifier; вероятность оттока и категории low / medium / high risk.
- **Данные:** синтетические поведенческие признаки — recency, sessions, feature usage, support tickets, failed payments, tenure и тариф.
- **Архитектура:** Streamlit → FastAPI → RabbitMQ → prediction worker → PostgreSQL; Airflow запускает batch ETL и retraining; Prometheus + Grafana — мониторинг.
- **Стек:** Python, scikit-learn, FastAPI/OpenAPI, PostgreSQL, RabbitMQ, Airflow, Streamlit, Prometheus, Grafana, Docker Compose, pytest.
- **MLOps:** асинхронный inference, история предсказаний, ежедневный ETL, переобучение с атомарным обновлением model artifact, мониторинг latency/request rate/risk distribution.

Качество модели оценивается по ROC-AUC, precision, recall и F1 на отложенной синтетической выборке. Пропускная способность не заявляется без нагрузочного теста. Все демонстрационные данные синтетические.
