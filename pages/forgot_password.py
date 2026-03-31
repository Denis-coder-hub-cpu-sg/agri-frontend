import streamlit as st
import base64
import os
from backend.auth import generate_reset_token, verify_reset_token, reset_password_with_token


def get_image_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None


def show_forgot_password():
    hero_b64 = get_image_base64("assets/images/farmer_inspecting.png")

    col_hero, col_form = st.columns([1.2, 1], gap="large")

    with col_hero:
        if hero_b64:
            st.markdown(f"""
            <div style="position: relative; border-radius: 20px; overflow: hidden; box-shadow: 0 20px 40px rgba(0,0,0,0.15);">
                <img src="data:image/png;base64,{hero_b64}" style="width: 100%; height: 580px; object-fit: cover; display: block;">
                <div style="position: absolute; inset: 0; background: linear-gradient(135deg, rgba(6,78,59,0.8) 0%, rgba(5,150,105,0.5) 100%); display: flex; flex-direction: column; justify-content: flex-end; padding: 2.5rem;">
                    <div style="display: flex; gap: 0.5rem; margin-bottom: 1rem;">
                        <span style="background: rgba(255,255,255,0.2); border-radius: 20px; padding: 0.3rem 0.8rem; font-size: 0.85rem; color: white;">🔒 Secure Reset</span>
                        <span style="background: rgba(255,255,255,0.2); border-radius: 20px; padding: 0.3rem 0.8rem; font-size: 0.85rem; color: white;">⏱️ Valid 1 Hour</span>
                    </div>
                    <h2 style="color: white; font-family: 'Poppins', sans-serif; font-size: 1.8rem; margin-bottom: 0.5rem;">Account Recovery</h2>
                    <p style="color: rgba(255,255,255,0.9); font-size: 1rem; margin: 0;">We'll send a secure reset code so you can regain access to your account.</p>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col_form:
        st.markdown("""
        <div class="brand-header">
            <div style="width: 64px; height: 64px; border-radius: 50%; background: linear-gradient(135deg, #064e3b, #059669); display: flex; align-items: center; justify-content: center; margin: 0 auto 1rem; box-shadow: 0 8px 24px rgba(22,163,74,0.3);">
                <span style="font-size: 1.8rem;">🔑</span>
            </div>
            <h1>Forgot Password?</h1>
            <p>No worries — we'll help you reset it</p>
        </div>
        """, unsafe_allow_html=True)

        step = st.session_state.get("reset_step", "request")

        if step == "request":
            _show_request_step()
        elif step == "verify":
            _show_verify_step()
        elif step == "success":
            _show_success_step()

        st.markdown("""
        <div style="text-align: center; margin-top: 1.5rem;">
            <hr style="border: none; border-top: 1px solid var(--border); margin-bottom: 1rem;">
        </div>
        """, unsafe_allow_html=True)

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("← Back to Sign In", use_container_width=True, key="back_to_login"):
                for k in ["reset_step", "reset_token", "reset_email", "reset_email_sent"]:
                    st.session_state.pop(k, None)
                st.session_state["page"] = "Login"
                st.rerun()
        with col_b:
            if st.button("Create Account", use_container_width=True, key="to_signup"):
                for k in ["reset_step", "reset_token", "reset_email", "reset_email_sent"]:
                    st.session_state.pop(k, None)
                st.session_state["page"] = "Signup"
                st.rerun()


def _show_request_step():
    st.markdown("""
    <div style="background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 12px; padding: 1rem 1.25rem; margin-bottom: 1.5rem;">
        <p style="margin: 0; font-size: 0.9rem; color: #1e40af;">
            <strong>📧 How it works:</strong> Enter your registered email. We'll send a secure reset code you can use to set a new password.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("reset_request_form"):
        email = st.text_input(
            "Registered Email Address",
            placeholder="Enter the email you used to sign up",
        )
        submitted = st.form_submit_button("Send Reset Code", use_container_width=True)

        if submitted:
            if not email:
                st.error("Please enter your email address.")
            elif "@" not in email:
                st.error("Please enter a valid email address.")
            else:
                with st.spinner("Verifying account..."):
                    token, result, email_sent = generate_reset_token(email)
                if token:
                    st.session_state["reset_token"] = token
                    st.session_state["reset_email"] = email
                    st.session_state["reset_email_sent"] = email_sent
                    st.session_state["reset_step"] = "verify"
                    st.rerun()
                else:
                    st.error(result)


def _show_verify_step():
    email = st.session_state.get("reset_email", "")
    token = st.session_state.get("reset_token", "")
    email_sent = st.session_state.get("reset_email_sent", False)

    masked_email = email[:3] + "***" + email[email.index("@"):] if "@" in email and len(email) > 5 else email

    if email_sent:
        st.markdown(f"""
        <div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 12px; padding: 1.25rem; margin-bottom: 1.5rem;">
            <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.75rem;">
                <span style="font-size: 1.5rem;">✅</span>
                <div>
                    <p style="margin: 0; font-weight: 600; color: #166534;">Reset code sent!</p>
                    <p style="margin: 0; font-size: 0.85rem; color: #15803d;">Check your inbox at <strong>{masked_email}</strong> for the reset code.</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 12px; padding: 1.25rem; margin-bottom: 1.5rem;">
            <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.75rem;">
                <span style="font-size: 1.5rem;">✅</span>
                <div>
                    <p style="margin: 0; font-weight: 600; color: #166534;">Account verified!</p>
                    <p style="margin: 0; font-size: 0.85rem; color: #15803d;">Reset code generated for <strong>{email}</strong></p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        with st.expander("🔑 View Your Reset Code (Demo Mode)", expanded=True):
            st.markdown(f"""
            <div style="background: #1e293b; border-radius: 10px; padding: 1rem; margin-bottom: 0.5rem;">
                <p style="font-family: 'Courier New', monospace; font-size: 0.75rem; color: #94a3b8; margin: 0 0 0.25rem;">Your reset code (valid for 1 hour):</p>
                <code style="font-size: 0.8rem; color: #4ade80; word-break: break-all; line-height: 1.6;">{token}</code>
            </div>
            <p style="font-size: 0.8rem; color: var(--text-muted); margin: 0;">Email service not configured. Set SENDGRID_API_KEY to deliver codes via email.</p>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### Set Your New Password")

    with st.form("reset_verify_form"):
        entered_token = st.text_input(
            "Reset Code",
            placeholder="Paste your reset code here",
        )
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            new_password = st.text_input("New Password", type="password", placeholder="At least 6 characters")
        with col_p2:
            confirm_password = st.text_input("Confirm Password", type="password", placeholder="Repeat new password")

        submitted = st.form_submit_button("Reset Password", use_container_width=True)

        if submitted:
            if not entered_token or not new_password or not confirm_password:
                st.error("Please fill in all fields.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif len(new_password) < 6:
                st.error("Password must be at least 6 characters.")
            else:
                with st.spinner("Resetting password..."):
                    success, message = reset_password_with_token(entered_token.strip(), new_password)
                if success:
                    st.session_state["reset_step"] = "success"
                    for k in ["reset_token", "reset_email", "reset_email_sent"]:
                        st.session_state.pop(k, None)
                    st.rerun()
                else:
                    st.error(message)

    if st.button("← Use a different email", key="back_to_request"):
        for k in ["reset_step", "reset_token", "reset_email", "reset_email_sent"]:
            st.session_state.pop(k, None)
        st.session_state["reset_step"] = "request"
        st.rerun()


def _show_success_step():
    st.markdown("""
    <div style="text-align: center; padding: 2rem 1rem;">
        <div style="width: 80px; height: 80px; border-radius: 50%; background: linear-gradient(135deg, #16a34a, #059669); display: flex; align-items: center; justify-content: center; margin: 0 auto 1.5rem; box-shadow: 0 8px 24px rgba(22,163,74,0.35);">
            <span style="font-size: 2.5rem;">🎉</span>
        </div>
        <h2 style="color: #166534; font-family: 'Poppins', sans-serif; margin-bottom: 0.5rem;">Password Reset!</h2>
        <p style="color: var(--text-secondary); font-size: 1rem; margin-bottom: 2rem;">Your password has been updated successfully. You can now sign in with your new password.</p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Sign In Now →", use_container_width=True, key="goto_login_after_reset"):
        st.session_state.pop("reset_step", None)
        st.session_state["page"] = "Login"
        st.rerun()
