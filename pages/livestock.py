import streamlit as st
import html
import plotly.express as px
from datetime import date
from backend.db import execute_query, fetch_all, fetch_one


ANIMAL_TYPES = ["Cattle", "Goat", "Sheep", "Poultry", "Pig", "Rabbit", "Donkey", "Camel", "Fish"]
HEALTH_STATUSES = ["Healthy", "Sick", "Under Treatment", "Recovering", "Quarantined"]
RECORD_TYPES = ["Vaccination", "Deworming", "Treatment", "Checkup", "Surgery", "Pregnancy Check", "Weight Record"]

BREEDS = {
    "Cattle": ["Friesian", "Ayrshire", "Jersey", "Guernsey", "Boran", "Sahiwal", "Ankole", "Zebu", "Cross"],
    "Goat": ["Galla", "Alpine", "Toggenburg", "Boer", "Kenya Alpine", "Small East African", "Cross"],
    "Sheep": ["Dorper", "Red Maasai", "Hampshire", "Corriedale", "Merino", "Cross"],
    "Poultry": ["Kienyeji", "KARI Improved", "Kuroiler", "Rhode Island Red", "Layers (Isa Brown)", "Broilers"],
    "Pig": ["Large White", "Landrace", "Duroc", "Hampshire", "Cross"],
}

VACCINATION_SCHEDULE = {
    "Cattle": [
        {"vaccine": "Foot and Mouth Disease (FMD)", "interval": "Every 6 months", "notes": "Mandatory in endemic areas"},
        {"vaccine": "East Coast Fever (ECF)", "interval": "Once (immunization)", "notes": "Infection-and-treatment method"},
        {"vaccine": "Lumpy Skin Disease", "interval": "Annually", "notes": "Before rainy season"},
        {"vaccine": "Blackleg", "interval": "Annually", "notes": "Young stock priority"},
        {"vaccine": "Anthrax", "interval": "Annually", "notes": "In anthrax-prone zones"},
    ],
    "Goat": [
        {"vaccine": "PPR (Peste des Petits Ruminants)", "interval": "Annually", "notes": "Essential for all goats"},
        {"vaccine": "CCPP", "interval": "Annually", "notes": "Contagious caprine pleuropneumonia"},
        {"vaccine": "Enterotoxemia", "interval": "Every 6 months", "notes": "Especially before lush pasture"},
    ],
    "Poultry": [
        {"vaccine": "Newcastle Disease", "interval": "Every 3 months", "notes": "Critical for free-range flocks"},
        {"vaccine": "Gumboro (IBD)", "interval": "At 2-3 weeks", "notes": "Day-old and booster"},
        {"vaccine": "Fowl Pox", "interval": "At 6-8 weeks", "notes": "Wing-web method"},
        {"vaccine": "Marek's Disease", "interval": "At day 1", "notes": "Hatchery vaccination"},
    ],
}


def show_livestock():
    user_id = st.session_state["user"]["id"]

    st.markdown("""
    <div style="background: linear-gradient(135deg, #7c3aed 0%, #a855f7 100%); border-radius: 16px; padding: 2rem; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0 0 0.5rem; font-family: 'Poppins', sans-serif; font-size: 1.8rem;">Livestock Management</h1>
        <p style="margin: 0; opacity: 0.9;">Track animals, health records, vaccinations, and herd analytics</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["Herd Registry", "Health Records", "Vaccination Schedule", "Herd Analytics"])

    with tab1:
        _herd_registry(user_id)
    with tab2:
        _health_records(user_id)
    with tab3:
        _vaccination_schedule()
    with tab4:
        _herd_analytics(user_id)


def _herd_registry(user_id):
    st.subheader("Register Animal")
    with st.form("livestock_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            animal_type = st.selectbox("Animal Type", ANIMAL_TYPES)
            name = st.text_input("Name/ID", placeholder="e.g., Bessie or #045")
        with col2:
            breed_options = BREEDS.get(animal_type, ["Mixed", "Other"])
            breed = st.selectbox("Breed", breed_options)
            tag_id = st.text_input("Tag/Ear Tag Number", placeholder="e.g., KE-2024-001")
        with col3:
            gender = st.selectbox("Gender", ["Female", "Male"])
            dob = st.date_input("Date of Birth", date.today())

        col4, col5 = st.columns(2)
        with col4:
            weight = st.number_input("Weight (kg)", min_value=0.0, step=0.5, value=0.0)
            health = st.selectbox("Health Status", HEALTH_STATUSES)
        with col5:
            notes = st.text_area("Notes", placeholder="Any special conditions, markings, etc.", height=100)

        if st.form_submit_button("Register Animal", use_container_width=True):
            if not name:
                st.error("Animal name/ID is required.")
            else:
                execute_query(
                    """INSERT INTO livestock (user_id, animal_type, breed, tag_id, name, date_of_birth, gender, health_status, weight_kg, notes)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (user_id, animal_type, breed, tag_id, name, dob, gender, health.lower(), weight if weight > 0 else None, notes)
                )
                st.success(f"{animal_type} '{name}' registered successfully!")
                st.rerun()

    st.markdown("---")
    st.subheader("Your Animals")

    animals = fetch_all(
        "SELECT * FROM livestock WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,)
    )

    if not animals:
        st.info("No animals registered yet. Add your first animal above.")
        return

    status_colors = {"healthy": "#22c55e", "sick": "#ef4444", "under treatment": "#f59e0b", "recovering": "#3b82f6", "quarantined": "#7c2d12"}
    type_emojis = {"Cattle": "🐄", "Goat": "🐐", "Sheep": "🐑", "Poultry": "🐔", "Pig": "🐷", "Rabbit": "🐰", "Donkey": "🫏", "Camel": "🐪", "Fish": "🐟"}

    for a in animals:
        hs = a["health_status"] or "healthy"
        color = status_colors.get(hs, "#6b7280")
        emoji = type_emojis.get(a["animal_type"], "🐾")
        safe_name = html.escape(str(a["name"] or ""))
        safe_breed = html.escape(str(a["breed"] or ""))
        safe_tag = html.escape(str(a["tag_id"] or "N/A"))

        weight_str = f'{a["weight_kg"]} kg' if a["weight_kg"] else "Not recorded"

        st.markdown(f"""
        <div style="border: 1px solid #e2e8f0; border-left: 4px solid {color}; border-radius: 10px; padding: 1rem 1.25rem; margin-bottom: 0.75rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div style="display: flex; align-items: center; gap: 0.5rem;">
                    <span style="font-size: 1.5rem;">{emoji}</span>
                    <div>
                        <span style="font-weight: 600; font-size: 1.05rem;">{safe_name}</span>
                        <span style="color: var(--text-muted); font-size: 0.85rem;"> &middot; {safe_breed} {html.escape(a['animal_type'])}</span>
                    </div>
                </div>
                <span style="background: {color}22; color: {color}; padding: 2px 10px; border-radius: 12px; font-size: 0.78rem; font-weight: 600;">{hs.title()}</span>
            </div>
            <p style="margin: 0.4rem 0 0; font-size: 0.85rem; color: var(--text-secondary);">
                Tag: {safe_tag} &middot; {html.escape(a['gender'] or 'N/A')} &middot; Weight: {weight_str} &middot; Born: {a['date_of_birth'] or 'Unknown'}
            </p>
        </div>
        """, unsafe_allow_html=True)

    col_d1, col_d2 = st.columns([4, 1])
    with col_d2:
        del_id = st.number_input("Animal ID to delete", min_value=1, step=1, key="ls_del")
        if st.button("Delete", key="ls_del_btn"):
            execute_query("DELETE FROM livestock WHERE id = %s AND user_id = %s", (del_id, user_id))
            st.rerun()


def _health_records(user_id):
    animals = fetch_all("SELECT id, name, animal_type FROM livestock WHERE user_id = %s ORDER BY name", (user_id,))

    if not animals:
        st.info("Register animals first to log health records.")
        return

    st.subheader("Log Health Record")
    with st.form("health_form"):
        col1, col2 = st.columns(2)
        with col1:
            animal_options = {a["id"]: f'{a["name"]} ({a["animal_type"]})' for a in animals}
            selected_animal = st.selectbox("Select Animal", list(animal_options.keys()), format_func=lambda x: animal_options[x])
            record_type = st.selectbox("Record Type", RECORD_TYPES)
            record_date = st.date_input("Date", date.today())
        with col2:
            description = st.text_area("Description", placeholder="Symptoms, diagnosis, observations...")
            treatment = st.text_input("Treatment/Medicine", placeholder="e.g., Ivermectin 1ml/50kg")
            vet_name = st.text_input("Vet/Attendant", placeholder="Optional")
            cost = st.number_input("Cost (KES)", min_value=0.0, step=50.0, value=0.0)

        if st.form_submit_button("Save Health Record", use_container_width=True):
            execute_query(
                """INSERT INTO livestock_health_records (livestock_id, user_id, record_type, description, treatment, vet_name, cost, record_date)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (selected_animal, user_id, record_type, description, treatment, vet_name, cost if cost > 0 else None, record_date)
            )
            st.success("Health record saved!")
            st.rerun()

    st.markdown("---")
    st.subheader("Health History")

    records = fetch_all(
        """SELECT lhr.*, l.name as animal_name, l.animal_type
           FROM livestock_health_records lhr
           JOIN livestock l ON l.id = lhr.livestock_id
           WHERE lhr.user_id = %s ORDER BY lhr.record_date DESC LIMIT 20""",
        (user_id,)
    )

    if not records:
        st.info("No health records yet.")
        return

    for r in records:
        type_colors = {"Vaccination": "#22c55e", "Treatment": "#ef4444", "Deworming": "#3b82f6", "Checkup": "#6b7280", "Surgery": "#dc2626"}
        color = type_colors.get(r["record_type"], "#6b7280")

        st.markdown(f"""
        <div style="border: 1px solid #e2e8f0; border-radius: 10px; padding: 0.9rem 1.1rem; margin-bottom: 0.6rem;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <div>
                    <span style="background: {color}22; color: {color}; padding: 2px 8px; border-radius: 8px; font-size: 0.78rem; font-weight: 600;">{html.escape(r['record_type'])}</span>
                    <span style="font-weight: 600; margin-left: 0.5rem;">{html.escape(str(r['animal_name']))}</span>
                    <span style="color: var(--text-muted); font-size: 0.85rem;"> ({html.escape(str(r['animal_type']))})</span>
                </div>
                <span style="font-size: 0.82rem; color: var(--text-muted);">{r['record_date']}</span>
            </div>
            <p style="margin: 0.3rem 0 0; font-size: 0.85rem; color: var(--text-secondary);">
                {html.escape(str(r['description'] or 'No description'))}
                {f' &middot; <strong>Treatment:</strong> {html.escape(str(r["treatment"]))}' if r['treatment'] else ''}
                {f' &middot; <strong>Cost:</strong> KES {r["cost"]:,.0f}' if r['cost'] else ''}
            </p>
        </div>
        """, unsafe_allow_html=True)


def _vaccination_schedule():
    st.subheader("Recommended Vaccination Schedule (Kenya)")
    selected = st.selectbox("Select Animal Type", list(VACCINATION_SCHEDULE.keys()), key="vax_animal")
    vaccines = VACCINATION_SCHEDULE.get(selected, [])

    for v in vaccines:
        st.markdown(f"""
        <div style="border: 1px solid #bbf7d0; border-radius: 10px; padding: 1rem; margin-bottom: 0.6rem; background: #f0fdf4;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                <span style="font-weight: 600;">💉 {html.escape(v['vaccine'])}</span>
                <span style="background: #dcfce7; color: #166534; padding: 2px 10px; border-radius: 10px; font-size: 0.8rem;">{html.escape(v['interval'])}</span>
            </div>
            <p style="margin: 0.3rem 0 0; font-size: 0.85rem; color: #15803d;">{html.escape(v['notes'])}</p>
        </div>
        """, unsafe_allow_html=True)


def _herd_analytics(user_id):
    animals = fetch_all("SELECT * FROM livestock WHERE user_id = %s", (user_id,))

    if not animals:
        st.info("No livestock data to analyze yet.")
        return

    st.subheader("Herd Overview")
    total = len(animals)
    healthy = sum(1 for a in animals if a["health_status"] == "healthy")
    sick = sum(1 for a in animals if a["health_status"] in ["sick", "under treatment"])

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Animals", total)
    col2.metric("Healthy", healthy)
    col3.metric("Needs Attention", sick)

    col_a, col_b = st.columns(2)
    with col_a:
        type_counts = {}
        for a in animals:
            t = a["animal_type"]
            type_counts[t] = type_counts.get(t, 0) + 1
        fig = px.pie(names=list(type_counts.keys()), values=list(type_counts.values()), title="Animals by Type")
        fig.update_layout(height=350, margin=dict(t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        health_counts = {}
        for a in animals:
            h = (a["health_status"] or "healthy").title()
            health_counts[h] = health_counts.get(h, 0) + 1
        fig2 = px.bar(
            x=list(health_counts.keys()), y=list(health_counts.values()),
            title="Health Status Distribution",
            color_discrete_sequence=["#7c3aed"]
        )
        fig2.update_layout(height=350, margin=dict(t=40, b=20))
        st.plotly_chart(fig2, use_container_width=True)
