import streamlit as st
import html
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from backend.db import fetch_all, fetch_one


def show_farm_analytics():
    user_id = st.session_state["user"]["id"]

    st.markdown("""
    <div style="background: linear-gradient(135deg, #0f172a 0%, #334155 100%); border-radius: 16px; padding: 2rem; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0 0 0.5rem; font-family: 'Poppins', sans-serif; font-size: 1.8rem;">Farm Analytics & Reports</h1>
        <p style="margin: 0; opacity: 0.9;">Comprehensive data analysis across all your farm operations</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Crop Analytics", "Financial Analytics", "Activity Timeline"])

    with tab1:
        _overview(user_id)
    with tab2:
        _crop_analytics(user_id)
    with tab3:
        _financial_analytics(user_id)
    with tab4:
        _activity_timeline(user_id)


def _overview(user_id):
    st.subheader("Farm Health Score")

    crops = fetch_all("SELECT * FROM crops WHERE user_id = %s", (user_id,))
    finances = fetch_all("SELECT * FROM farm_finances WHERE user_id = %s", (user_id,))
    livestock = fetch_all("SELECT * FROM livestock WHERE user_id = %s", (user_id,))
    pests = fetch_all("SELECT * FROM pest_management WHERE user_id = %s", (user_id,))
    harvests = fetch_all("SELECT * FROM harvest_records WHERE user_id = %s", (user_id,))
    sensors = fetch_all("SELECT * FROM iot_devices WHERE user_id = %s AND is_active = true", (user_id,))

    crop_score = min(100, len(crops) * 10) if crops else 0
    finance_score = 0
    if finances:
        income = sum(float(f["amount"]) for f in finances if f["transaction_type"] == "income")
        expense = sum(float(f["amount"]) for f in finances if f["transaction_type"] == "expense")
        if income > 0:
            finance_score = min(100, int((income - expense) / income * 100))
    livestock_score = min(100, len(livestock) * 15) if livestock else 0
    pest_score = 100
    if pests:
        critical = sum(1 for p in pests if p["severity"] in ["critical", "high"] and p["treatment_status"] != "resolved")
        pest_score = max(0, 100 - critical * 25)
    tech_score = min(100, len(sensors) * 20) if sensors else 0

    overall = int((crop_score + finance_score + livestock_score + pest_score + tech_score) / 5)

    if overall >= 80:
        grade_color, grade_label = "#22c55e", "Excellent"
    elif overall >= 60:
        grade_color, grade_label = "#3b82f6", "Good"
    elif overall >= 40:
        grade_color, grade_label = "#f59e0b", "Fair"
    else:
        grade_color, grade_label = "#ef4444", "Needs Improvement"

    st.markdown(f"""
    <div style="text-align: center; margin-bottom: 2rem;">
        <div style="display: inline-flex; flex-direction: column; align-items: center; background: {grade_color}11; border: 2px solid {grade_color}33; border-radius: 20px; padding: 2rem 3rem;">
            <span style="font-size: 3.5rem; font-weight: 800; color: {grade_color}; font-family: 'Poppins', sans-serif;">{overall}</span>
            <span style="font-size: 0.9rem; color: {grade_color}; font-weight: 600;">{grade_label}</span>
            <span style="font-size: 0.8rem; color: var(--text-muted); margin-top: 0.25rem;">Farm Health Score</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    components = [
        ("Crop Management", crop_score, "#22c55e", f"{len(crops)} crops logged"),
        ("Financial Health", finance_score, "#0ea5e9", f"{len(finances)} transactions"),
        ("Livestock", livestock_score, "#7c3aed", f"{len(livestock)} animals"),
        ("Pest Control", pest_score, "#f59e0b", f"{len(pests)} incidents"),
        ("Technology", tech_score, "#ec4899", f"{len(sensors)} active sensors"),
    ]

    cols = st.columns(5)
    for i, (label, score, color, detail) in enumerate(components):
        with cols[i]:
            st.markdown(f"""
            <div style="text-align: center; border: 1px solid #e2e8f0; border-radius: 12px; padding: 0.75rem;">
                <div style="font-size: 1.5rem; font-weight: 700; color: {color};">{score}</div>
                <div style="font-size: 0.78rem; font-weight: 600;">{html.escape(label)}</div>
                <div style="font-size: 0.72rem; color: var(--text-muted);">{html.escape(detail)}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Quick Stats")

    col1, col2, col3, col4, col5, col6 = st.columns(6)
    col1.metric("Crops", len(crops))
    col2.metric("Animals", len(livestock))
    col3.metric("Pest Alerts", len(pests))
    col4.metric("Harvests", len(harvests))
    col5.metric("Sensors", len(sensors))
    col6.metric("Transactions", len(finances))


def _crop_analytics(user_id):
    crops = fetch_all("SELECT * FROM crops WHERE user_id = %s", (user_id,))

    if not crops:
        st.info("No crop data to analyze. Start logging crops in Crop Monitoring.")
        return

    st.subheader("Crop Distribution")

    crop_names = {}
    for c in crops:
        name = c["crop_name"]
        crop_names[name] = crop_names.get(name, 0) + 1

    col_a, col_b = st.columns(2)
    with col_a:
        fig = px.pie(names=list(crop_names.keys()), values=list(crop_names.values()), title="Crops Planted")
        fig.update_layout(height=380, margin=dict(t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        stage_counts = {}
        for c in crops:
            stage = c.get("growth_stage", "Unknown") or "Unknown"
            stage_counts[stage] = stage_counts.get(stage, 0) + 1
        fig2 = px.bar(
            x=list(stage_counts.keys()), y=list(stage_counts.values()),
            title="Growth Stage Distribution",
            color_discrete_sequence=["#16a34a"]
        )
        fig2.update_layout(height=380, margin=dict(t=40, b=20))
        st.plotly_chart(fig2, use_container_width=True)

    disease_counts = {}
    for c in crops:
        d = c.get("disease_detected")
        if d and d.lower() not in ["none", "healthy", ""]:
            disease_counts[d] = disease_counts.get(d, 0) + 1

    if disease_counts:
        st.subheader("Disease Frequency")
        fig3 = px.bar(
            x=list(disease_counts.keys()), y=list(disease_counts.values()),
            title="Detected Diseases",
            color_discrete_sequence=["#ef4444"]
        )
        fig3.update_layout(height=350, margin=dict(t=40, b=20))
        st.plotly_chart(fig3, use_container_width=True)


def _financial_analytics(user_id):
    finances = fetch_all("SELECT * FROM farm_finances WHERE user_id = %s ORDER BY transaction_date", (user_id,))

    if not finances:
        st.info("No financial data. Start recording transactions in Farm Finances.")
        return

    st.subheader("Revenue & Cost Analysis")

    total_income = sum(float(f["amount"]) for f in finances if f["transaction_type"] == "income")
    total_expense = sum(float(f["amount"]) for f in finances if f["transaction_type"] == "expense")
    net = total_income - total_expense

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Revenue", f"KES {total_income:,.0f}")
    col2.metric("Total Costs", f"KES {total_expense:,.0f}")
    col3.metric("Net Profit/Loss", f"KES {net:,.0f}", delta=f"{'Profit' if net >= 0 else 'Loss'}")

    expense_by_cat = {}
    for f in finances:
        if f["transaction_type"] == "expense":
            cat = f["category"]
            expense_by_cat[cat] = expense_by_cat.get(cat, 0) + float(f["amount"])

    if expense_by_cat:
        sorted_cats = sorted(expense_by_cat.items(), key=lambda x: x[1], reverse=True)
        fig = px.bar(
            x=[c[0] for c in sorted_cats], y=[c[1] for c in sorted_cats],
            title="Top Expense Categories",
            color_discrete_sequence=["#dc2626"]
        )
        fig.update_layout(height=380, margin=dict(t=40, b=20), xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    cumulative = []
    running = 0
    for f in finances:
        amt = float(f["amount"])
        if f["transaction_type"] == "income":
            running += amt
        else:
            running -= amt
        cumulative.append({"date": f["transaction_date"], "balance": running})

    if len(cumulative) > 1:
        fig2 = px.area(
            cumulative, x="date", y="balance",
            title="Cumulative Cash Flow",
            color_discrete_sequence=["#0ea5e9"]
        )
        fig2.update_layout(height=380, margin=dict(t=40, b=20))
        st.plotly_chart(fig2, use_container_width=True)


def _activity_timeline(user_id):
    st.subheader("Recent Farm Activity")

    activities = []

    crops = fetch_all("SELECT crop_name, date_logged FROM crops WHERE user_id = %s ORDER BY date_logged DESC LIMIT 5", (user_id,))
    for c in crops:
        activities.append({"type": "Crop", "icon": "🌱", "desc": f'Logged crop: {c["crop_name"]}', "date": c["date_logged"], "color": "#22c55e"})

    finances = fetch_all("SELECT category, amount, transaction_type, created_at FROM farm_finances WHERE user_id = %s ORDER BY created_at DESC LIMIT 5", (user_id,))
    for f in finances:
        icon = "📈" if f["transaction_type"] == "income" else "📉"
        activities.append({"type": "Finance", "icon": icon, "desc": f'{f["category"]}: KES {float(f["amount"]):,.0f}', "date": f["created_at"], "color": "#0ea5e9"})

    pests = fetch_all("SELECT pest_name, severity, created_at FROM pest_management WHERE user_id = %s ORDER BY created_at DESC LIMIT 5", (user_id,))
    for p in pests:
        activities.append({"type": "Pest", "icon": "🐛", "desc": f'{p["pest_name"]} ({p["severity"]})', "date": p["created_at"], "color": "#ef4444"})

    livestock_records = fetch_all(
        """SELECT l.name, lhr.record_type, lhr.created_at
           FROM livestock_health_records lhr JOIN livestock l ON l.id = lhr.livestock_id
           WHERE lhr.user_id = %s ORDER BY lhr.created_at DESC LIMIT 5""",
        (user_id,)
    )
    for lr in livestock_records:
        activities.append({"type": "Livestock", "icon": "🐄", "desc": f'{lr["record_type"]} for {lr["name"]}', "date": lr["created_at"], "color": "#7c3aed"})

    activities.sort(key=lambda x: x["date"] if x["date"] else date.min, reverse=True)

    if not activities:
        st.info("No farm activity recorded yet. Start using the app to see your timeline here!")
        return

    for a in activities[:20]:
        safe_desc = html.escape(str(a["desc"]))
        date_str = a["date"].strftime("%b %d, %Y %H:%M") if a["date"] else "Unknown"

        st.markdown(f"""
        <div style="display: flex; gap: 1rem; align-items: flex-start; margin-bottom: 0.6rem; padding: 0.6rem 0; border-bottom: 1px solid #f1f5f9;">
            <div style="width: 36px; height: 36px; border-radius: 50%; background: {a['color']}22; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">
                <span style="font-size: 1rem;">{a['icon']}</span>
            </div>
            <div style="flex: 1;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 500; font-size: 0.9rem;">{safe_desc}</span>
                    <span style="font-size: 0.78rem; color: var(--text-muted);">{date_str}</span>
                </div>
                <span style="font-size: 0.75rem; color: {a['color']}; font-weight: 600;">{html.escape(a['type'])}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
