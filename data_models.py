"""
AURION EPMS AI Companion - Core Data Models
Self-contained, offline-first data structures for any bank.
"""

from dataclasses import dataclass, field, asdict
from typing import List, Dict, Optional, Any
from enum import Enum
from datetime import datetime
import uuid
import json


class Role(Enum):
    EMPLOYEE = "employee"
    SUPERVISOR = "supervisor"
    HR = "hr"
    EXECUTIVE = "executive"


class ProficiencyLevel(Enum):
    BEGINNER = 1
    DEVELOPING = 2
    PROFICIENT = 3
    ADVANCED = 4
    EXPERT = 5


class PerformanceRating(Enum):
    DOES_NOT_MEET = 1
    PARTIALLY_MEETS = 2
    MEETS = 3
    EXCEEDS = 4
    OUTSTANDING = 5


@dataclass
class Competency:
    id: str
    name: str
    category: str  # core, functional, leadership, islamic_values
    description: str
    behavioral_indicators: Dict[int, List[str]]  # level -> indicators
    shariah_aligned: bool = False

    def to_dict(self):
        return asdict(self)


@dataclass
class KPI:
    id: str
    title: str
    description: str
    weight: float  # 0-100
    measurement_method: str
    target: str
    alignment_score: float = 0.0  # 0-100 how well aligned to strategic goal
    shariah_compliant: bool = True


@dataclass
class Goal:
    id: str
    employee_id: str
    period: str  # e.g. "2026-H1"
    strategic_objective: str
    kpis: List[KPI] = field(default_factory=list)
    overall_alignment_score: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class Evidence:
    description: str
    date: str
    source: str  # self, peer, supervisor, system


@dataclass
class CompetencyAssessment:
    id: str
    employee_id: str
    competency_id: str
    assessed_level: int
    required_level: int
    evidences: List[Evidence] = field(default_factory=list)
    gap: int = 0
    assessor_id: str = ""
    assessed_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def __post_init__(self):
        self.gap = self.required_level - self.assessed_level


@dataclass
class FeedbackSession:
    id: str
    employee_id: str
    supervisor_id: str
    conversation_text: str
    quality_score: float = 0.0
    strengths: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    balance_score: float = 0.0  # positive vs constructive
    specificity_score: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class SuccessionCandidate:
    employee_id: str
    name: str
    current_role: str
    performance_score: float
    potential_score: float
    competency_readiness: float
    experience_years: float
    readiness_score: float = 0.0
    development_actions: List[str] = field(default_factory=list)
    risk_if_lost: str = "medium"  # low, medium, high, critical


@dataclass
class CriticalRole:
    id: str
    title: str
    department: str
    required_competencies: List[str]
    min_readiness_score: float = 70.0
    candidates: List[SuccessionCandidate] = field(default_factory=list)
    single_point_of_failure: bool = False


@dataclass
class LearningModule:
    id: str
    title: str
    category: str
    content: str
    duration_minutes: int
    quiz: List[Dict[str, Any]] = field(default_factory=list)
    required_score: float = 70.0


@dataclass
class UserProgress:
    user_id: str
    role: str
    completed_modules: List[str] = field(default_factory=list)
    quiz_scores: Dict[str, float] = field(default_factory=dict)
    simulation_history: List[str] = field(default_factory=list)
    certificates: List[str] = field(default_factory=list)


@dataclass
class EmployeeProfile:
    id: str
    name: str
    role: str
    department: str
    grade: str
    supervisor_id: Optional[str] = None
    join_date: str = ""
    current_goals: List[str] = field(default_factory=list)
    competency_scores: Dict[str, int] = field(default_factory=dict)


def generate_id(prefix: str = "") -> str:
    return f"{prefix}{uuid.uuid4().hex[:10]}"
