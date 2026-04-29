"""
Core Clinical Decision Support Engine.
Executes rules, applies safety vetoes, and generates structured explanations.
"""

import json
import os
from rules_db import FORMULARY


# --- Load interaction database safely ---
BASE_DIR = os.path.dirname(os.path.dirname(__file__))

with open(os.path.join(BASE_DIR, "data", "interactions.json")) as f:
    INTERACTIONS = json.load(f)


class ClinicalEngine:
    def __init__(self):
        self.db = FORMULARY

    def evaluate(self, profile_features: list) -> list:
        results = []

        # -----------------------------
        # 🔴 NEW: Drug Interaction Layer
        # -----------------------------
        meds = [f.replace("med_", "") for f in profile_features if f.startswith("med_")]
        for rule in INTERACTIONS:
            if rule["drug_a"].lower() in [m.lower() for m in meds] and rule["drug_b"].lower() in [m.lower() for m in meds]:
                results.append({
                    "supplement": f"{rule['drug_a']} + {rule['drug_b']}",
                    "status": f"{rule['type']} INTERACTION",
                    "final_score": 0,
                    "primary_rationale": rule["message"],
                    "clinical_triggers": [],
                    "safety_profile": [f"⚠️ {rule['message']}"],
                    "dietary_alternatives": ""
                })

        # -----------------------------
        # 🧠 MAIN SUPPLEMENT LOGIC
        # -----------------------------
        for supp_id, supp_data in self.db.items():
            adjusted_score = 0
            safety_mult = 1.0
            vetoed = False

            clinical_triggers = []
            safety_alerts = []

            # 1. Safety Rules
            for rule in supp_data.get("safety_rules", []):
                if rule["trigger"] in profile_features:
                    if rule["type"] == "VETO":
                        vetoed = True
                        safety_mult = 0.0
                        safety_alerts.append(f"⚠️ {rule['message']}")
                        break
                    elif rule["type"] == "WARNING":
                        safety_alerts.append(f"⏱️ {rule['message']}")
                    elif rule["type"] == "PENALTY":
                        safety_mult *= rule["multiplier"]
                        safety_alerts.append(f"⚠️ {rule['message']} (Score reduced)")

            # 2. Clinical Rules
            if not vetoed:
                for rule in supp_data.get("rules", []):
                    if rule["trigger"] in profile_features:
                        pts = rule["base_weight"] * rule["evidence_mult"]
                        adjusted_score += pts

                        clinical_triggers.append({
                            "finding": rule["rationale"],
                            "evidence": rule["evidence_level"],
                            "points_contributed": round(pts, 1)
                        })

            # 3. Final Score
            final_score = adjusted_score * safety_mult

            # 4. Status
            if vetoed:
                status = "REJECTED (UNSAFE)"
                primary_rationale = "Recommendation vetoed due to absolute contraindications."
            elif final_score >= 60:
                status = "Strong Recommendation"
                primary_rationale = clinical_triggers[0]["finding"] if clinical_triggers else ""
            elif final_score >= 40:
                status = "Moderate Recommendation"
                primary_rationale = clinical_triggers[0]["finding"] if clinical_triggers else ""
            else:
                status = "No recommendation justified"
                primary_rationale = "Insufficient objective clinical data or evidence strength."

            # 5. Append result
            if final_score > 0 or vetoed:
                results.append({
                    "supplement": supp_data["name"],
                    "status": status,
                    "final_score": round(final_score, 1),
                    "primary_rationale": primary_rationale,
                    "clinical_triggers": clinical_triggers,
                    "safety_profile": safety_alerts,
                    "dietary_alternatives": supp_data["diet_alt"]
                })

# -----------------------------
        # 🔽 SORT RESULTS
        # -----------------------------
        score_map = {
            "HIGH_RISK INTERACTION": 4, # <-- Added
            "SEPARATE INTERACTION": 3,  # <-- Added
            "MONITOR INTERACTION": 2.5, # <-- Added
            "Strong Recommendation": 2,
            "Moderate Recommendation": 1,
            "No recommendation justified": 0,
            "REJECTED (UNSAFE)": -1
        }

        results.sort(key=lambda x: score_map.get(x["status"], 0), reverse=True)

        return results