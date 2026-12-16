import os,time,requests,pandas as pd,streamlit as st
API=os.getenv("API_URL","http://localhost:8000")
st.set_page_config(page_title="ChurnGuard",layout="wide")
st.title("ChurnGuard"); st.caption("Прогнозирование риска оттока подписчиков")
try:
    h=requests.get(API+"/health",timeout=3).json(); st.sidebar.success("API подключён"); st.sidebar.write("Модель:",h.get("model_version"))
except Exception: st.sidebar.error("API недоступен")
t1,t2=st.tabs(["Новое предсказание","История и аналитика"])
with t1:
    with st.form("prediction"):
        uid=st.text_input("ID пользователя","demo_user_001")
        c1,c2,c3=st.columns(3)
        days=c1.slider("Дней с последней сессии",0,45,12); sessions=c2.slider("Сессий за 30 дней",0,60,8)
        usage=c3.slider("Доля используемых функций",0.,1.,.45,.05)
        tickets=c1.number_input("Обращений в поддержку",0,20,1); failed=c2.number_input("Неуспешных платежей",0,10,0)
        months=c3.slider("Месяцев подписки",1,48,12); plan=st.selectbox("Тариф",["basic","standard","premium"],index=1)
        submit=st.form_submit_button("Рассчитать риск",type="primary")
    if submit:
        payload={"user_id":uid,"days_since_last_session":days,"sessions_last_30d":sessions,"feature_usage_ratio":usage,
          "support_tickets_90d":tickets,"failed_payments_90d":failed,"subscription_months":months,"plan_type":plan}
        try:
            r=requests.post(API+"/predict",json=payload,timeout=10); r.raise_for_status(); pid=r.json()["prediction_id"]
            with st.spinner("Ожидаем асинхронную обработку..."):
                result={}
                for _ in range(25):
                    time.sleep(1); result=requests.get(f"{API}/predictions/{pid}",timeout=5).json()
                    if result["status"] in ("completed","failed"): break
            if result.get("status")=="completed":
                st.metric("Вероятность оттока",f"{result['churn_probability']:.1%}")
                {"high":st.error,"medium":st.warning,"low":st.success}[result["risk_level"]](f"Уровень риска: {result['risk_level']}")
                st.caption(f"Prediction ID: {pid} · model: {result['model_version']}")
            else: st.info(f"Статус задачи: {result.get('status','processing')}")
        except Exception as e: st.error(str(e))
with t2:
    try:
        s=requests.get(API+"/analytics/summary",timeout=5).json()
        a,b,c,d=st.columns(4); a.metric("Всего",s["total"]); b.metric("Завершено",s["completed"])
        c.metric("Высокий риск",s["high_risk"]); d.metric("Средний churn score",f"{(s['avg_probability'] or 0):.1%}")
        df=pd.DataFrame(requests.get(API+"/predictions?limit=500",timeout=5).json())
        if not df.empty:
            st.bar_chart(df[df.status=="completed"].risk_level.value_counts()); st.dataframe(df,use_container_width=True,hide_index=True)
        else: st.info("Предсказаний пока нет.")
    except Exception as e: st.error(str(e))
st.caption("Учебный проект. Данные синтетические.")
