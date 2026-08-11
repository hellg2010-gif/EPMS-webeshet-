"""
Local SQLite storage - fully self-contained, offline-first.
"""

import sqlite3
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

DB_PATH = Path("/tmp") / "aurion_epms.db"


class Database:
    def __init__(self, db_path: Path = DB_PATH):
        if isinstance(db_path, str):
            db_path = Path(db_path)
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _get_conn(self):
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self):
        with self._get_conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS competencies (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT,
                    description TEXT,
                    behavioral_indicators TEXT,
                    shariah_aligned INTEGER DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS employees (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    role TEXT,
                    department TEXT,
                    grade TEXT,
                    supervisor_id TEXT,
                    join_date TEXT,
                    competency_scores TEXT,
                    created_at TEXT
                );

                CREATE TABLE IF NOT EXISTS goals (
                    id TEXT PRIMARY KEY,
                    employee_id TEXT,
                    period TEXT,
                    strategic_objective TEXT,
                    kpis TEXT,
                    overall_alignment_score REAL,
                    created_at TEXT
                );

                CREATE TABLE IF NOT EXISTS assessments (
                    id TEXT PRIMARY KEY,
                    employee_id TEXT,
                    competency_id TEXT,
                    assessed_level INTEGER,
                    required_level INTEGER,
                    evidences TEXT,
                    gap INTEGER,
                    assessor_id TEXT,
                    assessed_at TEXT
                );

                CREATE TABLE IF NOT EXISTS feedback_sessions (
                    id TEXT PRIMARY KEY,
                    employee_id TEXT,
                    supervisor_id TEXT,
                    conversation_text TEXT,
                    quality_score REAL,
                    strengths TEXT,
                    suggestions TEXT,
                    balance_score REAL,
                    specificity_score REAL,
                    created_at TEXT
                );

                CREATE TABLE IF NOT EXISTS critical_roles (
                    id TEXT PRIMARY KEY,
                    title TEXT,
                    department TEXT,
                    required_competencies TEXT,
                    min_readiness_score REAL,
                    candidates TEXT,
                    single_point_of_failure INTEGER
                );

                CREATE TABLE IF NOT EXISTS learning_progress (
                    user_id TEXT PRIMARY KEY,
                    role TEXT,
                    completed_modules TEXT,
                    quiz_scores TEXT,
                    simulation_history TEXT,
                    certificates TEXT
                );

                CREATE TABLE IF NOT EXISTS system_config (
                    key TEXT PRIMARY KEY,
                    value TEXT
                );

                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL DEFAULT '',
                    role TEXT NOT NULL,
                    name TEXT,
                    employee_id TEXT,
                    is_active INTEGER DEFAULT 1,
                    failed_attempts INTEGER DEFAULT 0,
                    locked_until TEXT,
                    created_at TEXT
                );
            """)

    # ---------- Competency CRUD ----------
    def save_competency(self, comp: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO competencies
                (id, name, category, description, behavioral_indicators, shariah_aligned)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                comp["id"], comp["name"], comp["category"], comp["description"],
                json.dumps(comp.get("behavioral_indicators", {})),
                1 if comp.get("shariah_aligned") else 0
            ))

    def get_all_competencies(self) -> List[dict]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM competencies").fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["behavioral_indicators"] = json.loads(d["behavioral_indicators"] or "{}")
                d["shariah_aligned"] = bool(d["shariah_aligned"])
                result.append(d)
            return result

    def get_competency(self, comp_id: str) -> Optional[dict]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM competencies WHERE id=?", (comp_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["behavioral_indicators"] = json.loads(d["behavioral_indicators"] or "{}")
            d["shariah_aligned"] = bool(d["shariah_aligned"])
            return d

    # ---------- Employee ----------
    def save_employee(self, emp: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO employees
                (id, name, role, department, grade, supervisor_id, join_date, competency_scores, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                emp["id"], emp["name"], emp["role"], emp["department"], emp["grade"],
                emp.get("supervisor_id"), emp.get("join_date", ""),
                json.dumps(emp.get("competency_scores", {})),
                datetime.utcnow().isoformat()
            ))

    def get_employee(self, emp_id: str) -> Optional[dict]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM employees WHERE id=?", (emp_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["competency_scores"] = json.loads(d["competency_scores"] or "{}")
            return d

    def get_all_employees(self) -> List[dict]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM employees").fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["competency_scores"] = json.loads(d["competency_scores"] or "{}")
                result.append(d)
            return result

    # ---------- Goals ----------
    def save_goal(self, goal: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO goals
                (id, employee_id, period, strategic_objective, kpis, overall_alignment_score, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                goal["id"], goal["employee_id"], goal["period"], goal["strategic_objective"],
                json.dumps(goal.get("kpis", [])), goal.get("overall_alignment_score", 0),
                goal.get("created_at", datetime.utcnow().isoformat())
            ))

    def get_goals_for_employee(self, emp_id: str) -> List[dict]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM goals WHERE employee_id=?", (emp_id,)).fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["kpis"] = json.loads(d["kpis"] or "[]")
                result.append(d)
            return result

    # ---------- Assessments ----------
    def save_assessment(self, assessment: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO assessments
                (id, employee_id, competency_id, assessed_level, required_level, evidences, gap, assessor_id, assessed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                assessment["id"], assessment["employee_id"], assessment["competency_id"],
                assessment["assessed_level"], assessment["required_level"],
                json.dumps(assessment.get("evidences", [])), assessment.get("gap", 0),
                assessment.get("assessor_id", ""), assessment.get("assessed_at", datetime.utcnow().isoformat())
            ))

    def get_assessments_for_employee(self, emp_id: str) -> List[dict]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM assessments WHERE employee_id=?", (emp_id,)).fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["evidences"] = json.loads(d["evidences"] or "[]")
                result.append(d)
            return result

    # ---------- Feedback ----------
    def save_feedback(self, fb: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO feedback_sessions
                (id, employee_id, supervisor_id, conversation_text, quality_score, strengths, suggestions, balance_score, specificity_score, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                fb["id"], fb["employee_id"], fb["supervisor_id"], fb["conversation_text"],
                fb.get("quality_score", 0), json.dumps(fb.get("strengths", [])),
                json.dumps(fb.get("suggestions", [])), fb.get("balance_score", 0),
                fb.get("specificity_score", 0), fb.get("created_at", datetime.utcnow().isoformat())
            ))

    # ---------- Critical Roles / Succession ----------
    def save_critical_role(self, role: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO critical_roles
                (id, title, department, required_competencies, min_readiness_score, candidates, single_point_of_failure)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                role["id"], role["title"], role["department"],
                json.dumps(role.get("required_competencies", [])),
                role.get("min_readiness_score", 70),
                json.dumps(role.get("candidates", [])),
                1 if role.get("single_point_of_failure") else 0
            ))

    def get_all_critical_roles(self) -> List[dict]:
        with self._get_conn() as conn:
            rows = conn.execute("SELECT * FROM critical_roles").fetchall()
            result = []
            for r in rows:
                d = dict(r)
                d["required_competencies"] = json.loads(d["required_competencies"] or "[]")
                d["candidates"] = json.loads(d["candidates"] or "[]")
                d["single_point_of_failure"] = bool(d["single_point_of_failure"])
                result.append(d)
            return result

    # ---------- Learning Progress ----------
    def save_progress(self, progress: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO learning_progress
                (user_id, role, completed_modules, quiz_scores, simulation_history, certificates)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                progress["user_id"], progress["role"],
                json.dumps(progress.get("completed_modules", [])),
                json.dumps(progress.get("quiz_scores", {})),
                json.dumps(progress.get("simulation_history", [])),
                json.dumps(progress.get("certificates", []))
            ))

    def get_progress(self, user_id: str) -> Optional[dict]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM learning_progress WHERE user_id=?", (user_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["completed_modules"] = json.loads(d["completed_modules"] or "[]")
            d["quiz_scores"] = json.loads(d["quiz_scores"] or "{}")
            d["simulation_history"] = json.loads(d["simulation_history"] or "[]")
            d["certificates"] = json.loads(d["certificates"] or "[]")
            return d

    # ---------- Users / Auth (hardened) ----------
    def save_user(self, user: dict):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO users
                (id, username, password_hash, salt, role, name, employee_id,
                 is_active, failed_attempts, locked_until, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user["id"], user["username"], user["password_hash"],
                user.get("salt", ""), user["role"],
                user.get("name", ""), user.get("employee_id"),
                1 if user.get("is_active", True) else 0,
                user.get("failed_attempts", 0),
                user.get("locked_until"),
                user.get("created_at", datetime.utcnow().isoformat())
            ))

    def get_user_by_username(self, username: str) -> Optional[dict]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["is_active"] = bool(d["is_active"])
            return d

    def update_login_attempts(self, username: str, failed_attempts: int, locked_until: str = None):
        with self._get_conn() as conn:
            conn.execute("""
                UPDATE users SET failed_attempts=?, locked_until=? WHERE username=?
            """, (failed_attempts, locked_until, username))

    def get_all_users(self) -> List[dict]:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT id, username, role, name, employee_id, is_active, failed_attempts, locked_until, created_at FROM users"
            ).fetchall()
            return [dict(r) for r in rows]
