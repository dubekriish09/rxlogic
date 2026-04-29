from backend.engine import ClinicalEngine

engine = ClinicalEngine()

def evaluate_patient_logic(age, sex, diet, is_pregnant, is_post_menopausal, medications, conditions, symptoms, hb_level):
    try:
        features = []
        
        # Demographics & Diet
        if diet.lower() == "vegan":
            features.append("diet_vegan")
        if is_pregnant:
            features.append("pregnant")
        if is_post_menopausal:
            features.append("post_menopausal")
            
        # Biomarkers
        if hb_level is not None and hb_level < 11.0:
            features.append("hb_low")
            
        # Dynamic Mapping
        for symptom in symptoms:
            features.append(f"symptom_{symptom.lower().replace(' ', '_')}")
            
        for med in medications:
            features.append(f"med_{med.lower().replace(' ', '_')}")
            
        for condition in conditions:
            features.append(f"condition_{condition.lower().replace(' ', '_')}")

        # Run Engine
        results = engine.evaluate(features)
        
        return {"recommendations": results}
        
    except Exception as e:
        return {"recommendations": [], "error": str(e)}