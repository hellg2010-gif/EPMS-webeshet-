"""
Competency Assessment Engine
Evidence-based rating, gap analysis, calibration view.
"""

from typing import List, Dict, Any, Optional
from models.data_models import generate_id, CompetencyAssessment, Evidence, ProficiencyLevel
from models.database import Database


class CompetencyEngine:
    def __init__(self, db: Database):
        self.db = db

    def assess(self, employee_id: str, competency_id: str, assessed_level: int,
               required_level: int, evidences: List[Dict], assessor_id: str = "") -> CompetencyAssessment:
        if not 1 <= assessed_level <= 5:
            raise ValueError("assessed_level must be 1-5")
        if not 1 <= required_level <= 5:
            raise ValueError("required_level must be 1-5")

        evid_objs = [Evidence(**e) if isinstance(e, dict) else e for e in evidences]

        assessment = CompetencyAssessment(
            id=generate_id("assess_"),
            employee_id=employee_id,
            competency_id=competency_id,
            assessed_level=assessed_level,
            required_level=required_level,
            evidences=evid_objs,
            assessor_id=assessor_id
        )
        # gap is auto-calculated in __post_init__
        return assessment

    def gap_analysis(self, employee_id: str) -> Dict[str, Any]:
        assessments = self.db.get_assessments_for_employee(employee_id)
        competencies = {c["id"]: c for c in self.db.get_all_competencies()}

        gaps = []
        strengths = []
        for a in assessments:
            comp = competencies.get(a["competency_id"], {})
            item = {
                "competency_id": a["competency_id"],
                "competency_name": comp.get("name", a["competency_id"]),
                "category": comp.get("category", ""),
                "assessed": a["assessed_level"],
                "required": a["required_level"],
                "gap": a["gap"],
                "evidence_count": len(a.get("evidences", []))
            }
            if a["gap"] > 0:
                gaps.append(item)
            elif a["gap"] < 0:
                strengths.append(item)

        # Prioritise largest gaps first
        gaps.sort(key=lambda x: x["gap"], reverse=True)

        development_plan = []
        for g in gaps[:5]:  # top 5
            level_name = ProficiencyLevel(g["required"]).name if 1 <= g["required"] <= 5 else str(g["required"])
            development_plan.append({
                "competency": g["competency_name"],
                "current": g["assessed"],
                "target": g["required"],
                "priority": "High" if g["gap"] >= 2 else "Medium",
                "suggested_action": f"Focus development activities to reach {level_name} level. Collect more behavioural evidence."
            })

        return {
            "employee_id": employee_id,
            "total_assessed": len(assessments),
            "gaps": gaps,
            "strengths": strengths,
            "development_plan": development_plan,
            "overall_readiness_pct": self._calc_readiness(assessments)
        }

    def _calc_readiness(self, assessments: List[dict]) -> float:
        if not assessments:
            return 0.0
        met = sum(1 for a in assessments if a["gap"] <= 0)
        return round(100.0 * met / len(assessments), 1)

    def calibration_view(self, employee_ids: List[str], competency_id: str) -> Dict[str, Any]:
        """Simulate a calibration meeting view for one competency across a team."""
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        details = []
        for eid in employee_ids:
            assessments = self.db.get_assessments_for_employee(eid)
            for a in assessments:
                if a["competency_id"] == competency_id:
                    level = a["assessed_level"]
                    distribution[level] = distribution.get(level, 0) + 1
                    emp = self.db.get_employee(eid) or {"name": eid}
                    details.append({
                        "employee": emp.get("name", eid),
                        "level": level,
                        "evidence_count": len(a.get("evidences", []))
                    })
                    break

        total = sum(distribution.values()) or 1
        # Flag possible bias if too many 4s and 5s
        high_pct = (distribution[4] + distribution[5]) / total * 100
        bias_warning = high_pct > 60

        return {
            "competency_id": competency_id,
            "distribution": distribution,
            "details": details,
            "high_rating_pct": round(high_pct, 1),
            "possible_leniency_bias": bias_warning,
            "recommendation": "Review evidence quality – high concentration of top ratings may indicate leniency bias." if bias_warning else "Distribution looks reasonable."
        }

    def suggest_evidence_prompts(self, competency_name: str, level: int) -> List[str]:
        return [
            f"Describe a specific situation in the last 6 months where the employee demonstrated {competency_name} at level {level}.",
            f"What observable behaviour did you see? (What did they say or do?)",
            f"What was the result or impact on the customer / team / bank?",
            f"Is there any documentation, system record or peer feedback that supports this?"
        ]
