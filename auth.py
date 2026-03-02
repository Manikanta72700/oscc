import streamlit as st
import pandas as pd
import os
import datetime
import smtplib
from email.mime.text import MIMEText
import random
from config import SENDER_EMAIL, SENDER_PASSWORD

def safe_rerun():
    if hasattr(st, 'rerun'):
        st.rerun()
    else:
        st.experimental_rerun()

def manage_users(action, username=None, password=None):
    file_path = 'users.csv'
    if not os.path.exists(file_path):
        pd.DataFrame({'username': ['admin'], 'password': ['admin']}).to_csv(file_path, index=False)
    
    try:
        users_df = pd.read_csv(file_path, dtype=str)
    except:
        users_df = pd.DataFrame({'username': ['admin'], 'password': ['admin']})

    if action == 'validate':
        if username == 'admin' and password == 'admin': return True
        return not users_df[(users_df['username'] == str(username)) & (users_df['password'] == str(password))].empty

    elif action == 'register':
        if username in users_df['username'].astype(str).values:
            return False
        new_user = pd.DataFrame({'username': [username], 'password': [password]})
        pd.concat([users_df, new_user], ignore_index=True).to_csv(file_path, index=False)
        return True

    elif action == 'user_exists':
        return username in users_df['username'].astype(str).values

    elif action == 'update_password':
        if username not in users_df['username'].astype(str).values:
            return False # User does not exist
        users_df.loc[users_df['username'] == str(username), 'password'] = str(password)
        users_df.to_csv(file_path, index=False)
        return True

    return False

def log_user_activity(username, action, detail):
    file_path = 'user_history.csv'
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_data = pd.DataFrame([[timestamp, username, action, detail]], columns=['Timestamp', 'Username', 'Action', 'Detail'])
    try:
        if not os.path.exists(file_path):
            new_data.to_csv(file_path, index=False)
        else:
            new_data.to_csv(file_path, mode='a', header=False, index=False)
    except Exception as e:
        print(f"Logging failed: {e}")

def get_user_credentials(username):
    try:
        u_df = pd.read_csv('users.csv', dtype=str)
        pwd = u_df.loc[u_df['username'] == username, 'password'].values
        if len(pwd) > 0:
            return pwd[0]
    except:
        pass
    return None

def get_user_history(username):
    if os.path.exists('user_history.csv'):
        h_df = pd.read_csv('user_history.csv')
        return h_df[h_df['Username'] == username][['Timestamp', 'Action', 'Detail']]
    return pd.DataFrame()

def send_verification_email(to_email, code):
    msg = MIMEText(f"Your OSCC Diagnosis verification code is: {code}")
    msg['Subject'] = "Verification Code"
    msg['From'] = SENDER_EMAIL
    msg['To'] = to_email

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587, timeout=5)
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        server.quit()
        return True
    except Exception as e:
        print(f"❌ Email failed: {e}")
        return False 

def render_login():
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] { background-color: #ffffff; }
    [data-testid="stHeader"] { background-color: #ffffff; }
    .login-container {
        text-align: center; 
        padding-top: 50px;
        font-family: 'Arial', sans-serif;
        color: #202124;
        animation: fadeIn 0.8s ease-in-out;
    }
    @keyframes fadeIn {
        0% { opacity: 0; transform: translateY(20px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    .g-logo { font-size: 24px; font-weight: bold; margin-bottom: 10px; }
    .g-logo span:nth-child(1) { color: #4285F4; }
    .g-logo span:nth-child(2) { color: #EA4335; }
    .g-logo span:nth-child(3) { color: #FBBC05; }
    .g-logo span:nth-child(4) { color: #4285F4; }
    .g-logo span:nth-child(5) { color: #34A853; }
    .g-logo span:nth-child(6) { color: #EA4335; }
    .sign-in { font-size: 24px; margin-bottom: 10px; }
    .continue { font-size: 16px; margin-bottom: 30px; }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.session_state.auth_mode == 'login':
            st.markdown("""
            <div class="login-container">
                <div class="g-logo"><span>G</span><span>o</span><span>o</span><span>g</span><span>l</span><span>e</span></div>
                <div class="sign-in">Sign in</div>
                <div class="continue">to continue to OSCC Diagnosis</div>
            </div>
            """, unsafe_allow_html=True)
            
            with st.form("login"):
                email = st.text_input("Email or phone")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Next", use_container_width=True)
                
                if submit:
                    if manage_users('validate', email, password):
                        st.session_state.logged_in = True
                        st.session_state.username = email
                        log_user_activity(email, 'Login', 'User logged in')
                        safe_rerun()
                    else:
                        st.error("Invalid credentials.")
            
            col1, col2 = st.columns([1, 2])
            with col1:
                if st.button("Forgot Password?"):
                    st.session_state.auth_mode = 'forgot_password'
                    if 'forgot_step' in st.session_state:
                        del st.session_state.forgot_step
                    safe_rerun()

            if st.button("Create account", use_container_width=True):
                st.session_state.auth_mode = 'register'
                safe_rerun()
                
        elif st.session_state.auth_mode == 'register':
            # Registration logic
            render_register()

        elif st.session_state.auth_mode == 'forgot_password':
            render_forgot_password()

def render_forgot_password():
    st.markdown("""
    <div class="login-container">
        <div class="g-logo"><span>G</span><span>o</span><span>o</span><span>g</span><span>l</span><span>e</span></div>
        <div class="sign-in">Account Recovery</div>
    </div>
    """, unsafe_allow_html=True)

    if 'forgot_step' not in st.session_state:
        st.session_state.forgot_step = 1

    # Step 1: Get email and send code
    if st.session_state.forgot_step == 1:
        st.markdown('<div class="continue">Enter your email to begin recovery</div>', unsafe_allow_html=True)
        with st.form("forgot_step1"):
            email = st.text_input("Email")
            submit = st.form_submit_button("Next", use_container_width=True)

            if submit:
                if manage_users('user_exists', username=email):
                    code = str(random.randint(100000, 999999))
                    email_status = send_verification_email(email, code)
                    st.session_state.forgot_code = code
                    st.session_state.forgot_email = email
                    st.session_state.forgot_step = 2
                    st.session_state.email_status = email_status
                    safe_rerun()
                else:
                    st.error("Couldn't find your Google Account.")
    
    # Step 2: Verify code and set new password
    elif st.session_state.forgot_step == 2:
        if st.session_state.get('email_status'):
            st.success(f"A verification code was sent to {st.session_state.forgot_email}")
        else:
            st.warning(f"⚠️ Email failed. Use this code to verify: **{st.session_state.forgot_code}**")

        with st.form("forgot_step2"):
            user_code = st.text_input("Enter Verification Code")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            verify_btn = st.form_submit_button("Reset Password", use_container_width=True)

            if verify_btn:
                if user_code != st.session_state.forgot_code:
                    st.error("Invalid verification code.")
                elif new_password != confirm_password:
                    st.error("Passwords do not match.")
                elif not new_password:
                    st.error("Password cannot be empty.")
                else:
                    # Update the password
                    if manage_users('update_password', username=st.session_state.forgot_email, password=new_password):
                        st.success("Password updated successfully! Please sign in.")
                        log_user_activity(st.session_state.forgot_email, 'Password Reset', 'User reset their password.')
                        # Clean up session state and go to login
                        del st.session_state.forgot_step
                        del st.session_state.forgot_code
                        del st.session_state.forgot_email
                        st.session_state.auth_mode = 'login'
                        safe_rerun()
                    else:
                        st.error("An error occurred while updating the password.")

    if st.button("Sign in instead"):
        st.session_state.auth_mode = 'login'
        if 'forgot_step' in st.session_state:
            del st.session_state.forgot_step
        if 'forgot_code' in st.session_state:
            del st.session_state.forgot_code
        if 'forgot_email' in st.session_state:
            del st.session_state.forgot_email
        safe_rerun()

def render_register():
    st.markdown("""
    <div class="login-container">
        <div class="g-logo"><span>G</span><span>o</span><span>o</span><span>g</span><span>l</span><span>e</span></div>
        <div class="sign-in">Create your Google Account</div>
        <div class="continue">to continue to OSCC Diagnosis</div>
    </div>
    """, unsafe_allow_html=True)
    
    if 'reg_step' not in st.session_state:
        st.session_state.reg_step = 1
    
    if st.session_state.reg_step == 1:
        with st.form("register_step1"):
            c1, c2 = st.columns(2)
            with c1: st.text_input("First name")
            with c2: st.text_input("Last name")
            email = st.text_input("Email (Gmail)")
            password = st.text_input("Password", type="password")
            confirm = st.text_input("Confirm", type="password")
            submit = st.form_submit_button("Next", use_container_width=True)
            
            if submit:
                if password != confirm:
                    st.error("Passwords do not match")
                elif not email or not password:
                    st.error("All fields are required")
                else:
                    code = str(random.randint(100000, 999999))
                    email_status = send_verification_email(email, code)
                    st.session_state.reg_code = code
                    st.session_state.reg_data = {'username': email, 'password': password}
                    st.session_state.reg_step = 2
                    st.session_state.email_status = email_status
                    safe_rerun()
    
    elif st.session_state.reg_step == 2:
        if st.session_state.get('email_status'):
            st.success(f"Verification code sent to {st.session_state.reg_data['username']}")
        else:
            st.warning(f"⚠️ Email failed. Use this code to verify: **{st.session_state.reg_code}**")
        
        with st.form("register_step2"):
            user_code = st.text_input("Enter Verification Code")
            verify_btn = st.form_submit_button("Verify & Create", use_container_width=True)
            
            if verify_btn:
                if user_code == st.session_state.reg_code:
                    if manage_users('register', st.session_state.reg_data['username'], st.session_state.reg_data['password']):
                        st.success("Account created! Please sign in.")
                        st.session_state.auth_mode = 'login'
                        del st.session_state.reg_step
                        del st.session_state.reg_code
                        del st.session_state.reg_data
                        safe_rerun()
                    else:
                        st.error("User already exists.")
                        st.session_state.reg_step = 1
                        safe_rerun()
                else:
                    st.error("Invalid code. Please try again.")
        
        if st.button("Back"):
            st.session_state.reg_step = 1
            safe_rerun()
    
    if st.button("Sign in instead", use_container_width=True):
        st.session_state.auth_mode = 'login'
        safe_rerun()