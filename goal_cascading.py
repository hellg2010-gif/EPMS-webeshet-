"""
Goal Cascading Engine
SMART + Shariah-aligned KPI generation and alignment scoring.
"""

from typing import List, Dict, Any
from models.data_models import generate_id, KPI, Goal
import re


# Islamic / Shariah-aware keywords that boost alignment
SHARIAH_POSITIVE = [
    "halal", "ethical", "fair", "transparent", "trust", "amanah", "justice",
    "community", "inclusion", "riba-free", "social impact", "customer wellbeing",
    "honest", "integrity", "accountability", "mutual benefit"
]

SMART_CRITERIA = {
    "specific": ["clear", "exact", "precise", "defined", "particular"],
    "measurable": ["%", "number", "count", "score", "rate", "increase", "decrease", "target", "kpi"],
    "achievable": ["realistic", "attainable", "feasible", "within"],
    "relevant": ["align", "support", "contribute", "strategic", "business"],
    "time_bound": ["by", "within", "q1", "q2", "q3", "q4", "2026", "2027", "month", "deadline", "end of"]
}


class GoalCascadingEngine:
    """
    Generates draft KPIs from strategic objectives and scores alignment.
    Fully rule-based + lightweight heuristics (no external LLM required).
    """

    def __init__(self):
        self.templates = self._load_templates()

    def _load_templates(self) -> Dict[str, List[Dict]]:
        return {
            "customer_growth": [
                {"title": "Increase active digital wallet users", "weight": 25, "method": "Monthly active users count", "target": "+15% QoQ"},
                {"title": "Grow new customer accounts (Wadiah/Mudarabah)", "weight": 20, "method": "New accounts opened", "target": "Target set by branch"},
                {"title": "Improve digital onboarding completion rate", "weight": 15, "method": "% of started applications completed", "target": "≥ 85%"},
            ],
            "operational_efficiency": [
                {"title": "Reduce average transaction processing time", "weight": 20, "method": "System logs average seconds", "target": "-20% vs baseline"},
                {"title": "Increase straight-through processing rate", "weight": 15, "method": "% of transactions with zero manual intervention", "target": "≥ 70%"},
                {"title": "Maintain high system uptime for digital channels", "weight": 15, "method": "Availability %", "target": "≥ 99.5%"},
            ],
            "governance_compliance": [
                {"title": "Achieve 100% timely completion of performance reviews", "weight": 20, "method": "HR calendar completion %", "target": "100%"},
                {"title": "Ensure all financing files meet Shariah documentation standards", "weight": 25, "method": "Internal Shariah audit sample", "target": "Zero major findings"},
                {"title": "Complete mandatory compliance & ethics training", "weight": 15, "method": "LMS completion", "target": "100% of team"},
            ],
            "service_excellence": [
                {"title": "Improve customer satisfaction (CSAT) score", "weight": 25, "method": "Post-transaction survey average", "target": "≥ 4.5 / 5"},
                {"title": "Resolve customer complaints within SLA", "weight": 20, "method": "% resolved within agreed days", "target": "≥ 95%"},
                {"title": "Increase usage of mobile / internet banking among existing customers", "weight": 15, "method": "% of customers active on digital channels", "target": "+10 pp"},
            ]
        }

    def detect_theme(self, strategic_objective: str) -> str:
        text = strategic_objective.lower()
        if any(w in text for w in ["customer", "growth", "acquisition", "wallet", "account", "deposit"]):
            return "customer_growth"
        if any(w in text for w in ["efficiency", "process", "cost", "automation", "digital", "uptime", "turnaround"]):
            return "operational_efficiency"
        if any(w in text for w in ["governance", "compliance", "shariah", "risk", "audit", "ethics", "policy"]):
            return "governance_compliance"
        if any(w in text for w in ["service", "satisfaction", "complaint", "experience", "quality"]):
            return "service_excellence"
        return "customer_growth"  # default for a growth-oriented bank

    def score_smart(self, text: str) -> Dict[str, float]:
        text_l = text.lower()
        scores = {}
        for criterion, keywords in SMART_CRITERIA.items():
            hits = sum(1 for k in keywords if k in text_l)
            scores[criterion] = min(100.0, hits * 25.0)
        # Bonus if numbers or percentages present
        if re.search(r"\d+%|\d+\s*(increase|decrease|target|by)", text_l):
            scores["measurable"] = min(100.0, scores["measurable"] + 30)
        return scores

    def score_shariah_alignment(self, text: str) -> float:
        text_l = text.lower()
        hits = sum(1 for w in SHARIAH_POSITIVE if w in text_l)
        return min(100.0, 40 + hits * 15)

    def generate_kpis(self, strategic_objective: str, max_kpis: int = 4) -> List[KPI]:
        theme = self.detect_theme(strategic_objective)
        templates = self.templates.get(theme, self.templates["customer_growth"])
        kpis = []
        for i, t in enumerate(templates[:max_kpis]):
            full_text = f"{t['title']} {t['target']} {t['method']}"
            smart = self.score_smart(full_text)
            shariah = self.score_shariah_alignment(strategic_objective + " " + full_text)
            alignment = (sum(smart.values()) / len(smart) * 0.7) + (shariah * 0.3)

            kpi = KPI(
                id=generate_id("kpi_"),
                title=t["title"],
                description=f"Supports: {strategic_objective}",
                weight=t["weight"],
                measurement_method=t["method"],
                target=t["target"],
                alignment_score=round(alignment, 1),
                shariah_compliant=shariah >= 50
            )
            kpis.append(kpi)
        return kpis

    def create_goal(self, employee_id: str, period: str, strategic_objective: str) -> Goal:
        kpis = self.generate_kpis(strategic_objective)
        overall = sum(k.alignment_score * (k.weight / 100) for k in kpis) if kpis else 0
        # Normalize roughly
        overall = min(100.0, overall * 1.2)

        goal = Goal(
            id=generate_id("goal_"),
            employee_id=employee_id,
            period=period,
            strategic_objective=strategic_objective,
            kpis=kpis,
            overall_alignment_score=round(overall, 1)
        )
        return goal

    def validate_and_score_user_kpi(self, title: str, description: str, target: str) -> Dict[str, Any]:
        full = f"{title} {description} {target}"
        smart = self.score_smart(full)
        shariah = self.score_shariah_alignment(full)
        overall = (sum(smart.values()) / 5 * 0.75) + (shariah * 0.25)

        suggestions = []
        if smart["specific"] < 50:
            suggestions.append("Make the title more specific – avoid vague verbs.")
        if smart["measurable"] < 50:
            suggestions.append("Add a clear number, percentage or measurable target.")
        if smart["time_bound"] < 40:
            suggestions.append("Add a clear deadline or time frame (e.g. by end of Q3 2026).")
        if shariah < 50:
            suggestions.append("Consider language that reflects ethical / Shariah values (fairness, transparency, customer wellbeing).")

        return {
            "smart_scores": smart,
            "shariah_score": round(shariah, 1),
            "overall_alignment": round(overall, 1),
            "suggestions": suggestions,
            "is_strong": overall >= 70
        }
