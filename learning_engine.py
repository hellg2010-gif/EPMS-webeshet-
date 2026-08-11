"""
Learning & Micro-learning Engine
Adaptive sequencing + local certificates.
"""

from typing import List, Dict, Any, Optional
from models.data_models import generate_id, LearningModule, UserProgress
from models.database import Database
from datetime import datetime


# Built-in educational content (self-contained)
BUILTIN_MODULES = [
    {
        "id": "mod_epms_intro",
        "title": "Introduction to Shabelle Bank EPMS",
        "category": "EPMS Foundations",
        "content": """The Employee Performance Management System (EPMS) at Shabelle Bank aligns individual contribution with the Bank’s Islamic banking principles, customer growth, operational efficiency and governance priorities.

Key principles:
• Fairness and transparency (Adl & Amanah)
• Continuous dialogue rather than once-a-year appraisal
• Linkage of goals to branch / district / Head Office strategy
• Development focus – every employee can improve

Your role as supervisor is to set clear expectations, provide ongoing feedback, and help staff grow.""",
        "duration_minutes": 12,
        "quiz": [
            {"q": "What is the primary purpose of EPMS at Shabelle Bank?", "options": ["Only annual rating", "Align individual work with strategy and develop people", "Punish poor performers", "Replace managers"], "answer": 1},
            {"q": "Which value is central to performance conversations?", "options": ["Secrecy", "Fairness and transparency", "Speed only", "Hierarchy"], "answer": 1}
        ]
    },
    {
        "id": "mod_smart_goals",
        "title": "Writing SMART & Shariah-aligned Goals",
        "category": "Goal Setting",
        "content": """SMART goals are Specific, Measurable, Achievable, Relevant and Time-bound.

At Shabelle Bank we also ensure goals respect Islamic banking values:
• Avoid any element that could lead to Riba or unethical pressure
• Emphasise customer wellbeing, fairness and long-term relationship
• Link to real customer outcomes and digital inclusion

Example of a strong goal:
“Increase the number of active HelloCash wallet users in my branch by 18% by 31 December 2026, measured by monthly active users report, while maintaining customer complaint rate below 2%.”""",
        "duration_minutes": 15,
        "quiz": [
            {"q": "Which element is missing from: ‘Improve customer service’?", "options": ["Nothing", "Measurable target and deadline", "It is perfect", "Only the word SMART"], "answer": 1},
            {"q": "Why add Shariah alignment to goals?", "options": ["It is optional marketing", "It ensures ethical, sustainable performance consistent with the Bank’s identity", "To make goals longer", "Regulators require the word Shariah"], "answer": 1}
        ]
    },
    {
        "id": "mod_feedback",
        "title": "Effective Performance Conversations",
        "category": "Feedback & Coaching",
        "content": """High-quality feedback is:
• Specific (behaviour + example + impact)
• Balanced (recognition + development)
• Forward-looking (agreed actions)

Use the SBI model:
Situation → Behaviour → Impact

Avoid:
• Vague statements (“you are always late”)
• Personality attacks
• Feedback only at year-end

Practice in the AI Companion Feedback Coach until your quality score is consistently above 70.""",
        "duration_minutes": 14,
        "quiz": [
            {"q": "What does SBI stand for?", "options": ["Salary Bonus Incentive", "Situation Behaviour Impact", "Strong Business Idea", "Staff Behaviour Index"], "answer": 1},
            {"q": "When should most feedback be given?", "options": ["Only in the annual review", "Continuously throughout the year", "Only when performance is poor", "Never in writing"], "answer": 1}
        ]
    },
    {
        "id": "mod_competency",
        "title": "Using the Competency Directory",
        "category": "Competency Framework",
        "content": """Shabelle Bank’s Competency Directory defines the behaviours expected at each level for core, functional and leadership competencies.

When assessing:
1. Look for behavioural evidence, not opinions
2. Compare against the required level for the role
3. Record specific examples
4. Use the gap to build a development plan

Calibration meetings help ensure consistency across supervisors and reduce bias.""",
        "duration_minutes": 13,
        "quiz": [
            {"q": "What should assessment be based on?", "options": ["Personal liking", "Behavioural evidence and indicators", "Rumour", "Length of service only"], "answer": 1},
            {"q": "Why hold calibration meetings?", "options": ["To socialise", "To improve consistency and reduce rating bias across managers", "It is optional", "Only for senior staff"], "answer": 1}
        ]
    },
    {
        "id": "mod_succession",
        "title": "Succession Planning Essentials",
        "category": "Talent & Succession",
        "content": """Succession planning protects the Bank from key-person risk and builds a pipeline of ready leaders.

For every critical role we ask:
• Who can step in today?
• Who can be ready in 12–18 months?
• What development do they need?
• Is there a single point of failure?

The AI Companion Succession Engine calculates readiness scores and generates scenarios so you can act before a gap becomes a crisis.""",
        "duration_minutes": 12,
        "quiz": [
            {"q": "What is a single point of failure in succession?", "options": ["A strong candidate", "Only one (or zero) ready successor for a critical role", "A good development plan", "High performance"], "answer": 1},
            {"q": "Readiness score combines which factors?", "options": ["Only age", "Performance, potential, competencies and experience", "Salary grade only", "Number of years in the bank only"], "answer": 1}
        ]
    },
    # ========== BEGINNER LEVEL ==========
    {
        "id": "mod_beginner_roles",
        "title": "Understanding Your Role in EPMS (Beginner)",
        "category": "Beginner - Foundations",
        "level": "beginner",
        "content": """As a new employee or first-time supervisor at Shabelle Bank, your role in the Employee Performance Management System is simple but powerful.

Employees:
• Understand the goals set with your supervisor
• Track your own progress weekly
• Ask for feedback early and often
• Prepare evidence of your achievements before reviews

Supervisors:
• Translate branch targets into clear individual goals
• Hold short, regular check-ins (not only annual)
• Recognise good work publicly and coach privately
• Document conversations fairly

Remember: EPMS is not about catching people out. It is about helping every colleague succeed while the Bank grows ethically under Islamic principles.""",
        "duration_minutes": 10,
        "quiz": [
            {"q": "Who is responsible for tracking weekly progress?", "options": ["Only HR", "The employee themselves", "Only the CEO", "External auditors"], "answer": 1},
            {"q": "When should most feedback happen?", "options": ["Only at year end", "Regularly throughout the year", "Never", "Only when there is a problem"], "answer": 1}
        ]
    },
    {
        "id": "mod_beginner_islamic",
        "title": "Islamic Banking Values in Daily Performance (Beginner)",
        "category": "Beginner - Values",
        "level": "beginner",
        "content": """Shabelle Bank operates under Islamic banking principles. This affects how we set goals and give feedback.

Key values that guide performance:
• Adl (Justice / Fairness) – rate people based on evidence, not favouritism
• Amanah (Trustworthiness) – keep promises to customers and colleagues
• Ihsan (Excellence) – strive for quality in every transaction
• Avoid Riba or pressure that forces unethical sales

In practice: Never set a target that pushes staff to mis-sell products or hide risks. Always link goals to real customer benefit and long-term relationship.""",
        "duration_minutes": 11,
        "quiz": [
            {"q": "What does Amanah mean in the workplace?", "options": ["Speed", "Trustworthiness and keeping promises", "High sales only", "Strict hierarchy"], "answer": 1},
            {"q": "Should targets ever encourage mis-selling?", "options": ["Yes if numbers are high", "No – it violates Islamic principles and Bank policy", "Only for new staff", "It is acceptable in competitive markets"], "answer": 1}
        ]
    },
    # ========== INTERMEDIATE LEVEL ==========
    {
        "id": "mod_intermediate_pip",
        "title": "Handling Performance Improvement Plans (Intermediate)",
        "category": "Intermediate - Coaching",
        "level": "intermediate",
        "content": """A Performance Improvement Plan (PIP) is a structured, time-bound support process – not a punishment.

When to use a PIP:
• Persistent gap after normal coaching
• Clear evidence of under-performance against agreed goals
• Willingness of the employee to improve

Structure of a good PIP (30-60-90 days):
1. Specific gaps with examples
2. Clear success criteria
3. Support the Bank will provide (training, mentoring, tools)
4. Weekly check-in schedule
5. Consequences if no improvement after full support

Always document the conversation and agree the plan together. The AI Companion Feedback Coach can help you draft the language before the meeting.""",
        "duration_minutes": 16,
        "quiz": [
            {"q": "Is a PIP primarily a punishment tool?", "options": ["Yes", "No – it is a structured support process", "Only for senior staff", "It replaces the annual review"], "answer": 1},
            {"q": "What must a PIP include?", "options": ["Only threats", "Specific gaps, success criteria, support offered and timeline", "Salary reduction only", "Immediate termination"], "answer": 1}
        ]
    },
    {
        "id": "mod_intermediate_calibration",
        "title": "Calibration Meetings & Reducing Bias (Intermediate)",
        "category": "Intermediate - Assessment",
        "level": "intermediate",
        "content": """Calibration meetings bring supervisors together to review ratings for consistency across teams.

Why calibrate:
• Prevents one manager from being much stricter or more generous than others
• Protects the Bank from unfair treatment claims
• Improves trust in the EPMS

How to run a short calibration:
1. Share distribution of ratings (without names first)
2. Discuss outliers with evidence
3. Agree adjustments if needed
4. Document the final distribution

Use the Competency Engine calibration view in the AI Companion to prepare data before the meeting.""",
        "duration_minutes": 14,
        "quiz": [
            {"q": "What is the main purpose of calibration?", "options": ["To socialise", "To ensure consistency and reduce bias across managers", "To reduce all ratings", "Only for executives"], "answer": 1},
            {"q": "Should names be shown first in calibration?", "options": ["Yes always", "Better to start with anonymous distribution then discuss evidence", "Never show data", "Only show top performers"], "answer": 1}
        ]
    },
    # ========== ADVANCED LEVEL ==========
    {
        "id": "mod_advanced_succession_risk",
        "title": "Advanced Succession Risk Management",
        "category": "Advanced - Talent",
        "level": "advanced",
        "content": """For critical roles, the Bank must maintain readiness heatmaps and scenario plans.

Advanced practices:
• Identify single points of failure (SPOF) every quarter
• Maintain at least two ready or near-ready successors for every critical role
• Link succession directly to development budgets and stretch assignments
• Include emergency cover (who acts if the person leaves tomorrow)
• Review external market for hard-to-find specialist roles (e.g. senior Shariah scholars, digital architects)

The Succession Engine in this Companion calculates readiness scores and flags SPOFs automatically. Use it before every talent review meeting with senior leadership.""",
        "duration_minutes": 18,
        "quiz": [
            {"q": "What is a single point of failure (SPOF)?", "options": ["A high performer", "A critical role with zero or one ready successor", "A good development plan", "Any branch manager"], "answer": 1},
            {"q": "How often should SPOF reviews happen?", "options": ["Once every 5 years", "At least quarterly for critical roles", "Only when someone resigns", "Never"], "answer": 1}
        ]
    },
    {
        "id": "mod_advanced_digital_kpi",
        "title": "Designing Digital & Customer KPIs for Islamic Banks (Advanced)",
        "category": "Advanced - Goal Setting",
        "level": "advanced",
        "content": """As Shabelle Bank expands HelloCash, mobile banking and online onboarding, KPIs must balance growth with ethics and quality.

Best-practice digital KPIs:
• Active digital users (not just registered)
• Digital transaction share vs branch
• Onboarding completion rate without manual intervention
• Customer complaint rate on digital channels
• First-time resolution rate
• Shariah documentation completeness for digital financing

Avoid pure volume targets that ignore quality or push staff into grey-area practices. Always pair growth metrics with quality and compliance guards.""",
        "duration_minutes": 15,
        "quiz": [
            {"q": "Why pair growth KPIs with quality metrics?", "options": ["It is optional", "To prevent unethical pressure and protect long-term customer trust", "To make reports longer", "Regulators forbid pure growth targets"], "answer": 1},
            {"q": "What is a strong digital KPI example?", "options": ["Number of accounts opened only", "Active digital users + onboarding completion rate + complaint rate", "Only branch footfall", "Number of staff"], "answer": 1}
        ]
    }
]


class LearningEngine:
    def __init__(self, db: Database):
        self.db = db
        # Filter to only fields accepted by LearningModule
        allowed = {"id", "title", "category", "content", "duration_minutes", "quiz", "required_score"}
        self.modules = {}
        for m in BUILTIN_MODULES:
            clean = {k: v for k, v in m.items() if k in allowed}
            self.modules[m["id"]] = LearningModule(**clean)

    def list_modules(self) -> List[Dict]:
        return [
            {
                "id": m.id,
                "title": m.title,
                "category": m.category,
                "duration_minutes": m.duration_minutes
            }
            for m in self.modules.values()
        ]

    def get_module(self, module_id: str) -> Optional[LearningModule]:
        return self.modules.get(module_id)

    def recommend_next(self, user_id: str, role: str = "supervisor") -> Optional[str]:
        progress = self.db.get_progress(user_id) or {
            "completed_modules": [],
            "quiz_scores": {}
        }
        completed = set(progress.get("completed_modules", []))
        scores = progress.get("quiz_scores", {})

        # Prefer modules with low or missing scores
        for mid, mod in self.modules.items():
            if mid not in completed:
                return mid
            if scores.get(mid, 100) < 70:
                return mid
        return None  # all done

    def submit_quiz(self, user_id: str, module_id: str, answers: List[int], role: str = "supervisor") -> Dict[str, Any]:
        mod = self.modules.get(module_id)
        if not mod:
            return {"error": "Module not found"}

        correct = 0
        for i, q in enumerate(mod.quiz):
            if i < len(answers) and answers[i] == q["answer"]:
                correct += 1
        score = round(100.0 * correct / max(1, len(mod.quiz)), 1)
        passed = score >= mod.required_score

        # Update progress
        progress = self.db.get_progress(user_id) or {
            "user_id": user_id,
            "role": role,
            "completed_modules": [],
            "quiz_scores": {},
            "simulation_history": [],
            "certificates": []
        }
        if module_id not in progress["completed_modules"]:
            progress["completed_modules"].append(module_id)
        progress["quiz_scores"][module_id] = score

        if passed and module_id not in progress["certificates"]:
            cert_id = f"CERT-{module_id.upper()}-{user_id[:6]}-{datetime.utcnow().strftime('%Y%m')}"
            progress["certificates"].append(cert_id)

        self.db.save_progress(progress)

        return {
            "score": score,
            "passed": passed,
            "correct": correct,
            "total": len(mod.quiz),
            "certificate": progress["certificates"][-1] if passed else None,
            "next_recommended": self.recommend_next(user_id, role)
        }

    def get_certificate_list(self, user_id: str) -> List[str]:
        progress = self.db.get_progress(user_id)
        return progress.get("certificates", []) if progress else []
