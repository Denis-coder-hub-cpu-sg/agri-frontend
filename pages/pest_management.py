import streamlit as st
import html
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
from backend.db import execute_query, fetch_all, fetch_one


PEST_TYPES = ["Insect", "Fungal", "Bacterial", "Viral", "Nematode", "Weed", "Rodent", "Bird"]
SEVERITY_LEVELS = ["Low", "Medium", "High", "Critical"]
TREATMENT_STATUS = ["Pending", "In Progress", "Treated", "Resolved"]

COMMON_PESTS = {
    "Maize": ["Fall Armyworm", "Maize Stalk Borer", "Maize Weevil", "Corn Earworm"],
    "Wheat": ["Aphids", "Hessian Fly", "Wheat Rust", "Armyworm"],
    "Tomato": ["Whitefly", "Tomato Leafminer", "Late Blight", "Spider Mites"],
    "Potato": ["Potato Tuber Moth", "Colorado Beetle", "Late Blight", "Bacterial Wilt"],
    "Bean": ["Bean Fly", "Aphids", "Angular Leaf Spot", "Root Rot"],
    "Coffee": ["Coffee Berry Borer", "Leaf Rust", "Coffee Berry Disease", "Mealybug"],
    "Tea": ["Tea Mosquito Bug", "Red Spider Mite", "Blister Blight", "Thrips"],
    "Rice": ["Rice Blast", "Brown Planthopper", "Stem Borer", "Bacterial Leaf Blight"],
}

IPM_STRATEGIES = {
    "Fall Armyworm": {
        "biological": "Use Trichogramma wasps, Bacillus thuringiensis (Bt), or neem-based biopesticides",
        "cultural": "Early planting, intercropping with beans or desmodium (push-pull), destroy crop residues",
        "chemical": "Apply chlorantraniliprole or emamectin benzoate only when infestation exceeds economic threshold",
        "monitoring": "Scout fields twice weekly, check 10 random plants per field for egg masses and larvae"
    },
    "Whitefly": {
        "biological": "Release Encarsia formosa parasitoid wasps; use yellow sticky traps",
        "cultural": "Remove infected plants, maintain field hygiene, use reflective mulches",
        "chemical": "Apply spiromesifen or pyriproxyfen; rotate chemical groups to prevent resistance",
        "monitoring": "Install yellow sticky traps at canopy level, count adults weekly"
    },
    "Late Blight": {
        "biological": "Apply copper-based fungicides (organic-approved); use Trichoderma soil amendments",
        "cultural": "Avoid overhead irrigation, space plants for airflow, use resistant varieties",
        "chemical": "Apply mancozeb or metalaxyl at first sign; alternate fungicide groups",
        "monitoring": "Inspect leaves for water-soaked lesions during cool, wet periods"
    },
}


def show_pest_management():
    user_id = st.session_state["user"]["id"]

    st.markdown("""
    <div style="background: linear-gradient(135deg, #dc2626 0%, #ea580c 100%); border-radius: 16px; padding: 2rem; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0 0 0.5rem; font-family: 'Poppins', sans-serif; font-size: 1.8rem;">Pest & Disease Management</h1>
        <p style="margin: 0; opacity: 0.9;">Integrated Pest Management (IPM) — track, identify, and treat pests sustainably</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["Pest Tracker", "Pest Identification Guide", "IPM Strategies", "Analytics"])

    with tab1:
        _pest_tracker(user_id)
    with tab2:
        _pest_identification()
    with tab3:
        _ipm_strategies()
    with tab4:
        _pest_analytics(user_id)


def _pest_tracker(user_id):
    st.subheader("Log a Pest Incident")
    with st.form("pest_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            pest_name = st.text_input("Pest/Disease Name", placeholder="e.g., Fall Armyworm")
            crop_affected = st.text_input("Crop Affected", placeholder="e.g., Maize")
        with col2:
            pest_type = st.selectbox("Type", PEST_TYPES)
            severity = st.selectbox("Severity", SEVERITY_LEVELS, index=1)
        with col3:
            date_detected = st.date_input("Date Detected", date.today())
            treatment_status = st.selectbox("Treatment Status", TREATMENT_STATUS)

        treatment = st.text_area("Treatment Applied", placeholder="Describe treatment methods used...")
        notes = st.text_area("Additional Notes", placeholder="Observations, spread pattern, etc.", height=80)

        if st.form_submit_button("Log Pest Incident", use_container_width=True):
            if not pest_name or not crop_affected:
                st.error("Pest name and crop affected are required.")
            else:
                execute_query(
                    """INSERT INTO pest_management (user_id, pest_name, pest_type, crop_affected, severity, date_detected, treatment, treatment_status, notes)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (user_id, pest_name, pest_type, crop_affected, severity.lower(), date_detected, treatment, treatment_status.lower(), notes)
                )
                st.success("Pest incident logged successfully!")
                st.rerun()

    st.markdown("---")
    st.subheader("Active Pest Records")

    records = fetch_all(
        "SELECT * FROM pest_management WHERE user_id = %s ORDER BY date_detected DESC",
        (user_id,)
    )

    if not records:
        st.info("No pest records found. Log your first pest incident above.")
        return

    severity_colors = {"low": "#22c55e", "medium": "#f59e0b", "high": "#ef4444", "critical": "#7c2d12"}
    status_icons = {"pending": "🔴", "in progress": "🟡", "treated": "🔵", "resolved": "🟢"}

    for r in records:
        sev = r["severity"] or "medium"
        status = r["treatment_status"] or "pending"
        color = severity_colors.get(sev, "#6b7280")
        icon = status_icons.get(status, "⚪")

        safe_pest = html.escape(str(r["pest_name"]))
        safe_crop = html.escape(str(r["crop_affected"] or ""))
        safe_type = html.escape(str(r["pest_type"] or ""))
        safe_treatment = html.escape(str(r["treatment"] or "No treatment recorded"))
        safe_notes = html.escape(str(r["notes"] or ""))

        st.markdown(f"""
        <div style="border: 1px solid #e2e8f0; border-left: 4px solid {color}; border-radius: 10px; padding: 1rem 1.25rem; margin-bottom: 0.75rem;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.5rem;">
                <div>
                    <span style="font-weight: 600; font-size: 1.05rem;">{safe_pest}</span>
                    <span style="background: {color}22; color: {color}; padding: 2px 10px; border-radius: 12px; font-size: 0.78rem; font-weight: 600; margin-left: 0.5rem;">{sev.upper()}</span>
                </div>
                <span style="font-size: 0.85rem; color: var(--text-muted);">{icon} {status.title()} &middot; {r['date_detected']}</span>
            </div>
            <p style="margin: 0.4rem 0 0; font-size: 0.88rem; color: var(--text-secondary);">
                <strong>Crop:</strong> {safe_crop} &middot; <strong>Type:</strong> {safe_type}
            </p>
            <p style="margin: 0.3rem 0 0; font-size: 0.85rem; color: var(--text-muted);">
                <strong>Treatment:</strong> {safe_treatment}
            </p>
        </div>
        """, unsafe_allow_html=True)

    col_d1, col_d2 = st.columns([4, 1])
    with col_d2:
        del_id = st.number_input("Record ID to delete", min_value=1, step=1, key="pest_del")
        if st.button("Delete Record", key="pest_del_btn"):
            execute_query("DELETE FROM pest_management WHERE id = %s AND user_id = %s", (del_id, user_id))
            st.rerun()


def _pest_identification():
    st.subheader("Common Pests by Crop")
    st.markdown("Select a crop to see the most common pests and diseases affecting it in Kenya.")

    selected_crop = st.selectbox("Select Crop", list(COMMON_PESTS.keys()))
    pests = COMMON_PESTS.get(selected_crop, [])

    cols = st.columns(2)
    for i, pest in enumerate(pests):
        with cols[i % 2]:
            ipm = IPM_STRATEGIES.get(pest, None)
            detail = ""
            if ipm:
                detail = f"<p style='font-size:0.82rem; color:var(--text-muted); margin:0.3rem 0 0;'><strong>Quick tip:</strong> {html.escape(ipm['cultural'][:120])}...</p>"

            st.markdown(f"""
            <div style="border: 1px solid #e2e8f0; border-radius: 12px; padding: 1rem; margin-bottom: 0.75rem; background: #fafafa;">
                <div style="display: flex; align-items: center; gap: 0.5rem;">
                    <span style="font-size: 1.3rem;">🐛</span>
                    <span style="font-weight: 600;">{html.escape(pest)}</span>
                </div>
                <p style="margin: 0.4rem 0 0; font-size: 0.85rem; color: var(--text-secondary);">Affects {html.escape(selected_crop)} crops in Kenya</p>
                {detail}
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("Symptom-Based Lookup")
    symptom = st.text_input("Describe symptoms you observe", placeholder="e.g., yellowing leaves, holes in leaves, wilting...")
    if symptom:
        symptom_lower = symptom.lower()
        results = []
        keywords_map = {
            "Fall Armyworm": ["holes", "chewing", "frass", "window", "larvae", "caterpillar"],
            "Whitefly": ["yellowing", "sticky", "sooty", "white", "flying", "honeydew"],
            "Late Blight": ["water-soaked", "brown", "lesion", "rot", "blight", "wilting"],
            "Aphids": ["curling", "sticky", "yellowing", "stunted", "ants", "honeydew"],
            "Leaf Rust": ["rust", "orange", "pustule", "spots", "brown"],
            "Spider Mites": ["webbing", "stippling", "yellow", "tiny", "dots", "dry"],
            "Bacterial Wilt": ["wilt", "drooping", "brown", "vascular", "ooze"],
            "Root Rot": ["root", "rot", "mushy", "brown", "stunted", "dying"],
        }
        for pest, kws in keywords_map.items():
            if any(kw in symptom_lower for kw in kws):
                results.append(pest)

        if results:
            st.success(f"Possible matches: **{', '.join(results)}**")
            for p in results:
                if p in IPM_STRATEGIES:
                    with st.expander(f"View IPM strategy for {p}"):
                        ipm = IPM_STRATEGIES[p]
                        st.markdown(f"**Biological:** {ipm['biological']}")
                        st.markdown(f"**Cultural:** {ipm['cultural']}")
                        st.markdown(f"**Chemical:** {ipm['chemical']}")
                        st.markdown(f"**Monitoring:** {ipm['monitoring']}")
        else:
            st.warning("No exact matches found. Try different keywords or consult the Pest Identification Guide above.")


def _ipm_strategies():
    st.subheader("Integrated Pest Management Strategies")
    st.markdown("""
    IPM combines multiple approaches to manage pests in an environmentally sustainable way.
    The four pillars of IPM are: **Biological Control**, **Cultural Practices**, **Chemical Control** (as last resort), and **Regular Monitoring**.
    """)

    for pest, strategies in IPM_STRATEGIES.items():
        with st.expander(f"🔬 {pest}", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"""
                <div style="background: #f0fdf4; border-radius: 10px; padding: 1rem; margin-bottom: 0.5rem;">
                    <p style="margin: 0 0 0.3rem; font-weight: 600; color: #166534;">🌿 Biological Control</p>
                    <p style="margin: 0; font-size: 0.88rem; color: #15803d;">{html.escape(strategies['biological'])}</p>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"""
                <div style="background: #fef3c7; border-radius: 10px; padding: 1rem;">
                    <p style="margin: 0 0 0.3rem; font-weight: 600; color: #92400e;">⚠️ Chemical Control</p>
                    <p style="margin: 0; font-size: 0.88rem; color: #a16207;">{html.escape(strategies['chemical'])}</p>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                st.markdown(f"""
                <div style="background: #eff6ff; border-radius: 10px; padding: 1rem; margin-bottom: 0.5rem;">
                    <p style="margin: 0 0 0.3rem; font-weight: 600; color: #1e40af;">🌾 Cultural Practices</p>
                    <p style="margin: 0; font-size: 0.88rem; color: #1d4ed8;">{html.escape(strategies['cultural'])}</p>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(f"""
                <div style="background: #faf5ff; border-radius: 10px; padding: 1rem;">
                    <p style="margin: 0 0 0.3rem; font-weight: 600; color: #6b21a8;">🔍 Monitoring</p>
                    <p style="margin: 0; font-size: 0.88rem; color: #7c3aed;">{html.escape(strategies['monitoring'])}</p>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("General IPM Calendar for Kenya")
    calendar_data = {
        "Month": ["Jan-Feb", "Mar-Apr", "May-Jun", "Jul-Aug", "Sep-Oct", "Nov-Dec"],
        "Season": ["Hot & Dry", "Long Rains", "Cool & Wet", "Cold & Dry", "Short Rains", "Hot & Humid"],
        "Key Pests": ["Spider mites, thrips", "Armyworms, slugs", "Fungal diseases, blight", "Low pest pressure", "Aphids, whitefly", "Bollworms, fruit flies"],
        "Priority Actions": ["Monitor water stress", "Scout for larvae weekly", "Apply fungicide if needed", "Clean equipment, plan IPM", "Deploy sticky traps", "Harvest timely, trap crops"]
    }
    st.dataframe(calendar_data, use_container_width=True, hide_index=True)


def _pest_analytics(user_id):
    records = fetch_all(
        "SELECT * FROM pest_management WHERE user_id = %s ORDER BY date_detected DESC",
        (user_id,)
    )

    if not records:
        st.info("No pest data to analyze yet. Start logging pest incidents to see analytics.")
        return

    st.subheader("Pest Analytics Overview")

    total = len(records)
    critical = sum(1 for r in records if r["severity"] == "critical")
    resolved = sum(1 for r in records if r["treatment_status"] == "resolved")
    active = total - resolved

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Incidents", total)
    col2.metric("Active", active)
    col3.metric("Critical", critical)
    col4.metric("Resolved", resolved)

    col_a, col_b = st.columns(2)
    with col_a:
        sev_counts = {}
        for r in records:
            s = (r["severity"] or "medium").title()
            sev_counts[s] = sev_counts.get(s, 0) + 1
        fig = px.pie(
            names=list(sev_counts.keys()),
            values=list(sev_counts.values()),
            title="Incidents by Severity",
            color_discrete_sequence=["#22c55e", "#f59e0b", "#ef4444", "#7c2d12"]
        )
        fig.update_layout(height=350, margin=dict(t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        crop_counts = {}
        for r in records:
            c = r["crop_affected"] or "Unknown"
            crop_counts[c] = crop_counts.get(c, 0) + 1
        fig2 = px.bar(
            x=list(crop_counts.keys()),
            y=list(crop_counts.values()),
            title="Incidents by Crop",
            labels={"x": "Crop", "y": "Count"},
            color_discrete_sequence=["#16a34a"]
        )
        fig2.update_layout(height=350, margin=dict(t=40, b=20))
        st.plotly_chart(fig2, use_container_width=True)
