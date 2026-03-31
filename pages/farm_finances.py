import streamlit as st
import html
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from backend.db import execute_query, fetch_all


INCOME_CATEGORIES = ["Crop Sales", "Livestock Sales", "Milk/Eggs Sales", "Contract Farming", "Government Subsidy", "Other Income"]
EXPENSE_CATEGORIES = ["Seeds & Seedlings", "Fertilizer", "Pesticides", "Labour", "Equipment", "Fuel & Transport", "Veterinary", "Feed", "Irrigation", "Land Rent", "Insurance", "Other Expense"]
PAYMENT_METHODS = ["M-Pesa", "Bank Transfer", "Cash", "Cheque", "Cooperative", "Credit"]


def show_farm_finances():
    user_id = st.session_state["user"]["id"]

    st.markdown("""
    <div style="background: linear-gradient(135deg, #0d9488 0%, #14b8a6 100%); border-radius: 16px; padding: 2rem; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0 0 0.5rem; font-family: 'Poppins', sans-serif; font-size: 1.8rem;">Farm Finances</h1>
        <p style="margin: 0; opacity: 0.9;">Track income, expenses, profit/loss and manage your farm budget</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Transactions", "Financial Summary", "Budget Planner"])

    with tab1:
        _transactions(user_id)
    with tab2:
        _financial_summary(user_id)
    with tab3:
        _budget_planner(user_id)


def _transactions(user_id):
    st.subheader("Record Transaction")

    col_type, _ = st.columns([1, 3])
    with col_type:
        txn_type = st.radio("Type", ["Income", "Expense"], horizontal=True)

    categories = INCOME_CATEGORIES if txn_type == "Income" else EXPENSE_CATEGORIES

    with st.form("finance_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            category = st.selectbox("Category", categories)
            amount = st.number_input("Amount (KES)", min_value=0.0, step=100.0, value=0.0)
        with col2:
            txn_date = st.date_input("Date", date.today())
            payment_method = st.selectbox("Payment Method", PAYMENT_METHODS)
        with col3:
            description = st.text_input("Description", placeholder="What was this for?")
            reference = st.text_input("Reference No.", placeholder="e.g., M-Pesa code")

        if st.form_submit_button(f"Record {txn_type}", use_container_width=True):
            if amount <= 0:
                st.error("Amount must be greater than zero.")
            else:
                execute_query(
                    """INSERT INTO farm_finances (user_id, transaction_type, category, amount, description, transaction_date, payment_method, reference_no)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (user_id, txn_type.lower(), category, amount, description, txn_date, payment_method, reference)
                )
                st.success(f"{txn_type} of KES {amount:,.2f} recorded!")
                st.rerun()

    st.markdown("---")
    st.subheader("Transaction History")

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        filter_type = st.selectbox("Filter by Type", ["All", "Income", "Expense"], key="fin_filter")
    with col_f2:
        filter_period = st.selectbox("Period", ["All Time", "This Month", "Last 3 Months", "This Year"], key="fin_period")

    query = "SELECT * FROM farm_finances WHERE user_id = %s"
    params = [user_id]

    if filter_type != "All":
        query += " AND transaction_type = %s"
        params.append(filter_type.lower())

    if filter_period == "This Month":
        query += " AND transaction_date >= date_trunc('month', CURRENT_DATE)"
    elif filter_period == "Last 3 Months":
        query += " AND transaction_date >= CURRENT_DATE - INTERVAL '3 months'"
    elif filter_period == "This Year":
        query += " AND transaction_date >= date_trunc('year', CURRENT_DATE)"

    query += " ORDER BY transaction_date DESC"
    records = fetch_all(query, tuple(params))

    if not records:
        st.info("No transactions found for the selected filters.")
        return

    for r in records:
        is_income = r["transaction_type"] == "income"
        color = "#22c55e" if is_income else "#ef4444"
        sign = "+" if is_income else "-"
        icon = "📈" if is_income else "📉"

        st.markdown(f"""
        <div style="border: 1px solid #e2e8f0; border-left: 4px solid {color}; border-radius: 10px; padding: 0.9rem 1.1rem; margin-bottom: 0.6rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div>
                    <span style="font-size: 1.1rem;">{icon}</span>
                    <span style="font-weight: 600;">{html.escape(str(r['category']))}</span>
                    <span style="color: var(--text-muted); font-size: 0.85rem;"> &middot; {html.escape(str(r['description'] or ''))}</span>
                </div>
                <span style="font-weight: 700; color: {color}; font-size: 1.05rem;">{sign} KES {r['amount']:,.2f}</span>
            </div>
            <p style="margin: 0.3rem 0 0; font-size: 0.82rem; color: var(--text-muted);">
                {r['transaction_date']} &middot; {html.escape(str(r['payment_method'] or ''))}
                {f' &middot; Ref: {html.escape(str(r["reference_no"]))}' if r['reference_no'] else ''}
            </p>
        </div>
        """, unsafe_allow_html=True)


def _financial_summary(user_id):
    records = fetch_all("SELECT * FROM farm_finances WHERE user_id = %s", (user_id,))

    if not records:
        st.info("No financial data yet. Start recording transactions to see your summary.")
        return

    total_income = sum(float(r["amount"]) for r in records if r["transaction_type"] == "income")
    total_expense = sum(float(r["amount"]) for r in records if r["transaction_type"] == "expense")
    net_profit = total_income - total_expense
    profit_margin = (net_profit / total_income * 100) if total_income > 0 else 0

    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Income", f"KES {total_income:,.0f}")
    col2.metric("Total Expenses", f"KES {total_expense:,.0f}")
    col3.metric("Net Profit/Loss", f"KES {net_profit:,.0f}", delta=f"{profit_margin:.1f}% margin")
    col4.metric("Transactions", len(records))

    col_a, col_b = st.columns(2)
    with col_a:
        income_by_cat = {}
        for r in records:
            if r["transaction_type"] == "income":
                cat = r["category"]
                income_by_cat[cat] = income_by_cat.get(cat, 0) + float(r["amount"])
        if income_by_cat:
            fig = px.pie(names=list(income_by_cat.keys()), values=list(income_by_cat.values()), title="Income by Category", color_discrete_sequence=px.colors.qualitative.Set3)
            fig.update_layout(height=380, margin=dict(t=40, b=20))
            st.plotly_chart(fig, use_container_width=True)

    with col_b:
        expense_by_cat = {}
        for r in records:
            if r["transaction_type"] == "expense":
                cat = r["category"]
                expense_by_cat[cat] = expense_by_cat.get(cat, 0) + float(r["amount"])
        if expense_by_cat:
            fig2 = px.pie(names=list(expense_by_cat.keys()), values=list(expense_by_cat.values()), title="Expenses by Category", color_discrete_sequence=px.colors.qualitative.Pastel)
            fig2.update_layout(height=380, margin=dict(t=40, b=20))
            st.plotly_chart(fig2, use_container_width=True)

    monthly = {}
    for r in records:
        month_key = r["transaction_date"].strftime("%Y-%m") if r["transaction_date"] else "Unknown"
        if month_key not in monthly:
            monthly[month_key] = {"income": 0, "expense": 0}
        monthly[month_key][r["transaction_type"]] += float(r["amount"])

    if len(monthly) > 1:
        months = sorted(monthly.keys())
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(name="Income", x=months, y=[monthly[m]["income"] for m in months], marker_color="#22c55e"))
        fig3.add_trace(go.Bar(name="Expenses", x=months, y=[monthly[m]["expense"] for m in months], marker_color="#ef4444"))
        fig3.update_layout(title="Monthly Income vs Expenses", barmode="group", height=400, margin=dict(t=40, b=20))
        st.plotly_chart(fig3, use_container_width=True)


def _budget_planner(user_id):
    st.subheader("Seasonal Budget Planner")
    st.markdown("Plan your farm budget for the upcoming season based on expected costs and revenue.")

    records = fetch_all(
        "SELECT * FROM farm_finances WHERE user_id = %s AND transaction_date >= CURRENT_DATE - INTERVAL '12 months'",
        (user_id,)
    )

    if records:
        avg_monthly_income = sum(float(r["amount"]) for r in records if r["transaction_type"] == "income") / 12
        avg_monthly_expense = sum(float(r["amount"]) for r in records if r["transaction_type"] == "expense") / 12

        st.markdown(f"""
        <div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 12px; padding: 1.25rem; margin-bottom: 1.5rem;">
            <p style="margin: 0 0 0.5rem; font-weight: 600; color: #166534;">📊 Based on Last 12 Months</p>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                <div>
                    <p style="margin: 0; font-size: 0.85rem; color: #15803d;">Avg Monthly Income</p>
                    <p style="margin: 0; font-size: 1.2rem; font-weight: 700; color: #166534;">KES {avg_monthly_income:,.0f}</p>
                </div>
                <div>
                    <p style="margin: 0; font-size: 0.85rem; color: #15803d;">Avg Monthly Expenses</p>
                    <p style="margin: 0; font-size: 1.2rem; font-weight: 700; color: #166534;">KES {avg_monthly_expense:,.0f}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("**Set your budget targets for the next season:**")

    with st.form("budget_form"):
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Expected Income**")
            budget_items = {}
            for cat in INCOME_CATEGORIES:
                budget_items[cat] = st.number_input(cat, min_value=0.0, step=1000.0, value=0.0, key=f"budget_{cat}")
        with col2:
            st.markdown("**Planned Expenses**")
            for cat in EXPENSE_CATEGORIES[:6]:
                budget_items[cat] = st.number_input(cat, min_value=0.0, step=500.0, value=0.0, key=f"budget_{cat}")

        if st.form_submit_button("Calculate Budget", use_container_width=True):
            total_budget_income = sum(v for k, v in budget_items.items() if k in INCOME_CATEGORIES)
            total_budget_expense = sum(v for k, v in budget_items.items() if k in EXPENSE_CATEGORIES)
            projected = total_budget_income - total_budget_expense

            if projected >= 0:
                st.success(f"Projected Profit: **KES {projected:,.0f}**")
            else:
                st.error(f"Projected Loss: **KES {projected:,.0f}** — consider reducing expenses or increasing income sources.")
