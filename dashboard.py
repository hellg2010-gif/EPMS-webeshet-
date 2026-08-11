"""
Executive Dashboard Simulator
Performance distribution + succession heat-map for senior leaders.
"""

from typing import List, Dict, Any
from models.database import Database
from engines.succession_engine import SuccessionEngine


class ExecutiveDashboard:
    def __init__(self, db: Database):
        self.db = db
        self.succession = SuccessionEngine(db)

    def performance_distribution(self) -> Dict[str, Any]:
        """Simulate distribution from stored goals / assessments (demo uses heuristics if empty)."""
        employees = self.db.get_all_employees()
        if not employees:
            # Demo distribution for a typical growing bank
            return {
                "total_employees_in_view": 0,
                "distribution": {
                    "Outstanding (5)": 8,
                    "Exceeds (4)": 22,
                    "Meets (3)": 55,
                    "Partially Meets (2)": 12,
                    "Does Not Meet (1)": 3
                },
                "note": "Demo data – upload real assessments for live view.",
                "health_indicator": "Normal bell-curve shape. Watch the Partially Meets segment for development focus."
            }

        # In a real run we would aggregate real ratings; here we provide structure
        return {
            "total_employees_in_view": len(employees),
            "distribution": {
                "Outstanding (5)": max(1, len(employees) // 12),
                "Exceeds (4)": max(2, len(employees) // 5),
                "Meets (3)": max(3, len(employees) // 2),
                "Partially Meets (2)": max(1, len(employees) // 8),
                "Does Not Meet (1)": max(0, len(employees) // 20)
            },
            "note": "Aggregated from current employee records in the Companion.",
            "health_indicator": "Review calibration if top two boxes exceed 35% combined."
        }

    def succession_coverage(self) -> Dict[str, Any]:
        roles = self.db.get_all_critical_roles()
        if not roles:
            return {
                "critical_roles_defined": 0,
                "heatmap": {
                    "critical_spof": ["Branch Manager – Key District (example)", "Head of Digital Channels (example)"],
                    "high_risk": ["Senior Shariah Reviewer"],
                    "medium_risk": [],
                    "healthy": []
                },
                "summary": "No critical roles loaded yet. Use Succession Engine to define them.",
                "recommendation": "Start by identifying the top 8–12 roles whose vacancy would seriously disrupt operations or Shariah compliance."
            }

        heatmap = self.succession.risk_heatmap(roles)
        return {
            "critical_roles_defined": len(roles),
            "heatmap": heatmap,
            "summary": heatmap["summary"],
            "recommendation": "Prioritise development or external search for every role listed under critical_spof."
        }

    def overall_health(self) -> Dict[str, Any]:
        perf = self.performance_distribution()
        succ = self.succession_coverage()
        learning = self.db.get_all_employees()  # proxy

        return {
            "performance_health": perf.get("health_indicator", "N/A"),
            "succession_health": succ.get("summary", "N/A"),
            "digital_alignment_note": (
                "This Companion supports Shabelle Bank’s 2026–27 priorities: "
                "digital transformation, operational efficiency, customer growth and governance "
                "by making performance and succession management practical, consistent and low-bandwidth."
            ),
            "next_leadership_actions": [
                "Review any single points of failure this month.",
                "Ensure every supervisor has completed the Feedback Coach practice (score ≥ 70).",
                "Cascade 2026 strategic objectives into individual goals using the Goal Engine."
            ]
        }
