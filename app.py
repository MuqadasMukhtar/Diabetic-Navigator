"""
Diabetic Navigator Platform - Main Streamlit Application Entry Point.
"""

import os
import streamlit as st

# Page Configuration
st.set_page_config(
    page_title="Diabetic Navigator Platform",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import internal modules
from modules.clinical_engine import (
    calculate_bmi,
    classify_fasting_glucose,
    classify_random_glucose,
    classify_hba1c,
    evaluate_symptoms,
    compute_clinical_risk_score
)
from modules.ml_model import ml_predictor
from modules.ai_navigator import (
    generate_clinical_assessment,
    generate_personalized_diet_plan,
    generate_patient_summary
)
from modules.pdf_generator import create_patient_pdf_report
from modules.ui_components import (
    inject_custom_css,
    render_header,
    render_step_progress,
    create_risk_gauge_chart
)

# Inject modern UI CSS
inject_custom_css()

# Session State Initialization
if "step" not in st.session_state:
    st.session_state.step = 1

if "profile" not in st.session_state:
    st.session_state.profile = {
        "age": 45,
        "gender": "Male",
        "height_cm": 170.0,
        "weight_kg": 75.0,
        "bmi": 26.0,
        "bmi_category": "Overweight",
        "family_history": True,
        "hypertension": False,
        "activity_level": "Moderately Active (1-3 days/week)"
    }

if "symptoms" not in st.session_state:
    st.session_state.symptoms = {
        "increased_thirst": False,
        "frequent_urination": False,
        "unexplained_weight_loss": False,
        "extreme_hunger": False,
        "constant_fatigue": False,
        "blurry_vision": False,
        "slow_healing_wounds": False,
        "tingling_numbness": False
    }

if "glucose" not in st.session_state:
    st.session_state.glucose = {
        "fasting_glucose": 110.0,
        "random_glucose": 0.0,
        "hba1c": 5.9
    }

if "diet_preference" not in st.session_state:
    st.session_state.diet_preference = "Omnivore / Balanced"

if "clinical_eval" not in st.session_state:
    st.session_state.clinical_eval = None

if "ml_eval" not in st.session_state:
    st.session_state.ml_eval = None

if "assessment_text" not in st.session_state:
    st.session_state.assessment_text = None

if "diet_plan_text" not in st.session_state:
    st.session_state.diet_plan_text = None

if "summary_text" not in st.session_state:
    st.session_state.summary_text = None

# Sidebar - Settings & AI Configuration
with st.sidebar:
    st.image("https://img.icons8.com/color/96/medical-heart.png", width=70)
    st.title("Navigator Settings")
    
    st.subheader("🔑 AI Integration")
    api_key_input = st.text_input(
        "Google Gemini API Key",
        type="password",
        value=os.environ.get("GEMINI_API_KEY", ""),
        help="Optional: Enter your Google Gemini API Key for LLM clinical narratives. If left empty, deterministic fallback AI is used automatically."
    )
    if api_key_input:
        st.success("Gemini API Key Connected")
    else:
        st.info("ℹ️ Offline Fallback Engine Active (No API Key required)")
        
    st.markdown("---")
    st.subheader("📌 Medical Disclaimer")
    st.caption(
        "This platform is designed for educational screening and risk prediction based on ADA guidelines and machine learning models. "
        "It does NOT provide clinical diagnoses or replace certified physician consultations."
    )
    
    st.markdown("---")
    if st.button("🔄 Reset Assessment"):
        st.session_state.step = 1
        st.session_state.clinical_eval = None
        st.session_state.ml_eval = None
        st.session_state.assessment_text = None
        st.session_state.diet_plan_text = None
        st.session_state.summary_text = None
        st.rerun()

# Application Header & Step Navigation
render_header()
render_step_progress(st.session_state.step)

# -----------------------------------------------------------------------------
# STEP 1: PERSONAL DETAILS & DEMOGRAPHICS
# -----------------------------------------------------------------------------
if st.session_state.step == 1:
    st.markdown("### Step 1: Patient Demographics & Profile")
    st.write("Please enter your personal details to begin the metabolic risk assessment.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        age = st.number_input("Age (Years)", min_value=1, max_value=120, value=st.session_state.profile["age"])
        gender = st.selectbox("Biological Sex", ["Male", "Female", "Other"], index=["Male", "Female", "Other"].index(st.session_state.profile["gender"]))
        height_cm = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=st.session_state.profile["height_cm"])
        weight_kg = st.number_input("Weight (kg)", min_value=10.0, max_value=300.0, value=st.session_state.profile["weight_kg"])
        
        # Real-time BMI calculation
        bmi_val, bmi_cat = calculate_bmi(weight_kg, height_cm)
        st.info(f"**Calculated BMI:** `{bmi_val}` | **Category:** `{bmi_cat}`")
        
    with col2:
        family_hist = st.radio(
            "Do you have a family history of Diabetes? (Parents/Siblings)",
            ["Yes", "No"],
            index=0 if st.session_state.profile["family_history"] else 1
        )
        
        hypertension = st.radio(
            "Do you have High Blood Pressure / Hypertension?",
            ["Yes", "No"],
            index=0 if st.session_state.profile["hypertension"] else 1
        )
        
        activity_level = st.selectbox(
            "Physical Activity Level",
            [
                "Sedentary (Little or no exercise)",
                "Moderately Active (1-3 days/week)",
                "Vigorously Active (4+ days/week)"
            ],
            index=1
        )

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Next: Symptoms Checklist ➡️", type="primary"):
        st.session_state.profile.update({
            "age": age,
            "gender": gender,
            "height_cm": height_cm,
            "weight_kg": weight_kg,
            "bmi": bmi_val,
            "bmi_category": bmi_cat,
            "family_history": (family_hist == "Yes"),
            "hypertension": (hypertension == "Yes"),
            "activity_level": activity_level
        })
        st.session_state.step = 2
        st.rerun()

# -----------------------------------------------------------------------------
# STEP 2: DIABETES SYMPTOMS CHECKLIST
# -----------------------------------------------------------------------------
elif st.session_state.step == 2:
    st.markdown("### Step 2: Common Diabetes Symptoms Checklist")
    st.write("Select any symptoms you have experienced consistently over recent weeks.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        thirst = st.checkbox("🥛 Excessive Thirst (Polydipsia)", value=st.session_state.symptoms["increased_thirst"])
        urination = st.checkbox("🚽 Frequent Urination (Polyuria)", value=st.session_state.symptoms["frequent_urination"])
        weight_loss = st.checkbox("📉 Unexplained Weight Loss", value=st.session_state.symptoms["unexplained_weight_loss"])
        hunger = st.checkbox("🍽️ Extreme Hunger / Appetite (Polyphagia)", value=st.session_state.symptoms["extreme_hunger"])

    with col2:
        fatigue = st.checkbox("⚡ Chronic Fatigue / Constant Lethargy", value=st.session_state.symptoms["constant_fatigue"])
        vision = st.checkbox("👁️ Blurry or Hazy Vision", value=st.session_state.symptoms["blurry_vision"])
        wounds = st.checkbox("🩹 Slow-Healing Cuts or Sores", value=st.session_state.symptoms["slow_healing_wounds"])
        tingling = st.checkbox("🦶 Tingling / Numbness in Feet or Hands", value=st.session_state.symptoms["tingling_numbness"])

    # Live symptom severity calculation
    temp_symptoms = {
        "increased_thirst": thirst,
        "frequent_urination": urination,
        "unexplained_weight_loss": weight_loss,
        "extreme_hunger": hunger,
        "constant_fatigue": fatigue,
        "blurry_vision": vision,
        "slow_healing_wounds": wounds,
        "tingling_numbness": tingling
    }
    symptom_eval = evaluate_symptoms(temp_symptoms)
    
    st.markdown("---")
    st.write(f"**Active Symptoms Count:** `{symptom_eval['count']}` | **Symptom Severity:** `{symptom_eval['severity']}`")

    c1, c2 = st.columns([1, 4])
    with c1:
        if st.button("⬅️ Back"):
            st.session_state.step = 1
            st.rerun()
    with c2:
        if st.button("Next: Enter Glucose Biomarkers ➡️", type="primary"):
            st.session_state.symptoms = temp_symptoms
            st.session_state.step = 3
            st.rerun()

# -----------------------------------------------------------------------------
# STEP 3: GLUCOSE LEVELS & BIOMARKERS
# -----------------------------------------------------------------------------
elif st.session_state.step == 3:
    st.markdown("### Step 3: Blood Glucose & HbA1c Lab Biomarkers")
    st.write("Enter your recent blood sugar readings if available. (If you haven't tested recently, enter estimated or leave default values).")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fasting_g = st.number_input(
            "Fasting Blood Glucose (mg/dL)",
            min_value=0.0,
            max_value=400.0,
            value=st.session_state.glucose["fasting_glucose"],
            help="Blood sugar reading taken after at least 8 hours of fasting."
        )
        if fasting_g > 0:
            cat, status, desc = classify_fasting_glucose(fasting_g)
            st.caption(f"**Classification:** {cat}")
            
    with col2:
        random_g = st.number_input(
            "Random / Post-Prandial Glucose (mg/dL)",
            min_value=0.0,
            max_value=500.0,
            value=st.session_state.glucose["random_glucose"],
            help="Blood sugar reading taken randomly or 2 hours after a meal."
        )
        if random_g > 0:
            cat, status, desc = classify_random_glucose(random_g)
            st.caption(f"**Classification:** {cat}")
            
    with col3:
        hba1c_val = st.number_input(
            "HbA1c Level (%)",
            min_value=0.0,
            max_value=18.0,
            value=st.session_state.glucose["hba1c"],
            step=0.1,
            help="Average blood glucose level over the past 2 to 3 months."
        )
        if hba1c_val > 0:
            cat, status, desc = classify_hba1c(hba1c_val)
            st.caption(f"**Classification:** {cat}")

    st.markdown("<br>", unsafe_allow_html=True)
    
    c1, c2 = st.columns([1, 4])
    with c1:
        if st.button("⬅️ Back"):
            st.session_state.step = 2
            st.rerun()
    with c2:
        if st.button("🔬 Analyze Results & Predict Risk ➡️", type="primary"):
            st.session_state.glucose = {
                "fasting_glucose": fasting_g,
                "random_glucose": random_g,
                "hba1c": hba1c_val
            }
            
            # Perform Clinical Engine Assessment
            symptom_eval = evaluate_symptoms(st.session_state.symptoms)
            clinical_res = compute_clinical_risk_score(
                age=st.session_state.profile["age"],
                bmi=st.session_state.profile["bmi"],
                family_history=st.session_state.profile["family_history"],
                hypertension=st.session_state.profile["hypertension"],
                physical_activity=st.session_state.profile["activity_level"],
                symptoms_eval=symptom_eval,
                fasting_glucose=fasting_g,
                random_glucose=random_g,
                hba1c=hba1c_val
            )
            clinical_res["symptoms_eval"] = symptom_eval
            st.session_state.clinical_eval = clinical_res
            
            # Perform Machine Learning Classifier Inference
            ml_res = ml_predictor.predict(
                glucose=fasting_g if fasting_g > 0 else (random_glucose if random_glucose > 0 else 100.0),
                bmi=st.session_state.profile["bmi"],
                age=st.session_state.profile["age"],
                symptoms_count=symptom_eval["count"],
                family_history=st.session_state.profile["family_history"]
            )
            st.session_state.ml_eval = ml_res
            
            # Generate AI Narrative
            with st.spinner("AI Engine generating clinical assessment narrative..."):
                assessment_narrative = generate_clinical_assessment(
                    profile=st.session_state.profile,
                    clinical_eval=clinical_res,
                    ml_eval=ml_res,
                    api_key=api_key_input
                )
                st.session_state.assessment_text = assessment_narrative

            st.session_state.step = 4
            st.rerun()

# -----------------------------------------------------------------------------
# STEP 4: RISK ASSESSMENT & PREDICTION RESULTS
# -----------------------------------------------------------------------------
elif st.session_state.step == 4:
    st.markdown("### Step 4: Diabetic Risk Assessment & Predictions")
    
    clinical_res = st.session_state.clinical_eval
    ml_res = st.session_state.ml_eval
    
    # Top KPI Metrics Row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.metric("Clinical Risk Level", clinical_res["risk_level"].split("/")[0])
    with m2:
        st.metric("Clinical Risk Score", f"{clinical_res['risk_score']} / 100")
    with m3:
        st.metric("ML Classifier Probability", f"{ml_res['ml_probability']}%")
    with m4:
        st.metric("Active Symptoms", f"{clinical_res['symptoms_eval']['count']} Reported")

    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### 🎯 Clinical Risk Gauge Meter")
        gauge_fig = create_risk_gauge_chart(clinical_res["risk_score"], clinical_res["risk_level"])
        st.plotly_chart(gauge_fig, use_container_width=True)
        st.info(f"**Recommendation:** {clinical_res['recommendation']}")

    with col2:
        st.markdown("#### 🤖 AI Clinical Narrative & Risk Factors")
        st.markdown(st.session_state.assessment_text)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns([1, 4])
    with c1:
        if st.button("⬅️ Back"):
            st.session_state.step = 3
            st.rerun()
    with c2:
        if st.button("Next: Generate AI Diet Plan 🥗 ➡️", type="primary"):
            st.session_state.step = 5
            st.rerun()

# -----------------------------------------------------------------------------
# STEP 5: PERSONALIZED AI DIET PLAN
# -----------------------------------------------------------------------------
elif st.session_state.step == 5:
    st.markdown("### Step 5: Personalized AI Diabetic Diet & Lifestyle Plan")
    st.write("Select your dietary preferences to receive a tailored low-glycemic nutrition protocol.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        diet_pref = st.selectbox(
            "Select Dietary Preference / Cuisine",
            [
                "Omnivore / Balanced Low-GI",
                "Vegetarian (Plant-based + Dairy)",
                "Vegan (100% Plant-based)",
                "South Asian / Indian Cuisine",
                "Mediterranean Diet",
                "Low-Carb / Keto Friendly"
            ],
            index=0
        )
    with col2:
        st.write("")
        st.write("")
        if st.button("✨ Generate Custom Meal Plan", type="secondary"):
            with st.spinner("AI Dietitian building custom meal protocol..."):
                diet_narrative = generate_personalized_diet_plan(
                    profile=st.session_state.profile,
                    clinical_eval=st.session_state.clinical_eval,
                    diet_preference=diet_pref,
                    api_key=api_key_input
                )
                st.session_state.diet_plan_text = diet_narrative
                st.session_state.diet_preference = diet_pref

    # Auto-generate if not present
    if not st.session_state.diet_plan_text:
        with st.spinner("AI Dietitian building custom meal protocol..."):
            diet_narrative = generate_personalized_diet_plan(
                profile=st.session_state.profile,
                clinical_eval=st.session_state.clinical_eval,
                diet_preference=diet_pref,
                api_key=api_key_input
            )
            st.session_state.diet_plan_text = diet_narrative

    st.markdown("---")
    st.markdown(st.session_state.diet_plan_text)

    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2 = st.columns([1, 4])
    with c1:
        if st.button("⬅️ Back"):
            st.session_state.step = 4
            st.rerun()
    with c2:
        if st.button("Next: Patient Summary & PDF Report 📄 ➡️", type="primary"):
            st.session_state.step = 6
            st.rerun()

# -----------------------------------------------------------------------------
# STEP 6: EXECUTIVE SUMMARY & PDF REPORT EXPORT
# -----------------------------------------------------------------------------
elif st.session_state.step == 6:
    st.markdown("### Step 6: Patient Executive Summary & Report Download")
    
    # Auto-generate patient summary text if not cached
    if not st.session_state.summary_text:
        with st.spinner("Generating patient executive summary..."):
            summary_narrative = generate_patient_summary(
                profile=st.session_state.profile,
                clinical_eval=st.session_state.clinical_eval,
                diet_plan=st.session_state.diet_plan_text,
                api_key=api_key_input
            )
            st.session_state.summary_text = summary_narrative

    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(st.session_state.summary_text)

    with col2:
        st.markdown("#### 📥 Download Clinical PDF Report")
        st.write("Export your complete profile, risk analysis, AI diet plan, and doctor consultation guide as a PDF.")
        
        # On-the-fly PDF Generation
        try:
            pdf_bytes = create_patient_pdf_report(
                profile=st.session_state.profile,
                clinical_eval=st.session_state.clinical_eval,
                ml_eval=st.session_state.ml_eval,
                assessment_text=st.session_state.assessment_text or "",
                diet_text=st.session_state.diet_plan_text or ""
            )
            
            st.download_button(
                label="📄 Download Patient Summary (PDF)",
                data=pdf_bytes,
                file_name=f"Diabetic_Navigator_Report_{st.session_state.profile['age']}YO.pdf",
                mime="application/pdf",
                type="primary"
            )
        except Exception as e:
            st.error(f"Error generating PDF report: {e}")

    st.markdown("---")
    c1, c2 = st.columns([1, 4])
    with c1:
        if st.button("⬅️ Back"):
            st.session_state.step = 5
            st.rerun()
    with c2:
        if st.button("🔄 Start New Patient Screening"):
            st.session_state.step = 1
            st.session_state.clinical_eval = None
            st.session_state.ml_eval = None
            st.session_state.assessment_text = None
            st.session_state.diet_plan_text = None
            st.session_state.summary_text = None
            st.rerun()
