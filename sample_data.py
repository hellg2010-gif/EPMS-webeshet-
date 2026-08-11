"""
Seed sample data aligned with Shabelle Bank context (Islamic commercial bank, digital growth).
"""

from models.database import Database
from models.data_models import generate_id


def seed(db: Database):
    # Competencies (core + Islamic values + digital)
    competencies = [
        {
            "id": "comp_integrity",
            "name": "Integrity & Amanah",
            "category": "islamic_values",
            "description": "Acts with honesty, keeps promises, protects the trust of customers and the Bank.",
            "behavioral_indicators": {
                "1": ["Sometimes cuts corners under pressure"],
                "3": ["Consistently honest; reports issues promptly"],
                "5": ["Role model of ethical behaviour; coaches others on Amanah"]
            },
            "shariah_aligned": True
        },
        {
            "id": "comp_customer",
            "name": "Customer Centricity",
            "category": "core",
            "description": "Understands customer needs and delivers excellent, ethical service.",
            "behavioral_indicators": {
                "1": ["Reactive only"],
                "3": ["Proactively solves customer issues within SLA"],
                "5": ["Anticipates needs; drives digital inclusion initiatives"]
            },
            "shariah_aligned": True
        },
        {
            "id": "comp_digital",
            "name": "Digital Fluency",
            "category": "functional",
            "description": "Confidently uses and promotes the Bank’s digital channels (mobile, HelloCash, internet banking).",
            "behavioral_indicators": {
                "1": ["Avoids digital tools"],
                "3": ["Uses all channels effectively and helps customers onboard"],
                "5": ["Champions digital adoption; trains others; suggests improvements"]
            },
            "shariah_aligned": False
        },
        {
            "id": "comp_leadership",
            "name": "People Leadership",
            "category": "leadership",
            "description": "Sets clear goals, coaches staff, builds capability and holds people accountable fairly.",
            "behavioral_indicators": {
                "1": ["Avoids difficult conversations"],
                "3": ["Regular feedback; fair ratings; supports development"],
                "5": ["Builds strong successors; creates high-performance climate"]
            },
            "shariah_aligned": True
        },
        {
            "id": "comp_results",
            "name": "Results Orientation",
            "category": "core",
            "description": "Delivers on commitments while upholding quality and compliance.",
            "behavioral_indicators": {
                "1": ["Misses targets frequently"],
                "3": ["Meets most targets with quality"],
                "5": ["Consistently exceeds; raises the bar for the team"]
            },
            "shariah_aligned": False
        }
    ]

    for c in competencies:
        db.save_competency(c)

    # Sample employees
    employees = [
        {"id": "emp_001", "name": "Amina Hassan", "role": "Branch Manager", "department": "Jijiga Main Branch", "grade": "Manager", "supervisor_id": "emp_010", "join_date": "2019-03-15", "competency_scores": {"comp_integrity": 4, "comp_customer": 4, "comp_digital": 3, "comp_leadership": 3, "comp_results": 4}},
        {"id": "emp_002", "name": "Omar Abdi", "role": "Customer Service Officer", "department": "Jijiga Main Branch", "grade": "Officer", "supervisor_id": "emp_001", "join_date": "2022-07-01", "competency_scores": {"comp_integrity": 3, "comp_customer": 3, "comp_digital": 4, "comp_leadership": 2, "comp_results": 3}},
        {"id": "emp_003", "name": "Fatima Mohamed", "role": "Digital Channels Officer", "department": "Head Office – Digital", "grade": "Officer", "supervisor_id": "emp_010", "join_date": "2021-11-20", "competency_scores": {"comp_integrity": 4, "comp_customer": 3, "comp_digital": 5, "comp_leadership": 2, "comp_results": 4}},
        {"id": "emp_010", "name": "Ibrahim Yusuf", "role": "District Manager", "department": "Somali Region", "grade": "Senior Manager", "supervisor_id": None, "join_date": "2016-05-10", "competency_scores": {"comp_integrity": 5, "comp_customer": 4, "comp_digital": 3, "comp_leadership": 4, "comp_results": 4}},
    ]

    for e in employees:
        db.save_employee(e)

    print("Sample data seeded successfully (5 competencies, 4 employees).")
