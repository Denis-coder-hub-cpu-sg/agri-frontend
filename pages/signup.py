import streamlit as st
import base64
import os
from backend.auth import create_user
from backend.db import fetch_one


def get_image_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None


def _password_strength(pw):
    score = 0
    if len(pw) >= 8: score += 1
    if len(pw) >= 12: score += 1
    if any(c.isupper() for c in pw): score += 1
    if any(c.isdigit() for c in pw): score += 1
    if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in pw): score += 1
    if score <= 1: return "Weak", "#ef4444", 20
    if score <= 2: return "Fair", "#f59e0b", 45
    if score <= 3: return "Good", "#3b82f6", 70
    return "Strong", "#16a34a", 100


def show_signup():
    farm_b64 = get_image_base64("assets/images/farm_aerial.png")

    col_form, col_hero = st.columns([1, 1.2], gap="large")

    with col_form:
        st.markdown("""
        <div class="brand-header">
            <h1>Join AgriShield AI</h1>
            <p>Create your free account — it takes 30 seconds</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 0.75rem;">
            <div style="opacity:0.55; cursor:default; display:flex; align-items:center; justify-content:center; gap:6px; padding:0.6rem; border-radius:10px; border:1.5px solid #e2e8f0; background:#fff; font-size:0.85rem; font-weight:500; color:#374151;">
                <svg width="18" height="18" viewBox="0 0 24 24"><path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92a5.06 5.06 0 01-2.2 3.32v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.1z"/><path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/><path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/><path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/></svg>
                Sign up with Google
            </div>
            <div style="opacity:0.55; cursor:default; display:flex; align-items:center; justify-content:center; gap:6px; padding:0.6rem; border-radius:10px; border:1.5px solid #e2e8f0; background:#fff; font-size:0.85rem; font-weight:500; color:#374151;">
                <svg width="18" height="18" viewBox="0 0 24 24"><path fill="#333" d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z"/></svg>
                Sign up with GitHub
            </div>
        </div>
        <p style="text-align:center; font-size:0.75rem; color:#94a3b8; margin-bottom:1rem;">Social login coming soon</p>
        <div class="divider-text">or sign up with email</div>
        """, unsafe_allow_html=True)

        with st.form("signup_form"):
            col_n, col_r = st.columns(2)
            with col_n:
                name = st.text_input("Full Name", placeholder="e.g. Jane Wanjiku")
            with col_r:
                role = st.selectbox(
                    "I am a...",
                    ["farmer", "buyer", "agronomist"],
                    format_func=lambda x: {"farmer": "🌾 Farmer", "buyer": "🛒 Buyer", "agronomist": "🔬 Agronomist"}[x]
                )

            email = st.text_input("Email Address", placeholder="you@example.com")

            col_p1, col_p2 = st.columns(2)
            with col_p1:
                password = st.text_input("Password", type="password", placeholder="At least 6 characters", key="pw_input")
            with col_p2:
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Repeat password")

            if password:
                strength_label, strength_color, strength_pct = _password_strength(password)
                st.markdown(f"""
                <div style="margin-top: -0.5rem; margin-bottom: 0.5rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                        <span style="font-size: 0.78rem; color: var(--text-muted);">Password strength</span>
                        <span style="font-size: 0.78rem; font-weight: 600; color: {strength_color};">{strength_label}</span>
                    </div>
                    <div style="height: 5px; background: #e2e8f0; border-radius: 10px; overflow: hidden;">
                        <div style="height: 100%; width: {strength_pct}%; background: {strength_color}; border-radius: 10px; transition: width 0.3s ease;"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.checkbox("I agree to the Terms of Service and Privacy Policy", value=True)
            submitted = st.form_submit_button("Create My Account →", use_container_width=True)

            if submitted:
                if not name or not email or not password or not confirm_password:
                    st.error("Please fill in all required fields.")
                elif password != confirm_password:
                    st.error("Passwords do not match.")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters.")
                elif "@" not in email:
                    st.error("Please enter a valid email address.")
                else:
                    existing = fetch_one("SELECT id FROM users WHERE email = %s", (email,))
                    if existing:
                        st.error("An account with this email already exists. Try signing in.")
                    else:
                        try:
                            create_user(name, email, password, role)
                            st.success("🎉 Account created! Redirecting to sign in...")
                            st.session_state["page"] = "Login"
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error creating account: {e}")

        st.markdown("""
        <div style="margin: 1rem 0; border-top: 1px solid var(--border);"></div>
        """, unsafe_allow_html=True)

        col_a, col_b = st.columns([3, 2])
        with col_a:
            st.markdown("<p style='color: var(--text-secondary); font-size: 0.9rem; margin-top: 0.5rem;'>Already have an account?</p>", unsafe_allow_html=True)
        with col_b:
            if st.button("Sign In →", use_container_width=True, key="go_to_login"):
                st.session_state["page"] = "Login"
                st.rerun()

    with col_hero:
        if farm_b64:
            st.markdown(f"""
            <div style="position: relative; border-radius: 20px; overflow: hidden; box-shadow: 0 20px 40px rgba(0,0,0,0.15);">
                <img src="data:image/png;base64,{farm_b64}" style="width: 100%; height: 680px; object-fit: cover; display: block;">
                <div style="position: absolute; inset: 0; background: linear-gradient(to top, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.1) 60%, transparent 100%);">
                </div>
                <div style="position: absolute; top: 2rem; left: 2rem; right: 2rem;">
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem;">
                        <div style="background: rgba(255,255,255,0.12); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,0.2); border-radius: 12px; padding: 0.9rem; text-align: center;">
                            <div style="font-size: 1.5rem; font-weight: 700; color: white; font-family: 'Poppins', sans-serif;">10K+</div>
                            <div style="font-size: 0.78rem; color: rgba(255,255,255,0.8);">Active Farmers</div>
                        </div>
                        <div style="background: rgba(255,255,255,0.12); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,0.2); border-radius: 12px; padding: 0.9rem; text-align: center;">
                            <div style="font-size: 1.5rem; font-weight: 700; color: white; font-family: 'Poppins', sans-serif;">95%</div>
                            <div style="font-size: 0.78rem; color: rgba(255,255,255,0.8);">Detection Accuracy</div>
                        </div>
                        <div style="background: rgba(255,255,255,0.12); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,0.2); border-radius: 12px; padding: 0.9rem; text-align: center;">
                            <div style="font-size: 1.5rem; font-weight: 700; color: white; font-family: 'Poppins', sans-serif;">26+</div>
                            <div style="font-size: 0.78rem; color: rgba(255,255,255,0.8);">Smart Features</div>
                        </div>
                        <div style="background: rgba(255,255,255,0.12); backdrop-filter: blur(12px); border: 1px solid rgba(255,255,255,0.2); border-radius: 12px; padding: 0.9rem; text-align: center;">
                            <div style="font-size: 1.5rem; font-weight: 700; color: white; font-family: 'Poppins', sans-serif;">Free</div>
                            <div style="font-size: 0.78rem; color: rgba(255,255,255,0.8);">Always & Forever</div>
                        </div>
                    </div>
                </div>
                <div style="position: absolute; bottom: 0; left: 0; right: 0; padding: 2rem;">
                    <h2 style="color: white; font-family: 'Poppins', sans-serif; font-size: 1.5rem; margin-bottom: 0.5rem;">Start Growing Smarter Today</h2>
                    <p style="color: rgba(255,255,255,0.85); font-size: 0.9rem; margin: 0;">Access AI-powered tools, market prices, IoT monitoring, and community support — all in one place.</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
