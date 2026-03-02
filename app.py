import streamlit as st
import pandas as pd
import numpy as np
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix, roc_curve, auc, precision_recall_curve
import plotly.express as px
import plotly.graph_objects as go
import plotly.figure_factory as ff
import os
import warnings

# Import custom modules
import auth
import models

warnings.filterwarnings('ignore')

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="OSCC Deep Learning Diagnosis", layout="wide", page_icon="🧬")

# --- LOGIN SYSTEM ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'auth_mode' not in st.session_state:
    st.session_state.auth_mode = 'login'

if not st.session_state.logged_in:
    auth.render_login()
    st.stop()

# --- NAVIGATION STATE ---
if 'page_selection' not in st.session_state:
    st.session_state.page_selection = 'main'

# --- CUSTOM CSS FOR PROFESSIONAL WHITE THEME ---
st.markdown("""
<style>
/* Global Styles */
body { margin: 0; padding: 0; background: #f0f2f6; color: #31333F; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
.stApp { background: #f0f2f6; }
.stTitle { color: #0e1117; text-align: center; font-weight: bold; }
.stMarkdown { color: #31333F; }
.stMetric { background: #ffffff; border: 1px solid #e0e0e0; border-radius: 10px; padding: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
.stMetric label { color: #555; font-weight: bold; }
.stMetric .metric-value { color: #0e1117; font-size: 2em; font-weight: bold; }
.stDataFrame { background: #ffffff; border: 1px solid #e0e0e0; border-radius: 10px; overflow: hidden; }
.stDataFrame table { color: #31333F; }
.stDataFrame th { background: #f0f2f6; color: #31333F; font-weight: bold; }
.stDataFrame td { background: #ffffff; border-bottom: 1px solid #e0e0e0; }
/* Ghost Buttons */
div.stButton > button:first-child { background-color: transparent; border: 2px solid #e0e0e0; color: #555; border-radius: 12px; font-weight: 600; transition: all 0.3s ease; }
div.stButton > button:first-child:hover { border-color: #0068c9; color: #0068c9; background-color: #f8f9fa; }
div.stButton > button:first-child:active { background-color: #eef; }
.stTabs [data-baseweb="tab-list"] { background: #ffffff; border-radius: 10px; padding: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
.stTabs [data-baseweb="tab"] { color: #31333F; background: transparent; border-radius: 5px; margin: 0 5px; }
.stTabs [data-baseweb="tab"][aria-selected="true"] { background: #e6f3ff; color: #0068c9; font-weight: bold; }
.stSlider { color: #0068c9; }
.stSuccess, .stError { background: #ffffff; border: 1px solid #e0e0e0; border-radius: 5px; padding: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
.stSuccess { border-left: 5px solid #4caf50; }
.stError { border-left: 5px solid #f44336; }
</style>

<style>
/* Top Navigation Bar */
.top-nav {
    display: flex; justify-content: space-between; align-items: center;
    padding: 1rem 0; border-bottom: 1px solid #eee; margin-bottom: 2rem;
}
.brand-text {
    font-size: 1.5rem; font-weight: 700; color: #0068c9; display: flex; align-items: center; gap: 10px;
}
</style>

<style>
/* Smooth Page Transitions */
@keyframes fadeIn {
    0% { opacity: 0; transform: translateY(10px); }
    100% { opacity: 1; transform: translateY(0); }
}
.block-container {
    animation: fadeIn 0.5s ease-in-out;
}
</style>
""", unsafe_allow_html=True)

# --- PROFILE MODAL (Dialog) ---
@st.dialog("👤 User Profile")
def show_profile_modal():
    st.markdown("### Account Details")
    
    col_a, col_b = st.columns([1, 3])
    with col_a:
        st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=80)
    with col_b:
        st.write(f"**Username:** {st.session_state.get('username', 'Unknown')}")
        st.write(f"**Email:** {st.session_state.get('username', 'Unknown')}") # Assuming username is email
        st.caption("Last Password Change: *Not recorded*")

    st.divider()
    
    pwd = auth.get_user_credentials(st.session_state.get('username'))
    st.code(pwd if pwd else "No Password Found", language="text")
    st.caption("👆 Copy your password if needed.")
    
    if st.button("Close", use_container_width=True):
        st.rerun()

# --- PAGE CONTENT (DIAGNOSIS) ---

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.title("🧬 OSCC Diagnosis")
    st.write(f"Welcome, **{st.session_state.get('username', 'User').split('@')[0]}**")
    st.markdown("---")
    
    if st.button("Home", use_container_width=True, icon="🏠"):
        st.session_state.page_selection = 'main'
        st.rerun()
    if st.button("Profile", use_container_width=True, icon="👤"):
        show_profile_modal()
    if st.button("History", use_container_width=True, icon="📜"):
        st.session_state.page_selection = 'history'
        st.rerun()
    
    st.markdown("---")
    if st.button("Sign Out", use_container_width=True, icon="🚪"):
        st.session_state.logged_in = False
        auth.safe_rerun()

# --- HISTORY VIEW ---
if st.session_state.page_selection == 'history':
    st.title("📜 Activity History")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("View your login sessions and dataset upload history below.")
    with col2:
        filter_opt = st.selectbox("Filter Action", ["All", "Login", "Upload"])

    h_df = auth.get_user_history(st.session_state.get('username'))

    if not h_df.empty:
        if filter_opt != "All":
            h_df = h_df[h_df['Action'] == filter_opt]
        st.dataframe(h_df, use_container_width=True, hide_index=True)
    else:
        st.info("No history found for this user.")
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 12px;">
        <p style="margin-bottom: 2px;">OSCC Diagnosis System | Version 1.0 | 2025</p>
        <p style="margin-bottom: 2px;">Powered by Machine Learning & Deep Learning | Built with Streamlit</p>
        <p style="margin-bottom: 0;">For academic research and medical diagnosis support</p>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

st.title("Advanced Genomic-Based Diagnosis")
st.markdown("""
### 🏥 Understanding Oral Squamous Cell Carcinoma (OSCC)
Oral Squamous Cell Carcinoma (OSCC) is the most common malignancy of the oral cavity. Early diagnosis is critical for improving survival rates.

###  Diagnosis using Gene Expression Data
This system utilizes **Deep Learning** to analyze genomic expression patterns. By examining specific biomarkers (**Gene One** and **Gene Two**), the model can detect subtle non-linear relationships indicative of malignancy that traditional methods might miss.

**Instructions:**
Upload your patient gene data (CSV) below to perform a real-time diagnosis using our trained 1D CNN model.
""")

# --- 1. DATA LOADING & TRAINING ---
with st.spinner('Training/Loading models...'):
    model, model_type, scaler, X_test_scaled, y_test, X_test_cnn, cnn_accuracy = models.train_and_get_model()

if model is None:
    st.error("🚨 Error: Model training failed or 'gene_expression.csv' not found.")
    st.stop()

# --- 2. CUSTOM DATASET UPLOAD & DIAGNOSIS ---
st.write("---")
st.header("📤 Upload Patient Data")

uploaded_file = st.file_uploader("Choose a CSV file containing 'Gene One' and 'Gene Two' columns", type="csv")

if uploaded_file is not None:
    try:
        custom_df = pd.read_csv(uploaded_file)

        if {'Gene One', 'Gene Two'}.issubset(custom_df.columns):
            st.success(f"File uploaded successfully! Processing {len(custom_df)} records...")
            
            # Log upload (check to avoid duplicate logging on rerun)
            if 'last_upload' not in st.session_state or st.session_state.last_upload != uploaded_file.name:
                auth.log_user_activity(st.session_state.get('username', 'Unknown'), 'Upload', f"Uploaded {uploaded_file.name} ({len(custom_df)} records)")
                st.session_state.last_upload = uploaded_file.name

            custom_features = scaler.transform(custom_df[['Gene One', 'Gene Two']].values)

            if model_type == "1D CNN":
                custom_features_cnn = custom_features.reshape(-1, custom_features.shape[1], 1)
                custom_predictions_prob = model.predict(custom_features_cnn, verbose=0).flatten()
            else:
                custom_predictions_prob = model.predict_proba(custom_features)[:, 1]
            
            custom_predictions_class = (custom_predictions_prob > 0.5).astype(int)

            custom_results_df = custom_df.copy()
            custom_results_df['OSCC Probability'] = np.round(custom_predictions_prob * 100, 2)
            custom_results_df['Diagnosis'] = ["POSITIVE (Cancer)" if x == 1 else "NEGATIVE (Healthy)" for x in custom_predictions_class]

            col1, col2 = st.columns([1, 2])

            with col1:
                custom_total = len(custom_results_df)
                custom_positive = np.sum(custom_predictions_class)
                custom_negative = custom_total - custom_positive
                st.metric("Total Records Processed", custom_total)
                st.metric("OSCC Detected", int(custom_positive), delta_color="inverse")
                st.metric("Healthy Cases", int(custom_negative))
                fig_custom_pie = px.pie(names=['OSCC Detected', 'Healthy'], values=[custom_positive, custom_negative], title="Custom Dataset Diagnosis Distribution", color_discrete_sequence=['#ff4b4b', '#4caf50'])
                st.plotly_chart(fig_custom_pie, use_container_width=True)

            with col2:
                st.subheader("Custom Dataset Report Table")
                def highlight_cancer_custom(val):
                    color = '#ffcccc' if val == 'POSITIVE (Cancer)' else '#ccffcc'
                    return f'background-color: {color}'
                st.dataframe(custom_results_df.style.applymap(highlight_cancer_custom, subset=['Diagnosis']), use_container_width=True, height=400)
                custom_csv = custom_results_df.to_csv(index=False).encode('utf-8')
                st.download_button(label="📥 Download Custom Diagnosis Report", data=custom_csv, file_name='custom_oscc_diagnosis_report.csv', mime='text/csv')
        else:
            st.error("❌ Error: The uploaded CSV must contain columns named 'Gene One' and 'Gene Two'.")
    except Exception as e:
        st.error(f"❌ Error processing the uploaded file: {str(e)}")
else:
    st.info("👆 Upload a CSV file to get diagnosis results.")

# --- 3. MODEL PERFORMANCE & MANUAL CHECK (Hidden in Expander) ---
st.write("---")
with st.expander("📊 View Model Performance & Training Details"):
    tab1, tab2 = st.tabs(["📈 Model Training Performance", "🩺 Manual Check"])

    with tab1:
        if model_type == "1D CNN":
            X_test_eval = X_test_cnn
        else:
            X_test_eval = X_test_scaled
        
        if model_type == "1D CNN":
            accuracy = cnn_accuracy
        else:
            accuracy = model.score(X_test_scaled, y_test)
        
        st.write(f"**Active Model:** {model_type}")
        st.write(f"**Model Accuracy on Test Data:** {accuracy:.2%}")

        if model_type == "1D CNN":
            y_pred_prob = model.predict(X_test_cnn, verbose=0).flatten()
            y_pred = (y_pred_prob > 0.5).astype(int)
        else:
            y_pred = model.predict(X_test_scaled)
            y_pred_prob = model.predict_proba(X_test_scaled)[:, 1]

        precision, recall, fscore, support = precision_recall_fscore_support(y_test, y_pred, average='binary')
        st.write(f"**Precision:** {precision:.2%} | **Recall:** {recall:.2%} | **F1-Score:** {fscore:.2%}")

        col1, col2 = st.columns(2)

        with col1:
            fpr, tpr, thresholds = roc_curve(y_test, y_pred_prob)
            auc_score = auc(fpr, tpr)
            fig_roc = px.area(x=fpr, y=tpr, title=f'ROC Curve (AUC: {auc_score:.2f})', labels=dict(x='False Positive Rate', y='True Positive Rate'))
            fig_roc.add_shape(type='line', line=dict(dash='dash'), x0=0, x1=1, y0=0, y1=1)
            st.plotly_chart(fig_roc, use_container_width=True)

            precision_vals, recall_vals, _ = precision_recall_curve(y_test, y_pred_prob)
            fig_pr = px.area(x=recall_vals, y=precision_vals, title='Precision-Recall Curve', labels=dict(x='Recall', y='Precision'))
            st.plotly_chart(fig_pr, use_container_width=True)

        with col2:
            cm = confusion_matrix(y_test, y_pred)
            fig_cm = ff.create_annotated_heatmap(cm, x=['Predicted Negative', 'Predicted Positive'], y=['Actual Negative', 'Actual Positive'], colorscale='Blues')
            fig_cm.update_layout(title='Confusion Matrix')
            st.plotly_chart(fig_cm, use_container_width=True)

            st.subheader("Model Training Insights")
            if model_type == "1D CNN":
                st.write("1D CNN with simplified architecture for small datasets, using dropout for regularization.")
            else:
                st.write("MLP with 30 neurons in first hidden layer and 15 in second, using ReLU activation and Adam optimizer.")

    with tab2:
        st.write("Check a specific gene combination manually:")
        c1, c2 = st.columns(2)
        g1 = c1.slider("Gene One", 0.0, 10.0, 5.0)
        g2 = c2.slider("Gene Two", 0.0, 10.0, 5.0)

        manual_input = scaler.transform([[g1, g2]])
        
        if model_type == "1D CNN":
            manual_input_cnn = manual_input.reshape(-1, manual_input.shape[1], 1)
            manual_prob = model.predict(manual_input_cnn, verbose=0).flatten()[0]
        else:
            manual_prob = model.predict_proba(manual_input)[0][1]

        if manual_prob > 0.5:
            st.error(f"Prediction: POSITIVE (Probability: {manual_prob:.2%})")
        else:
            st.success(f"Prediction: NEGATIVE (Probability: {manual_prob:.2%})")

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #888; font-size: 12px;">
    <p style="margin-bottom: 2px;">OSCC Diagnosis System | Version 1.0 | 2025</p>
    <p style="margin-bottom: 2px;">Powered by Machine Learning & Deep Learning | Built with Streamlit</p>
    <p style="margin-bottom: 0;">For academic research and medical diagnosis support</p>
</div>
""", unsafe_allow_html=True)
