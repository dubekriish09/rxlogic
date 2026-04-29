"""
Clinical Knowledge Base (Data-Driven Schema)
Stores supplements, their evidence-weighted triggers, and safety rules.
"""

FORMULARY = {
    "SUPP_IRON": {
        "name": "Elemental Iron (Ferrous Ascorbate)",
        "diet_alt": "Amaranth, Bengal gram, Jaggery, Lentils",
        "rules": [
            {
                "trigger": "hb_low",
                "type": "ADDITIVE",
                "base_weight": 60,
                "evidence_level": "High",
                "evidence_mult": 1.0,
                "rationale": "Hemoglobin < 11.0 g/dL (Microcytic Anemia)"
            },
            {
                "trigger": "pregnant",
                "type": "ADDITIVE",
                "base_weight": 50,
                "evidence_level": "High",
                "evidence_mult": 1.0,
                "rationale": "Pregnancy (Prophylactic Requirement)"
            },
            {
                "trigger": "symptom_fatigue",
                "type": "ADDITIVE",
                "base_weight": 20,
                "evidence_level": "Low",
                "evidence_mult": 0.3,
                "rationale": "Subjective Fatigue"
            }
        ],
        "safety_rules": [
            {
                "trigger": "med_levothyroxine",
                "type": "WARNING",
                "multiplier": 1.0,
                "message": "Interaction: Iron impairs levothyroxine absorption. Space doses by exactly 4 hours."
            },
            {
                "trigger": "condition_thalassemia",
                "type": "VETO",
                "multiplier": 0.0,
                "message": "Absolute Contraindication: Risk of severe iron overload."
            }
        ]
    },
    "SUPP_B12": {
        "name": "Vitamin B12 (Cyanocobalamin)",
        "diet_alt": "Fortified plant milks, Dairy products",
        "rules": [
            {
                "trigger": "diet_vegan",
                "type": "ADDITIVE",
                "base_weight": 50,
                "evidence_level": "Moderate",
                "evidence_mult": 0.7,
                "rationale": "Strict Vegan Diet (Absent Dietary Source)"
            },
            {
                "trigger": "med_metformin",
                "type": "ADDITIVE",
                "base_weight": 40,
                "evidence_level": "Moderate",
                "evidence_mult": 0.7,
                "rationale": "Long-term Metformin Therapy (Absorption Impairment)"
            }
        ],
        "safety_rules": []
    },
    "SUPP_CALCIUM": {
        "name": "Calcium (Carbonate/Citrate)",
        "diet_alt": "Dairy, Ragi, Sesame seeds",
        "rules": [
            {
                "trigger": "post_menopausal",
                "type": "ADDITIVE",
                "base_weight": 50,
                "evidence_level": "Moderate",
                "evidence_mult": 0.7,
                "rationale": "Post-Menopausal Estrogen Drop"
            }
        ],
        "safety_rules": [
            {
                "trigger": "condition_renal_calculi",
                "type": "VETO",
                "multiplier": 0.0,
                "message": "Absolute Contraindication: History of Calcium-Oxalate Renal Calculi."
            }
        ]
    }
}