"""
Feedback & Coaching Coach
Real-time conversation quality scoring + constructive suggestions.
Rule-based + keyword/heuristic analysis (fully offline).
"""

from typing import List, Dict, Any, Tuple
from models.data_models import generate_id, FeedbackSession
import re


POSITIVE_MARKERS = [
    "well done", "excellent", "strong", "appreciate", "thank you", "good job",
    "impressed", "proud", "effective", "successful", "achieved", "exceeded",
    "reliable", "professional", "positive impact"
]

CONSTRUCTIVE_MARKERS = [
    "improve", "develop", "consider", "next time", "opportunity", "gap",
    "could", "suggest", "recommend", "focus on", "work on", "challenge",
    "area for growth", "let's explore"
]

SPECIFICITY_MARKERS = [
    "for example", "specifically", "when you", "on the", "in the meeting",
    "last week", "the report", "the customer", "the transaction", "on date",
    "numbers", "%", "resulted in"
]

VAGUE_MARKERS = [
    "always", "never", "everything", "nothing", "generally", "overall",
    "kind of", "sort of", "maybe", "somehow"
]

BALANCE_IDEAL_RATIO = 0.4  # ~40% positive, 60% constructive is healthy for developmental feedback


class FeedbackCoach:
    """
    Analyses a feedback conversation and returns quality scores + actionable suggestions.
    """

    def analyse(self, conversation: str, employee_name: str = "the employee") -> Dict[str, Any]:
        text = conversation.lower().strip()
        if len(text) < 20:
            return {
                "quality_score": 15.0,
                "balance_score": 0.0,
                "specificity_score": 10.0,
                "strengths": [],
                "suggestions": ["The conversation is too short. Provide concrete observations and examples."],
                "is_high_quality": False
            }

        pos_count = sum(1 for m in POSITIVE_MARKERS if m in text)
        cons_count = sum(1 for m in CONSTRUCTIVE_MARKERS if m in text)
        spec_count = sum(1 for m in SPECIFICITY_MARKERS if m in text)
        vague_count = sum(1 for m in VAGUE_MARKERS if m in text)

        total_markers = max(1, pos_count + cons_count)
        balance_ratio = pos_count / total_markers
        # Score how close to ideal developmental balance
        balance_score = max(0, 100 - abs(balance_ratio - BALANCE_IDEAL_RATIO) * 150)

        # Specificity
        word_count = len(re.findall(r"\w+", text))
        specificity_score = min(100, (spec_count * 18) + (20 if word_count > 80 else 0) - (vague_count * 12))
        specificity_score = max(0, specificity_score)

        # Overall quality (weighted)
        quality = (balance_score * 0.35) + (specificity_score * 0.45) + (min(100, (pos_count + cons_count) * 8) * 0.20)
        quality = round(min(100, max(0, quality)), 1)

        strengths = []
        suggestions = []

        if pos_count >= 2:
            strengths.append("You included positive recognition – this builds psychological safety.")
        if cons_count >= 2:
            strengths.append("You provided developmental / constructive points.")
        if spec_count >= 2:
            strengths.append("Feedback contains concrete examples or references – good specificity.")
        if balance_score >= 70:
            strengths.append("Healthy balance between recognition and development areas.")

        if pos_count == 0:
            suggestions.append("Start with at least one genuine positive observation before moving to development areas.")
        if cons_count == 0:
            suggestions.append("Add clear, actionable development suggestions – pure praise is not enough for growth.")
        if specificity_score < 50:
            suggestions.append("Replace vague statements with specific examples (dates, transactions, behaviours, numbers).")
        if vague_count >= 2:
            suggestions.append("Avoid absolute words like 'always' / 'never'. Focus on observable behaviour.")
        if "you are" in text and "you did" not in text:
            suggestions.append("Prefer behavioural language ('When you did X...') over trait language ('You are...').")

        # Simple structure check
        if not any(w in text for w in ["next", "action", "agree", "follow up", "plan"]):
            suggestions.append("Close the conversation with a clear agreed next action or follow-up date.")

        return {
            "quality_score": quality,
            "balance_score": round(balance_score, 1),
            "specificity_score": round(specificity_score, 1),
            "positive_markers": pos_count,
            "constructive_markers": cons_count,
            "strengths": strengths,
            "suggestions": suggestions,
            "is_high_quality": quality >= 70
        }

    def create_session(self, employee_id: str, supervisor_id: str, conversation: str) -> FeedbackSession:
        analysis = self.analyse(conversation)
        return FeedbackSession(
            id=generate_id("fb_"),
            employee_id=employee_id,
            supervisor_id=supervisor_id,
            conversation_text=conversation,
            quality_score=analysis["quality_score"],
            strengths=analysis["strengths"],
            suggestions=analysis["suggestions"],
            balance_score=analysis["balance_score"],
            specificity_score=analysis["specificity_score"]
        )

    def get_coaching_tip(self, role: str = "supervisor") -> str:
        tips = {
            "supervisor": [
                "Use the SBI model: Situation → Behaviour → Impact.",
                "Ask open questions: 'What do you think went well?' before giving your view.",
                "Always end with a joint action plan and a follow-up date.",
                "Praise in public, coach in private – especially in branch settings."
            ],
            "employee": [
                "Listen fully before responding. Take notes.",
                "Ask for concrete examples if feedback feels vague.",
                "Propose your own development actions – ownership increases follow-through."
            ]
        }
        import random
        return random.choice(tips.get(role, tips["supervisor"]))
