#!/usr/bin/env python3
"""
AURION EPMS AI Companion
Fully self-contained educational & simulation system for
Employee Performance Management, Competency Framework & Succession Planning.

Designed for any bank (old or new systems) – works offline, role-based,
Islamic-banking aware, low-bandwidth friendly.

Usage:
    python main.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models.database import Database
from models.data_models import generate_id
from models.auth import seed_default_users, attempt_login, create_user, require_role, VALID_ROLES
from engines.goal_cascading import GoalCascadingEngine
from engines.feedback_coach import FeedbackCoach
from engines.competency_engine import CompetencyEngine
from engines.succession_engine import SuccessionEngine
from engines.learning_engine import LearningEngine
from engines.dashboard import ExecutiveDashboard
from data.sample_data import seed

APP_VERSION = "1.4.0"
UPDATE_MANIFEST_URL = "https://aurionglobal.online/epms/version.json"


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nPress Enter to continue...")


def print_header(title: str):
    print("\n" + "=" * 64)
    print(f"  {title}")
    print("=" * 64)


def login(db: Database) -> dict:
    print_header("AURION EPMS AI COMPANION – LOGIN")
    print("  Roles: worker | supervisor | admin | executive")
    print("  Default accounts (demo): admin/aurion2026  |  worker/worker123  |  supervisor/super123")
    print("  Security: salted password + lockout (models/auth.py)")
    print()
    for _ in range(8):
        username = input("  Username: ").strip()
        password = input("  Password: ").strip()
        try:
            session = attempt_login(db, username, password)
            print(f"\n  Welcome, {session['name']} ({session['role']})")
            pause()
            return session
        except ValueError as e:
            print(f"  {e}")
    print("  Login aborted.")
    sys.exit(1)


def check_for_updates():
    """Simple self-update stub – checks remote manifest if reachable."""
    print_header("SELF-UPDATE CHECK")
    print(f"  Current version: {APP_VERSION}")
    print(f"  Manifest URL: {UPDATE_MANIFEST_URL}")
    try:
        import urllib.request
        with urllib.request.urlopen(UPDATE_MANIFEST_URL, timeout=5) as resp:
            data = resp.read().decode()
            print("  Remote response received (content may be HTML until real manifest is published).")
            print("  In production: parse JSON version, compare, download content packs if newer.")
    except Exception as e:
        print(f"  Offline or no manifest yet: {type(e).__name__}")
        print("  App continues fully offline with current content.")
    print("\n  Self-sustain design: content packs can be placed on shared drive / USB / intranet.")
    print("  Future: signed content updates from aurionglobal.online without code changes.")
    pause()


def admin_menu(db: Database, current_user: dict):
    while True:
        clear()
        print_header("ADMIN PANEL")
        print(f"  Logged in as: {current_user['name']}")
        print("""
  1. List all users
  2. Create new user
  3. View system info
  4. Check for content updates
  0. Back to main menu
""")
        ch = input("  Select: ").strip()
        if ch == "1":
            users = db.get_all_users()
            print("\n  Users:")
            for u in users:
                print(f"    {u['username']:15} | {u['role']:12} | {u['name']}")
            pause()
        elif ch == "2":
            uname = input("  New username: ").strip().lower()
            pwd = input("  Password (min 6 chars): ").strip()
            role = input(f"  Role ({'/'.join(VALID_ROLES)}): ").strip().lower() or "worker"
            name = input("  Display name: ").strip() or uname
            try:
                create_user(db, uname, pwd, role, name)
                print("  User created successfully.")
            except ValueError as e:
                print(f"  Error: {e}")
            pause()
        elif ch == "3":
            show_architecture()
        elif ch == "4":
            check_for_updates()
        elif ch == "0":
            break


def main_menu():
    db = Database()
    # Seed if empty
    if not db.get_all_competencies():
        seed(db)
    seed_default_users(db)

    goal_engine = GoalCascadingEngine()
    feedback_engine = FeedbackCoach()
    competency_engine = CompetencyEngine(db)
    succession_engine = SuccessionEngine(db)
    learning_engine = LearningEngine(db)
    dashboard = ExecutiveDashboard(db)

    current_user = login(db)

    while True:
        clear()
        print_header("AURION EPMS AI COMPANION")
        print(f"  v{APP_VERSION} | Self-contained | Offline-first | Self-updating content")
        print(f"\n  Logged in as: {current_user['name']} ({current_user['role']})")
        print("""
  1. Goal Cascading Engine          (SMART + Shariah-aligned KPIs)
  2. Feedback & Coaching Coach      (Conversation quality scoring)
  3. Competency Assessment Engine   (Gap analysis + calibration)
  4. Succession Readiness Engine    (Scenarios + risk heatmap)
  5. Learning & Micro-learning      (Adaptive modules + certificates)
  6. Executive Dashboard            (Performance + Succession view)
  7. Switch Role / User
  8. System Info & Architecture
  9. Check for Updates / Self-sustain
""")
        if current_user["role"] == "admin":
            print("  A. Admin Panel (users, content)")
        print("  0. Exit")
        choice = input("\n  Select option: ").strip().lower()

        if choice == "1":
            run_goal_engine(goal_engine, db, current_user)
        elif choice == "2":
            run_feedback_coach(feedback_engine, db, current_user)
        elif choice == "3":
            run_competency_engine(competency_engine, db, current_user)
        elif choice == "4":
            run_succession_engine(succession_engine, db, current_user)
        elif choice == "5":
            run_learning(learning_engine, current_user)
        elif choice == "6":
            run_dashboard(dashboard)
        elif choice == "7":
            current_user = switch_user(db)
        elif choice == "8":
            show_architecture()
        elif choice == "9":
            check_for_updates()
        elif choice == "a" and current_user["role"] == "admin":
            admin_menu(db, current_user)
        elif choice == "0":
            print("\n  Thank you for using AURION EPMS AI Companion.")
            print("  Designed for Shabelle Bank digital direction & any bank system.\n")
            break
        else:
            print("  Invalid choice.")
            pause()


def run_goal_engine(engine, db, user):
    print_header("GOAL CASCADING ENGINE")
    print("  Generate SMART + Shariah-aligned KPIs from a strategic objective.\n")
    objective = input("  Enter strategic objective (or press Enter for example):\n  > ").strip()
    if not objective:
        objective = "Grow digital wallet (HelloCash) adoption and improve customer experience while maintaining full Shariah compliance and operational efficiency."

    period = input("  Period (e.g. 2026-H2) [2026-H2]: ").strip() or "2026-H2"
    emp_id = user["id"]

    goal = engine.create_goal(emp_id, period, objective)
    db.save_goal({
        "id": goal.id,
        "employee_id": goal.employee_id,
        "period": goal.period,
        "strategic_objective": goal.strategic_objective,
        "kpis": [k.__dict__ for k in goal.kpis],
        "overall_alignment_score": goal.overall_alignment_score
    })

    print(f"\n  Strategic Objective:\n  {goal.strategic_objective}")
    print(f"\n  Overall Alignment Score: {goal.overall_alignment_score}/100")
    print("\n  Generated KPIs:")
    for i, k in enumerate(goal.kpis, 1):
        print(f"\n  {i}. {k.title}")
        print(f"     Weight: {k.weight}%  |  Target: {k.target}")
        print(f"     Method: {k.measurement_method}")
        print(f"     Alignment: {k.alignment_score}  |  Shariah-compliant: {k.shariah_compliant}")

    print("\n  --- Validate your own KPI ---")
    title = input("  KPI Title (or skip): ").strip()
    if title:
        desc = input("  Description: ").strip()
        target = input("  Target: ").strip()
        result = engine.validate_and_score_user_kpi(title, desc, target)
        print(f"\n  Overall Alignment: {result['overall_alignment']}")
        print(f"  SMART scores: {result['smart_scores']}")
        print(f"  Shariah score: {result['shariah_score']}")
        if result["suggestions"]:
            print("  Suggestions:")
            for s in result["suggestions"]:
                print(f"    • {s}")
    pause()


def run_feedback_coach(engine, db, user):
    print_header("FEEDBACK & COACHING COACH")
    print("  Paste or type a performance conversation (or use the example).\n")
    print("  Example conversation is loaded if you press Enter.\n")
    text = input("  Conversation text:\n  > ").strip()
    if not text:
        text = """Amina, I appreciate how you handled the difficult customer last Tuesday when the mobile app was down. You stayed calm, explained the alternative HelloCash process clearly, and the customer left satisfied. That is exactly the service standard we want. One area to develop: the weekly digital adoption report was submitted two days late twice this month. When the report is late it delays the district dashboard. Can we agree that from now on it will be on my desk every Thursday by 10:00? I will also help you automate part of the data pull."""

    analysis = engine.analyse(text)
    session = engine.create_session(user["id"], "supervisor_demo", text)
    db.save_feedback({
        "id": session.id,
        "employee_id": session.employee_id,
        "supervisor_id": session.supervisor_id,
        "conversation_text": session.conversation_text,
        "quality_score": session.quality_score,
        "strengths": session.strengths,
        "suggestions": session.suggestions,
        "balance_score": session.balance_score,
        "specificity_score": session.specificity_score
    })

    print(f"\n  Quality Score:        {analysis['quality_score']}/100  {'✓ High quality' if analysis['is_high_quality'] else ''}")
    print(f"  Balance Score:        {analysis['balance_score']}/100")
    print(f"  Specificity Score:    {analysis['specificity_score']}/100")
    print(f"  Positive markers:     {analysis['positive_markers']}")
    print(f"  Constructive markers: {analysis['constructive_markers']}")

    if analysis["strengths"]:
        print("\n  Strengths detected:")
        for s in analysis["strengths"]:
            print(f"    ✓ {s}")
    if analysis["suggestions"]:
        print("\n  Coaching suggestions:")
        for s in analysis["suggestions"]:
            print(f"    → {s}")

    print(f"\n  Tip: {engine.get_coaching_tip(user.get('role', 'supervisor'))}")
    pause()


def run_competency_engine(engine, db, user):
    print_header("COMPETENCY ASSESSMENT ENGINE")
    comps = db.get_all_competencies()
    print("  Available competencies:")
    for i, c in enumerate(comps, 1):
        print(f"    {i}. {c['name']} ({c['category']})")

    try:
        idx = int(input("\n  Select competency number: ").strip()) - 1
        comp = comps[idx]
    except (ValueError, IndexError):
        print("  Invalid selection.")
        pause()
        return

    print(f"\n  Assessing: {comp['name']}")
    try:
        assessed = int(input("  Assessed level (1-5): ").strip())
        required = int(input("  Required level for role (1-5): ").strip())
    except ValueError:
        print("  Invalid level.")
        pause()
        return

    evidence = input("  Brief evidence / example (optional): ").strip()
    evidences = [{"description": evidence, "date": "2026-08", "source": "supervisor"}] if evidence else []

    assessment = engine.assess(user["id"], comp["id"], assessed, required, evidences, user["id"])
    db.save_assessment({
        "id": assessment.id,
        "employee_id": assessment.employee_id,
        "competency_id": assessment.competency_id,
        "assessed_level": assessment.assessed_level,
        "required_level": assessment.required_level,
        "evidences": [e.__dict__ for e in assessment.evidences],
        "gap": assessment.gap,
        "assessor_id": assessment.assessor_id
    })

    print(f"\n  Gap: {assessment.gap} (positive = development needed)")
    gap_report = engine.gap_analysis(user["id"])
    print(f"  Overall readiness for assessed competencies: {gap_report['overall_readiness_pct']}%")
    if gap_report["development_plan"]:
        print("\n  Suggested development plan:")
        for d in gap_report["development_plan"]:
            print(f"    • {d['competency']}: {d['current']} → {d['target']} ({d['priority']})")
            print(f"      {d['suggested_action']}")
    pause()


def run_succession_engine(engine, db, user):
    print_header("SUCCESSION READINESS & RISK ENGINE")
    print("  Building a sample critical role for demonstration...\n")

    # Demo candidates
    c1 = engine.assess_candidate("emp_001", "Amina Hassan", "Branch Manager", 82, 75, 70, 7)
    c2 = engine.assess_candidate("emp_003", "Fatima Mohamed", "Digital Channels Officer", 78, 85, 80, 4.5)
    c3 = engine.assess_candidate("emp_002", "Omar Abdi", "Customer Service Officer", 65, 70, 55, 3)

    role = engine.build_critical_role(
        title="Branch Manager – Key Growth District",
        department="Retail Banking",
        required_competencies=["comp_leadership", "comp_customer", "comp_digital", "comp_integrity"],
        candidates=[c1, c2, c3],
        min_readiness=70.0
    )
    db.save_critical_role({
        "id": role.id,
        "title": role.title,
        "department": role.department,
        "required_competencies": role.required_competencies,
        "min_readiness_score": role.min_readiness_score,
        "candidates": [c.__dict__ for c in role.candidates],
        "single_point_of_failure": role.single_point_of_failure
    })

    print(f"  Critical Role: {role.title}")
    print(f"  Single Point of Failure: {'YES – RISK' if role.single_point_of_failure else 'No'}")
    print("\n  Candidates:")
    for c in role.candidates:
        print(f"    • {c.name} ({c.current_role})")
        print(f"      Readiness: {c.readiness_score}  |  Risk if lost: {c.risk_if_lost}")
        for a in c.development_actions:
            print(f"        → {a}")

    print("\n  Generated Scenarios:")
    for s in engine.generate_scenarios(role):
        print(f"\n    [{s['risk_level']}] {s['name']}")
        print(f"    {s['description']}")
        print(f"    Timeline: {s['timeline']}")
        for a in s["actions"][:3]:
            print(f"      • {a}")
    pause()


def run_learning(engine, user):
    print_header("LEARNING & MICRO-LEARNING ENGINE")
    modules = engine.list_modules()
    print("  Available modules:")
    for i, m in enumerate(modules, 1):
        print(f"    {i}. {m['title']} ({m['duration_minutes']} min) – {m['category']}")

    next_id = engine.recommend_next(user["id"], user["role"])
    if next_id:
        print(f"\n  Recommended next: {engine.get_module(next_id).title}")

    try:
        idx = int(input("\n  Select module number to study: ").strip()) - 1
        mod = engine.get_module(modules[idx]["id"])
    except (ValueError, IndexError):
        print("  Invalid.")
        pause()
        return

    print(f"\n  --- {mod.title} ---")
    print(mod.content)
    print("\n  Quiz:")
    answers = []
    for i, q in enumerate(mod.quiz):
        print(f"\n  Q{i+1}. {q['q']}")
        for j, opt in enumerate(q["options"]):
            print(f"      {j}. {opt}")
        try:
            ans = int(input("  Your answer (number): ").strip())
        except ValueError:
            ans = -1
        answers.append(ans)

    result = engine.submit_quiz(user["id"], mod.id, answers, user["role"])
    print(f"\n  Score: {result['score']}%  |  Passed: {result['passed']}")
    if result.get("certificate"):
        print(f"  Certificate issued: {result['certificate']}")
    if result.get("next_recommended"):
        nxt = engine.get_module(result["next_recommended"])
        print(f"  Next recommended: {nxt.title if nxt else result['next_recommended']}")
    pause()


def run_dashboard(dashboard):
    print_header("EXECUTIVE DASHBOARD SIMULATOR")
    health = dashboard.overall_health()
    perf = dashboard.performance_distribution()
    succ = dashboard.succession_coverage()

    print("\n  PERFORMANCE DISTRIBUTION")
    for k, v in perf["distribution"].items():
        print(f"    {k}: {v}")
    print(f"  Note: {perf.get('note', '')}")
    print(f"  Health: {perf.get('health_indicator', '')}")

    print("\n  SUCCESSION COVERAGE")
    print(f"  {succ.get('summary', '')}")
    hm = succ.get("heatmap", {})
    if hm.get("critical_spof"):
        print("  Critical single-points-of-failure:")
        for r in hm["critical_spof"]:
            print(f"    ⚠ {r}")

    print("\n  OVERALL HEALTH & NEXT ACTIONS")
    print(f"  {health['digital_alignment_note']}")
    print("\n  Recommended leadership actions:")
    for a in health["next_leadership_actions"]:
        print(f"    → {a}")
    pause()


def switch_user(db):
    employees = db.get_all_employees()
    print_header("SWITCH ROLE / USER")
    for i, e in enumerate(employees, 1):
        print(f"  {i}. {e['name']} – {e['role']} ({e['department']})")
    print("  5. Executive (CEO view)")
    try:
        idx = int(input("  Select: ").strip())
        if idx == 5:
            return {"id": "exec_001", "name": "CEO / Senior Leadership", "role": "executive"}
        emp = employees[idx - 1]
        role = "supervisor" if "Manager" in emp["role"] else "employee"
        return {"id": emp["id"], "name": emp["name"], "role": role}
    except (ValueError, IndexError):
        return {"id": "emp_001", "name": "Amina Hassan", "role": "supervisor"}


def show_architecture():
    print_header("SYSTEM ARCHITECTURE & DESIGN PRINCIPLES")
    print("""
  DESIGN PRINCIPLES (Non-negotiable)
  • Self-contained (PWA-ready logic + local SQLite)
  • Self-updating (content packs can be refreshed)
  • Independent of any specific HRIS
  • Role-based simplicity (Employee → Supervisor → HR → CEO)
  • Low-bandwidth / mobile-first friendly
  • Islamic-banking aware language & values

  LAYERED ARCHITECTURE
  1. Data & Content Layer     – SQLite / IndexedDB (offline)
  2. Algorithm / Intelligence – Rule engines + scoring models
  3. Service Layer            – Goal, Feedback, Competency, Succession, Learning
  4. Presentation Layer       – CLI today / PWA tomorrow
  5. Integration Layer        – Excel/CSV ready (any bank system)

  CORE ALGORITHMS IMPLEMENTED
  • Goal Cascading Engine
  • Feedback & Coaching Coach
  • Competency Assessment Engine
  • Succession Readiness & Risk Engine
  • Learning Engine (adaptive + certificates)
  • Executive Dashboard Simulator

  This prototype runs fully offline after first start and works with
  any existing or future HR software via simple import/export.
""")
    pause()


if __name__ == "__main__":
    main_menu()
