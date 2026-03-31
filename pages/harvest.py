import streamlit as st
import html
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from backend.db import execute_query, fetch_all


QUALITY_GRADES = ["A - Premium", "B - Standard", "C - Below Average", "D - Poor"]
HARVEST_STATUSES = ["Planned", "Ready", "In Progress", "Completed", "Stored", "Sold"]

CROP_MATURITY = {
    "Maize": {"days": "90-120", "signs": "Dry husks, hard kernels, black layer at kernel base"},
    "Wheat": {"days": "100-130", "signs": "Golden color, hard grain, stems dry"},
    "Tomato": {"days": "60-85", "signs": "Full color change, slight softness when squeezed"},
    "Potato": {"days": "90-120", "signs": "Foliage dies back, skin sets (doesn't rub off)"},
    "Bean": {"days": "60-90", "signs": "Pods dry and rattle, seeds hard"},
    "Coffee": {"days": "240-270", "signs": "Cherry turns deep red (or yellow for some varieties)"},
    "Tea": {"days": "Continuous", "signs": "Two leaves and a bud (flush) ready for plucking"},
    "Rice": {"days": "120-150", "signs": "80% of grains golden, panicle bends"},
    "Cabbage": {"days": "70-100", "signs": "Head firm when squeezed, full size"},
    "Onion": {"days": "90-150", "signs": "Tops fall over, outer scales papery"},
}

POST_HARVEST_TIPS = [
    {"title": "Proper Drying", "desc": "Reduce moisture to safe levels (13% for grains). Use raised drying platforms or solar dryers. Never dry on bare ground.", "icon": "☀️"},
    {"title": "Storage Best Practices", "desc": "Use hermetic bags (PICS bags), metal silos, or treated stores. Maintain cool, dry, dark conditions.", "icon": "🏠"},
    {"title": "Pest Prevention", "desc": "Apply food-safe storage pesticides. Use neem leaves, diatomaceous earth, or hermetic storage to prevent weevil damage.", "icon": "🛡️"},
    {"title": "Quality Sorting", "desc": "Grade produce by size, color, and condition. Remove damaged items to prevent spread of rot.", "icon": "✅"},
    {"title": "Cold Chain", "desc": "For perishables (tomatoes, fruits), maintain cold chain. Use evaporative coolers (Zeer pots) where refrigeration is unavailable.", "icon": "❄️"},
    {"title": "Record Keeping", "desc": "Track harvest dates, quantities, storage conditions, and sales. This data improves planning for next season.", "icon": "📊"},
]


def show_harvest():
    user_id = st.session_state["user"]["id"]

    st.markdown("""
    <div style="background: linear-gradient(135deg, #ca8a04 0%, #eab308 100%); border-radius: 16px; padding: 2rem; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0 0 0.5rem; font-family: 'Poppins', sans-serif; font-size: 1.8rem;">Harvest Management</h1>
        <p style="margin: 0; opacity: 0.9;">Plan harvests, track yields, manage post-harvest storage and quality</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["Harvest Planner", "Maturity Guide", "Post-Harvest Tips", "Yield Analytics"])

    with tab1:
        _harvest_planner(user_id)
    with tab2:
        _maturity_guide()
    with tab3:
        _post_harvest_tips()
    with tab4:
        _yield_analytics(user_id)


def _harvest_planner(user_id):
    st.subheader("Plan a Harvest")
    with st.form("harvest_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            crop_name = st.text_input("Crop Name", placeholder="e.g., Maize")
            field_name = st.text_input("Field/Plot Name", placeholder="e.g., North Field A")
        with col2:
            planned_date = st.date_input("Planned Harvest Date", date.today() + timedelta(days=30))
            expected_yield = st.number_input("Expected Yield (kg)", min_value=0.0, step=10.0, value=0.0)
        with col3:
            quality_grade = st.selectbox("Expected Quality", QUALITY_GRADES)
            storage_location = st.text_input("Storage Location", placeholder="e.g., Warehouse B")
            status = st.selectbox("Status", HARVEST_STATUSES)

        notes = st.text_area("Notes", placeholder="Special instructions, equipment needed, labour required...", height=80)

        if st.form_submit_button("Save Harvest Plan", use_container_width=True):
            if not crop_name:
                st.error("Crop name is required.")
            else:
                grade_code = quality_grade.split(" - ")[0]
                execute_query(
                    """INSERT INTO harvest_records (user_id, crop_name, field_name, planned_date, expected_yield_kg, quality_grade, storage_location, status, notes)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (user_id, crop_name, field_name, planned_date, expected_yield if expected_yield > 0 else None, grade_code, storage_location, status.lower(), notes)
                )
                st.success("Harvest plan saved!")
                st.rerun()

    st.markdown("---")
    st.subheader("Harvest Records")

    records = fetch_all(
        "SELECT * FROM harvest_records WHERE user_id = %s ORDER BY planned_date ASC",
        (user_id,)
    )

    if not records:
        st.info("No harvest records yet. Create your first harvest plan above.")
        return

    status_colors = {"planned": "#3b82f6", "ready": "#f59e0b", "in progress": "#a855f7", "completed": "#22c55e", "stored": "#06b6d4", "sold": "#10b981"}

    for r in records:
        s = r["status"] or "planned"
        color = status_colors.get(s, "#6b7280")
        safe_crop = html.escape(str(r["crop_name"]))
        safe_field = html.escape(str(r["field_name"] or ""))

        yield_str = f'{r["expected_yield_kg"]:,.0f} kg expected' if r["expected_yield_kg"] else "Yield TBD"
        actual_str = f' / {r["actual_yield_kg"]:,.0f} kg actual' if r["actual_yield_kg"] else ""

        st.markdown(f"""
        <div style="border: 1px solid #e2e8f0; border-left: 4px solid {color}; border-radius: 10px; padding: 1rem 1.25rem; margin-bottom: 0.75rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div>
                    <span style="font-weight: 600; font-size: 1.05rem;">🌾 {safe_crop}</span>
                    {f'<span style="color: var(--text-muted); font-size: 0.85rem;"> &middot; {safe_field}</span>' if safe_field else ''}
                </div>
                <span style="background: {color}22; color: {color}; padding: 2px 10px; border-radius: 12px; font-size: 0.78rem; font-weight: 600;">{s.title()}</span>
            </div>
            <p style="margin: 0.4rem 0 0; font-size: 0.85rem; color: var(--text-secondary);">
                📅 {r['planned_date']} &middot; {yield_str}{actual_str}
                {f' &middot; Grade: {html.escape(str(r["quality_grade"]))}' if r['quality_grade'] else ''}
                {f' &middot; 📦 {html.escape(str(r["storage_location"]))}' if r['storage_location'] else ''}
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Update Actual Yield")
    with st.form("update_harvest_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            record_id = st.number_input("Record ID", min_value=1, step=1)
        with col2:
            actual_yield = st.number_input("Actual Yield (kg)", min_value=0.0, step=10.0)
        with col3:
            actual_date = st.date_input("Actual Harvest Date", date.today())
            new_status = st.selectbox("Update Status", HARVEST_STATUSES, index=3)

        if st.form_submit_button("Update Record", use_container_width=True):
            execute_query(
                """UPDATE harvest_records SET actual_yield_kg = %s, actual_date = %s, status = %s
                   WHERE id = %s AND user_id = %s""",
                (actual_yield, actual_date, new_status.lower(), record_id, user_id)
            )
            st.success("Harvest record updated!")
            st.rerun()


def _maturity_guide():
    st.subheader("Crop Maturity & Harvest Readiness Guide")
    st.markdown("Know when your crops are ready for harvest to maximize yield and quality.")

    cols = st.columns(2)
    for i, (crop, info) in enumerate(CROP_MATURITY.items()):
        with cols[i % 2]:
            st.markdown(f"""
            <div style="border: 1px solid #fef3c7; border-radius: 12px; padding: 1rem; margin-bottom: 0.75rem; background: #fffbeb;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 600; font-size: 1.05rem;">🌱 {html.escape(crop)}</span>
                    <span style="background: #fef3c7; color: #92400e; padding: 2px 10px; border-radius: 10px; font-size: 0.8rem; font-weight: 600;">{html.escape(info['days'])} days</span>
                </div>
                <p style="margin: 0.4rem 0 0; font-size: 0.85rem; color: #78350f;"><strong>Harvest signs:</strong> {html.escape(info['signs'])}</p>
            </div>
            """, unsafe_allow_html=True)


def _post_harvest_tips():
    st.subheader("Post-Harvest Best Practices")
    st.markdown("Reduce post-harvest losses (which can be **30-40%** in Kenya) with proper handling.")

    cols = st.columns(2)
    for i, tip in enumerate(POST_HARVEST_TIPS):
        with cols[i % 2]:
            st.markdown(f"""
            <div style="border: 1px solid #e2e8f0; border-radius: 12px; padding: 1.25rem; margin-bottom: 0.75rem;">
                <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.4rem;">
                    <span style="font-size: 1.5rem;">{tip['icon']}</span>
                    <span style="font-weight: 600; font-size: 1rem;">{html.escape(tip['title'])}</span>
                </div>
                <p style="margin: 0; font-size: 0.88rem; color: var(--text-secondary);">{html.escape(tip['desc'])}</p>
            </div>
            """, unsafe_allow_html=True)


def _yield_analytics(user_id):
    records = fetch_all(
        "SELECT * FROM harvest_records WHERE user_id = %s ORDER BY planned_date DESC",
        (user_id,)
    )

    if not records:
        st.info("No harvest data to analyze yet.")
        return

    st.subheader("Yield Analytics")

    total_expected = sum(float(r["expected_yield_kg"] or 0) for r in records)
    total_actual = sum(float(r["actual_yield_kg"] or 0) for r in records)
    completed = sum(1 for r in records if r["status"] in ["completed", "stored", "sold"])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Harvests", len(records))
    col2.metric("Completed", completed)
    col3.metric("Expected Yield", f"{total_expected:,.0f} kg")
    col4.metric("Actual Yield", f"{total_actual:,.0f} kg")

    crop_yields = {}
    for r in records:
        crop = r["crop_name"]
        if crop not in crop_yields:
            crop_yields[crop] = {"expected": 0, "actual": 0}
        crop_yields[crop]["expected"] += float(r["expected_yield_kg"] or 0)
        crop_yields[crop]["actual"] += float(r["actual_yield_kg"] or 0)

    if crop_yields:
        crops = list(crop_yields.keys())
        fig = go.Figure()
        fig.add_trace(go.Bar(name="Expected", x=crops, y=[crop_yields[c]["expected"] for c in crops], marker_color="#3b82f6"))
        fig.add_trace(go.Bar(name="Actual", x=crops, y=[crop_yields[c]["actual"] for c in crops], marker_color="#22c55e"))
        fig.update_layout(title="Expected vs Actual Yield by Crop", barmode="group", height=400, margin=dict(t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)
