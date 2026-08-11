"""
Succession Readiness & Risk Engine
Readiness scoring, single-point-of-failure detection, scenario generation.
"""

from typing import List, Dict, Any, Optional
from models.data_models import generate_id, SuccessionCandidate, CriticalRole
from models.database import Database


class SuccessionEngine:
    def __init__(self, db: Database):
        self.db = db

    def calculate_readiness(self, candidate: Dict[str, Any],
                           required_competencies: List[str] = None) -> float:
        """
        Weighted readiness score (0-100).
        Weights can be tuned per bank.
        """
        perf = float(candidate.get("performance_score", 50))
        pot = float(candidate.get("potential_score", 50))
        comp = float(candidate.get("competency_readiness", 50))
        exp = min(100.0, float(candidate.get("experience_years", 0)) * 12)  # 8+ years ≈ 100

        # Default weights for a commercial Islamic bank
        score = (perf * 0.30) + (pot * 0.25) + (comp * 0.30) + (exp * 0.15)
        return round(min(100.0, max(0.0, score)), 1)

    def assess_candidate(self, employee_id: str, name: str, current_role: str,
                         performance_score: float, potential_score: float,
                         competency_readiness: float, experience_years: float,
                         required_competencies: List[str] = None) -> SuccessionCandidate:
        cand = SuccessionCandidate(
            employee_id=employee_id,
            name=name,
            current_role=current_role,
            performance_score=performance_score,
            potential_score=potential_score,
            competency_readiness=competency_readiness,
            experience_years=experience_years
        )
        cand.readiness_score = self.calculate_readiness({
            "performance_score": performance_score,
            "potential_score": potential_score,
            "competency_readiness": competency_readiness,
            "experience_years": experience_years
        }, required_competencies)

        # Auto-generate development actions based on weakest dimension
        actions = []
        if performance_score < 70:
            actions.append("Strengthen current role performance – focus on key KPIs and customer outcomes.")
        if potential_score < 70:
            actions.append("Expose to stretch assignments and cross-functional projects.")
        if competency_readiness < 70:
            actions.append("Targeted competency development plan (use Competency Engine gap analysis).")
        if experience_years < 4:
            actions.append("Structured mentoring + job rotation across branches / Head Office.")
        if not actions:
            actions.append("Maintain high performance and prepare for acting / deputy opportunities.")
        cand.development_actions = actions

        # Risk if this person is lost
        if cand.readiness_score >= 85:
            cand.risk_if_lost = "high"
        elif cand.readiness_score >= 70:
            cand.risk_if_lost = "medium"
        else:
            cand.risk_if_lost = "low"

        return cand

    def build_critical_role(self, title: str, department: str,
                            required_competencies: List[str],
                            candidates: List[SuccessionCandidate],
                            min_readiness: float = 70.0) -> CriticalRole:
        role = CriticalRole(
            id=generate_id("role_"),
            title=title,
            department=department,
            required_competencies=required_competencies,
            min_readiness_score=min_readiness,
            candidates=candidates
        )
        # Single point of failure = only 0 or 1 candidate above threshold
        ready_count = sum(1 for c in candidates if c.readiness_score >= min_readiness)
        role.single_point_of_failure = ready_count <= 1
        return role

    def generate_scenarios(self, role: CriticalRole) -> List[Dict[str, Any]]:
        """Generate 2-3 succession scenarios."""
        ready = sorted(
            [c for c in role.candidates if c.readiness_score >= role.min_readiness_score],
            key=lambda x: x.readiness_score, reverse=True
        )
        developing = sorted(
            [c for c in role.candidates if c.readiness_score < role.min_readiness_score],
            key=lambda x: x.readiness_score, reverse=True
        )

        scenarios = []

        if ready:
            primary = ready[0]
            scenarios.append({
                "name": "Primary Successor Ready",
                "description": f"{primary.name} is ready now (score {primary.readiness_score}).",
                "actions": primary.development_actions + [
                    "Begin knowledge transfer and acting assignments immediately.",
                    "Document critical processes and relationships."
                ],
                "timeline": "0-3 months",
                "risk_level": "Low"
            })
            if len(ready) > 1:
                secondary = ready[1]
                scenarios.append({
                    "name": "Dual Ready Pipeline",
                    "description": f"Both {primary.name} and {secondary.name} are above threshold.",
                    "actions": [
                        "Create healthy competition through stretch projects.",
                        "Prepare both for different possible future structures."
                    ],
                    "timeline": "0-6 months",
                    "risk_level": "Very Low"
                })
        else:
            scenarios.append({
                "name": "No Ready Successor – Emergency Risk",
                "description": "No candidate currently meets the readiness threshold. Single point of failure exists.",
                "actions": [
                    "Immediately identify external or internal emergency cover.",
                    "Accelerate development of top developing candidate.",
                    "Consider interim external support or Head Office secondment."
                ],
                "timeline": "Immediate",
                "risk_level": "Critical"
            })

        if developing:
            top_dev = developing[0]
            scenarios.append({
                "name": "Accelerated Development Path",
                "description": f"Develop {top_dev.name} (current score {top_dev.readiness_score}) as future successor.",
                "actions": top_dev.development_actions + [
                    f"Target readiness ≥ {role.min_readiness_score} within 12-18 months.",
                    "Assign a senior mentor and quarterly progress reviews."
                ],
                "timeline": "12-18 months",
                "risk_level": "Medium" if top_dev.readiness_score >= 55 else "High"
            })

        return scenarios

    def risk_heatmap(self, roles: List[CriticalRole]) -> Dict[str, Any]:
        critical = []
        high = []
        medium = []
        low = []
        for r in roles:
            ready = sum(1 for c in r.candidates if c.readiness_score >= r.min_readiness_score)
            if r.single_point_of_failure or ready == 0:
                critical.append(r.title)
            elif ready == 1:
                high.append(r.title)
            elif ready == 2:
                medium.append(r.title)
            else:
                low.append(r.title)
        return {
            "critical_spof": critical,
            "high_risk": high,
            "medium_risk": medium,
            "healthy": low,
            "summary": f"{len(critical)} critical single-points-of-failure, {len(high)} high-risk roles."
        }
