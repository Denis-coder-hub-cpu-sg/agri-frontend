import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import base64
import os
from html import escape as html_escape
from backend.db import fetch_all, fetch_one


def get_image_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None


def show_dashboard():
    user = st.session_state.get("user", {})
    user_id = user.get("id")
    name = html_escape(user.get("name", "Farmer"))

    hero_b64 = get_image_base64("assets/images/hero_banner.png")
    if hero_b64:
        st.markdown(f"""
        <div style="position: relative; border-radius: 20px; overflow: hidden; margin-bottom: 1.5rem; box-shadow: 0 10px 30px rgba(0,0,0,0.12);">
            <img src="data:image/png;base64,{hero_b64}" style="width: 100%; height: 220px; object-fit: cover; display: block;">
            <div style="position: absolute; inset: 0; background: linear-gradient(135deg, rgba(6,78,59,0.85) 0%, rgba(4,120,87,0.7) 50%, rgba(5,150,105,0.5) 100%); display: flex; flex-direction: column; justify-content: center; padding: 2rem 2.5rem;">
                <h1 style="color: white; font-family: 'Poppins', sans-serif; font-size: 1.8rem; margin: 0 0 0.25rem 0;">Welcome back, {name}</h1>
                <p style="color: rgba(255,255,255,0.9); font-size: 1rem; margin: 0;">Here's an overview of your farm activity and insights</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="hero-section">
            <h1 style="color: white;">Welcome back, {name}</h1>
            <p>Here's an overview of your farm activity and insights</p>
        </div>
        """, unsafe_allow_html=True)

    total_crops = fetch_one("SELECT COUNT(*) as count FROM crops WHERE user_id = %s", (user_id,))
    active_listings = fetch_one("SELECT COUNT(*) as count FROM market WHERE user_id = %s", (user_id,))
    diseases_detected = fetch_one(
        "SELECT COUNT(*) as count FROM crops WHERE user_id = %s AND disease_detected IS NOT NULL AND disease_detected != ''",
        (user_id,),
    )
    iot_devices = fetch_one("SELECT COUNT(*) as count FROM iot_devices WHERE user_id = %s AND is_active = true", (user_id,))
    livestock_count = fetch_one("SELECT COUNT(*) as count FROM livestock WHERE user_id = %s", (user_id,))
    pest_active = fetch_one("SELECT COUNT(*) as count FROM pest_management WHERE user_id = %s AND treatment_status != 'resolved'", (user_id,))

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    stats = [
        (c1, "🌱", total_crops["count"] if total_crops else 0, "Crops"),
        (c2, "🛒", active_listings["count"] if active_listings else 0, "Listings"),
        (c3, "🔬", diseases_detected["count"] if diseases_detected else 0, "Diseases"),
        (c4, "📡", iot_devices["count"] if iot_devices else 0, "Sensors"),
        (c5, "🐄", livestock_count["count"] if livestock_count else 0, "Livestock"),
        (c6, "🐛", pest_active["count"] if pest_active else 0, "Active Pests"),
    ]
    for col, icon, val, label in stats:
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">{icon}</div>
                <div class="stat-value">{val}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_weather, col_finance = st.columns(2)

    with col_weather:
        st.markdown("#### Weather & Alerts")
        try:
            from backend.weather import get_weather_data
            weather = get_weather_data("Nairobi")
            if weather:
                current = weather.get("current", {})
                temp = current.get("temperature", "N/A")
                humidity = current.get("humidity", "N/A")
                condition = current.get("condition", "Clear")
                wind = current.get("wind_speed", "N/A")

                st.markdown(f"""
                <div style="background: linear-gradient(135deg, #0ea5e9 0%, #38bdf8 100%); border-radius: 14px; padding: 1.25rem; color: white; margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <p style="margin: 0; font-size: 0.85rem; opacity: 0.9;">Nairobi, Kenya</p>
                            <p style="margin: 0; font-size: 2.5rem; font-weight: 700; font-family: 'Poppins', sans-serif;">{temp}°C</p>
                            <p style="margin: 0; font-size: 0.9rem;">{html_escape(str(condition))}</p>
                        </div>
                        <div style="text-align: right;">
                            <p style="margin: 0; font-size: 0.85rem;">💧 {humidity}%</p>
                            <p style="margin: 0; font-size: 0.85rem;">💨 {wind} km/h</p>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                alerts = weather.get("alerts", [])
                if alerts:
                    for alert in alerts[:2]:
                        sev = alert.get("severity", "info")
                        alert_colors = {"high": "#ef4444", "medium": "#f59e0b", "low": "#3b82f6"}
                        ac = alert_colors.get(sev, "#6b7280")
                        st.markdown(f"""
                        <div style="border-left: 3px solid {ac}; background: {ac}11; border-radius: 0 8px 8px 0; padding: 0.6rem 0.8rem; margin-bottom: 0.5rem;">
                            <p style="margin: 0; font-size: 0.82rem; font-weight: 600; color: {ac};">{html_escape(str(alert.get('title', 'Alert')))}</p>
                            <p style="margin: 0; font-size: 0.78rem; color: var(--text-muted);">{html_escape(str(alert.get('description', '')))}</p>
                        </div>
                        """, unsafe_allow_html=True)
        except Exception:
            st.info("Weather data unavailable. Check the Weather page for details.")

        pests = fetch_all(
            "SELECT pest_name, severity, crop_affected FROM pest_management WHERE user_id = %s AND treatment_status != 'resolved' ORDER BY created_at DESC LIMIT 3",
            (user_id,)
        )
        if pests:
            st.markdown("<p style='font-weight: 600; font-size: 0.9rem; margin-top: 0.5rem;'>Active Pest Alerts</p>", unsafe_allow_html=True)
            for p in pests:
                sev_colors = {"critical": "#7c2d12", "high": "#ef4444", "medium": "#f59e0b", "low": "#22c55e"}
                pc = sev_colors.get(p["severity"], "#6b7280")
                st.markdown(f"""
                <div style="border-left: 3px solid {pc}; padding: 0.4rem 0.8rem; margin-bottom: 0.4rem; background: {pc}08; border-radius: 0 6px 6px 0;">
                    <span style="font-size: 0.82rem; font-weight: 500;">🐛 {html_escape(str(p['pest_name']))}</span>
                    <span style="font-size: 0.75rem; color: var(--text-muted);"> on {html_escape(str(p['crop_affected'] or 'Unknown'))}</span>
                    <span style="float: right; font-size: 0.72rem; color: {pc}; font-weight: 600;">{(p['severity'] or 'medium').upper()}</span>
                </div>
                """, unsafe_allow_html=True)

    with col_finance:
        st.markdown("#### Financial Summary")
        finances = fetch_all("SELECT * FROM farm_finances WHERE user_id = %s", (user_id,))

        if finances:
            total_income = sum(float(f["amount"]) for f in finances if f["transaction_type"] == "income")
            total_expense = sum(float(f["amount"]) for f in finances if f["transaction_type"] == "expense")
            net = total_income - total_expense

            st.markdown(f"""
            <div style="border: 1px solid #e2e8f0; border-radius: 14px; padding: 1.25rem; margin-bottom: 1rem;">
                <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; text-align: center;">
                    <div>
                        <p style="margin: 0; font-size: 0.78rem; color: var(--text-muted);">Income</p>
                        <p style="margin: 0; font-size: 1.15rem; font-weight: 700; color: #22c55e;">KES {total_income:,.0f}</p>
                    </div>
                    <div>
                        <p style="margin: 0; font-size: 0.78rem; color: var(--text-muted);">Expenses</p>
                        <p style="margin: 0; font-size: 1.15rem; font-weight: 700; color: #ef4444;">KES {total_expense:,.0f}</p>
                    </div>
                    <div>
                        <p style="margin: 0; font-size: 0.78rem; color: var(--text-muted);">Net</p>
                        <p style="margin: 0; font-size: 1.15rem; font-weight: 700; color: {'#22c55e' if net >= 0 else '#ef4444'};">KES {net:,.0f}</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            expense_by_cat = {}
            for f in finances:
                if f["transaction_type"] == "expense":
                    cat = f["category"]
                    expense_by_cat[cat] = expense_by_cat.get(cat, 0) + float(f["amount"])
            if expense_by_cat:
                sorted_exp = sorted(expense_by_cat.items(), key=lambda x: x[1], reverse=True)[:5]
                st.markdown("<p style='font-weight: 600; font-size: 0.9rem;'>Top Expenses</p>", unsafe_allow_html=True)
                for cat, amt in sorted_exp:
                    pct = amt / total_expense * 100 if total_expense > 0 else 0
                    st.markdown(f"""
                    <div style="margin-bottom: 0.5rem;">
                        <div style="display: flex; justify-content: space-between; font-size: 0.82rem;">
                            <span>{html_escape(cat)}</span>
                            <span style="font-weight: 600;">KES {amt:,.0f} ({pct:.0f}%)</span>
                        </div>
                        <div style="height: 6px; background: #f1f5f9; border-radius: 10px; overflow: hidden;">
                            <div style="height: 100%; width: {pct}%; background: #ef4444; border-radius: 10px;"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("No financial data yet. Track your income and expenses in Farm Finances.")
            if st.button("Go to Farm Finances", key="dash_to_finances"):
                st.session_state["page"] = "Farm Finances"
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### Crop Distribution")
        crop_dist = fetch_all(
            "SELECT crop_name, COUNT(*) as count FROM crops WHERE user_id = %s AND crop_name IS NOT NULL GROUP BY crop_name ORDER BY count DESC",
            (user_id,),
        )
        if crop_dist:
            fig = px.pie(
                values=[r["count"] for r in crop_dist],
                names=[r["crop_name"] for r in crop_dist],
                color_discrete_sequence=["#16a34a", "#059669", "#0d9488", "#0891b2", "#2563eb", "#7c3aed"],
                hole=0.4,
            )
            fig.update_layout(
                height=350,
                margin=dict(t=20, b=20, l=20, r=20),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter"),
                legend=dict(orientation="h", yanchor="bottom", y=-0.15),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No crops logged yet. Start by adding crops in Crop Monitoring.")

    with col_right:
        st.markdown("#### Disease Detection Trend")
        disease_trend = fetch_all(
            "SELECT DATE(date_logged) as log_date, COUNT(*) as count FROM crops WHERE user_id = %s AND disease_detected IS NOT NULL AND disease_detected != '' GROUP BY DATE(date_logged) ORDER BY log_date",
            (user_id,),
        )
        if disease_trend:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=[r["log_date"] for r in disease_trend],
                y=[r["count"] for r in disease_trend],
                mode="lines+markers",
                name="Diseases",
                line=dict(color="#dc2626", width=2.5),
                marker=dict(size=8),
                fill="tozeroy",
                fillcolor="rgba(220, 38, 38, 0.08)",
            ))
            fig.update_layout(
                height=350,
                margin=dict(t=20, b=20, l=20, r=20),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Inter"),
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="rgba(0,0,0,0.05)"),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No disease detections yet. Try the Crop Diagnosis feature.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### Quick Access")

    feature_images = {
        "Crop Diagnosis": ("assets/images/crop_maize.png", "AI-powered disease detection from crop photos"),
        "Market": ("assets/images/market_produce.png", "Real-time prices and connect with buyers"),
        "IoT Dashboard": ("assets/images/iot_sensor.png", "Monitor your smart sensors in real-time"),
        "Weather": ("assets/images/weather_station.png", "Localized forecasts and weather alerts"),
    }

    cols = st.columns(4)
    for i, (page_name, (img_path, desc)) in enumerate(feature_images.items()):
        with cols[i]:
            img_b64 = get_image_base64(img_path)
            if img_b64:
                st.markdown(f"""
                <div class="feature-card">
                    <img src="data:image/png;base64,{img_b64}" alt="{page_name}">
                    <div class="card-body">
                        <h3>{page_name}</h3>
                        <p>{desc}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="feature-card">
                    <div style="height: 160px; background: linear-gradient(135deg, var(--primary-100), var(--primary-200)); display: flex; align-items: center; justify-content: center; font-size: 3rem;">🌱</div>
                    <div class="card-body">
                        <h3>{page_name}</h3>
                        <p>{desc}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            if st.button(f"Open {page_name}", use_container_width=True, key=f"quick_{page_name}"):
                st.session_state["page"] = page_name
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### Recent Activity")
    recent = fetch_all(
        "SELECT crop_name, growth_stage, disease_detected, date_logged FROM crops WHERE user_id = %s ORDER BY date_logged DESC LIMIT 8",
        (user_id,),
    )
    if recent:
        for r in recent:
            disease_text = f" &mdash; Disease: <strong>{html_escape(r['disease_detected'])}</strong>" if r.get("disease_detected") else ""
            stage_text = f" | Stage: {html_escape(r['growth_stage'])}" if r.get("growth_stage") else ""
            date_text = r["date_logged"].strftime("%b %d, %Y at %H:%M") if r.get("date_logged") else ""
            crop_name = html_escape(r.get("crop_name", "Unknown"))
            st.markdown(f"""
            <div class="activity-item">
                <div class="activity-dot"></div>
                <div>
                    <div style="font-weight: 500;">🌱 {crop_name}{stage_text}{disease_text}</div>
                    <div style="font-size: 0.8rem; color: var(--text-muted);">{date_text}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No recent activity. Start logging your crops!")
