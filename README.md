# ChurnGuard — MLOps-система прогнозирования оттока

## Бизнес-ценность
ChurnGuard помогает подписочному цифровому сервису заранее находить пользователей с повышенной вероятностью ухода. CRM/product-команда может приоритизировать удерживающие коммуникации, скидки и помощь. Модель возвращает вероятность оттока и уровень риска: low (<0.35), medium (0.35–0.65), high (>0.65). Это decision-support инструмент, не автоматическое решение.

## Архитектура
```mermaid
flowchart LR
 UI[Streamlit] --> API[FastAPI]
 API --> MQ[(RabbitMQ)]
 MQ --> W[Prediction worker]
 W --> DB[(PostgreSQL)]
 API --> DB
 API --> P[Prometheus] --> G[Grafana]
 A[Airflow] --> API
 T[Offline training] --> M[(Model artifact)]
 M --> API
```
Пользователь отправляет признаки через UI. API сохраняет задачу в PostgreSQL и публикует сообщение в RabbitMQ. Worker выполняет inference и обновляет запись. Airflow ежедневно запускает batch ETL и переобучение. Модель переключается атомарной заменой файла; API не требуется останавливать.

## Стек
Python 3.11, FastAPI, scikit-learn, PostgreSQL, RabbitMQ, Streamlit, Apache Airflow, Prometheus, Grafana, Docker Compose, pytest.

## Запуск
Требуются Docker Engine/Desktop и Docker Compose v2 (рекомендуется от 6 GB RAM).
```bash
cp .env.example .env
docker compose up --build -d
```
Первый запуск может занять несколько минут.
- UI: http://localhost:8501
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Airflow: http://localhost:8080 (admin/admin)
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)
- RabbitMQ: http://localhost:15672 (guest/guest)

Остановка: `docker compose down`; удалить данные: `docker compose down -v`.

## Демонстрация
1. Создайте предсказание в Streamlit.
2. Убедитесь, что результат появился в истории.
3. Откройте Grafana dashboard `ChurnGuard Overview`.
4. В Swagger доступны `/predict`, `/predictions`, `/analytics/summary`, `/internal/etl`, `/admin/retrain`.
5. Airflow DAG `churnguard_daily_pipeline` ежедневно выполняет ETL и retraining.

## Данные и ML
Используется генератор синтетических данных (не датасет из домашних заданий). Признаки: recency, sessions, feature usage, support tickets, failed payments, tenure, тариф. Модель — HistGradientBoostingClassifier. Offline-обучение считает ROC-AUC, precision, recall и F1; inference выполняется в API worker.

## Мониторинг
Prometheus собирает HTTP-запросы, обработанные сообщения, распределение churn probability, риск-категории и latency. Grafana автоматически получает datasource и dashboard. Streamlit показывает бизнес-агрегаты и историю.

## Тесты
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q
```

## Структура
`app/` API, БД, worker; `ui/` Streamlit; `dags/` Airflow; `scripts/` генератор и обучение; `monitoring/` Prometheus/Grafana; `tests/` тесты; `one_pager.pdf` — краткое описание.

## Ограничения
Данные синтетические, метрики не являются оценкой реального бизнеса. Для production нужны реальные согласованные источники, temporal validation, калибровка, аутентификация, TLS, secrets management и политика хранения персональных данных.
