"""
Streamlit Frontend application.
Connects to the FastAPI backend to display clinical triage cards.
"""
import os
import streamlit as st
import requests
import json

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

with open(os.path.join(BASE_DIR, "data", "medications.json")) as f:
    MEDS = json.load(f)

with open(os.path.join(BASE_DIR, "data", "conditions.json")) as f:
    CONDITIONS = json.load(f)

with open(os.path.join(BASE_DIR, "data", "symptoms.json")) as f:
    SYMPTOMS = json.load(f)
API_URL = "http://127.0.0.1:8000/api/v1/evaluate"

st.set_page_config(page_title="Supplement CDS System", layout="wide")
st.title("🩺 Evidence-Based Supplement Engine")
st.markdown("A deterministic, clinical-grade decision support tool prioritized for safety.")
st.divider()

col1, col2 = st.columns([1, 2])

# --- 1. INPUT FORM ---
with col1:
    st.header("Patient Vector")
    with st.form("patient_form"):
        age = st.number_input("Age", min_value=18, max_value=120, value=30)
        sex = st.selectbox("Biological Sex", ["male", "female"])
        
        is_preg = False
        is_post_men = False
        if sex == "Female":
            phys_state = st.selectbox("Physiological State", ["None", "Pregnant", "Post-Menopausal"])
            is_preg = (phys_state == "Pregnant")
            is_post_men = (phys_state == "Post-Menopausal")
            
        diet = st.selectbox("Diet Type", ["non-veg", "lacto-vegetarian", "vegan"])
        hb = st.number_input("Hemoglobin (g/dL) - Leave 0 if untested", min_value=0.0, max_value=20.0, step=0.1)
        
        st.subheader("Clinical History")
        meds = st.multiselect("Active Medications", MEDS)

        conditions = st.multiselect("Conditions", CONDITIONS)

        symptoms = st.multiselect("Symptoms", SYMPTOMS)
        
        submitted = st.form_submit_button("Run Evaluation")

# --- 2. OUTPUT RENDERING ---
with col2:
    st.header("Triage Output")
    
    if submitted:
        payload = {
            "age": age,
            "sex": sex,
            "diet": diet,
            "is_pregnant": is_preg,
            "is_post_menopausal": is_post_men,
            "hb_level": hb if hb > 0 else None,
            "medications": meds,
            "conditions": conditions,
            "symptoms": symptoms
        }
        
        try:
            with st.spinner("Processing clinical logic..."):
                response = requests.post(API_URL, json=payload)
                st.write("Raw Response:", response.text)
                response.raise_for_status()
                data = response.json()
                
            recs = data.get("recommendations", [])
            
            if not recs:
                st.info("No recommendations justified based on current profile. Adhere to a balanced diet.")
            else:
                for idx, rec in enumerate(recs):
                    # Style the card based on status
                    if "Strong" in rec["status"]:
                        st.success(f"### {idx+1}. {rec['supplement']} \n**{rec['status']}** (Score: {rec['final_score']})")
                    elif "Moderate" in rec["status"]:
                        st.info(f"### {idx+1}. {rec['supplement']} \n**{rec['status']}** (Score: {rec['final_score']})")
                    elif "REJECTED" in rec["status"]:
                        st.error(f"### ❌ {rec['supplement']} \n**{rec['status']}**")
                    else:
                        st.warning(f"### {rec['supplement']} \n**{rec['status']}**")

                    st.markdown(f"**Primary Rationale:** {rec['primary_rationale']}")
                    
                    if rec["clinical_triggers"]:
                        st.markdown("**Evidence Breakdown:**")
                        for t in rec["clinical_triggers"]:
                            st.markdown(f"- {t['finding']} | *{t['evidence']} Evidence* (+{t['points_contributed']} pts)")
                    
                    if rec["safety_profile"]:
                        for alert in rec["safety_profile"]:
                            st.error(alert) if "VETO" in alert or "Contraindication" in alert else st.warning(alert)
                            
                    if "REJECTED" not in rec["status"]:
                        st.caption(f"🥗 **Dietary Alternative:** {rec['dietary_alternatives']}")
                        
                    st.divider()

        except requests.exceptions.ConnectionError:
            st.error("Cannot connect to backend. Is the FastAPI server running?")
        except Exception as e:
            st.error(f"An error occurred: {e}")
    else:
        st.write("Awaiting patient data submission...")