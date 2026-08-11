"""
virtual_talent_lab.py
Self-contained AI simulator for EPMS, Competency Framework & Succession Planning.
No internet required. All data stays local. Self-updating with incremental learning.
"""

import pandas as pd
import numpy as np
import pickle
import os
from sklearn.linear_model import SGDRegressor
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler

# -------------------------------------------------------------------
# Configuration & File paths
# -------------------------------------------------------------------
DATA_FILE = "workforce_data.csv"
MODEL_EPMS = "epms_model.pkl"
MODEL_RISK = "flight_risk_model.pkl"
SCALER_FILE = "scaler.pkl"

# Competency framework (customisable for any bank)
COMPETENCIES = ['Leadership', 'Innovation', 'Customer_Service', 'Technical_Skill', 'Teamwork']

# Job families (example, can be extended)
JOB_FAMILIES = ['Retail', 'Corporate', 'IT', 'HR', 'Finance']

# Key positions for succession
KEY_POSITIONS = ['Branch_Manager', 'CFO', 'Head_of_IT', 'Chief_Risk_Officer']

# -------------------------------------------------------------------
# Data generation (demo / educational)
# -------------------------------------------------------------------
def generate_demo_data(num_employees=50):
    """Create a realistic dummy workforce dataset."""
    np.random.seed(42)
    ids = [f'EMP{str(i).zfill(3)}' for i in range(1, num_employees+1)]
    families = np.random.choice(JOB_FAMILIES, num_employees)
    data = {'Employee_ID': ids, 'Job_Family': families}
    for comp in COMPETENCIES:
        data[comp] = np.random.randint(40, 100, num_employees)
    # Performance score = weighted competencies + noise
    weights = np.random.dirichlet(np.ones(len(COMPETENCIES)), 1)[0]
    perf = sum(data[c] * weights[i] for i, c in enumerate(COMPETENCIES)) + np.random.normal(0, 5, num_employees)
    data['Performance_Rating'] = np.clip(perf, 0, 100).round(1)
    # Flight risk (based on low satisfaction proxy)
    data['Flight_Risk'] = np.where((data['Performance_Rating'] < 60) | (data['Leadership'] < 50), 1, 0)
    data['Promoted'] = np.where(data['Performance_Rating'] > 80, 1, 0)
    df = pd.DataFrame(data)
    df.to_csv(DATA_FILE, index=False)
    print(f"✅ Demo data saved to {DATA_FILE} ({num_employees} employees)")
    return df

# -------------------------------------------------------------------
# Model training & self-update
# -------------------------------------------------------------------
def train_or_update_models(data_file=DATA_FILE, incremental=False):
    """Train EPMS performance predictor and flight risk classifier.
       If incremental=True, use partial_fit on existing models."""
    df = pd.read_csv(data_file)
    X = df[COMPETENCIES].values
    y_perf = df['Performance_Rating'].values
    y_risk = df['Flight_Risk'].values

    # Standardise features
    scaler = StandardScaler()
    if incremental and os.path.exists(SCALER_FILE):
        with open(SCALER_FILE, 'rb') as f:
            scaler = pickle.load(f)
        X_scaled = scaler.transform(X)
    else:
        X_scaled = scaler.fit_transform(X)
        with open(SCALER_FILE, 'wb') as f:
            pickle.dump(scaler, f)

    # EPMS model: incremental linear regression
    if incremental and os.path.exists(MODEL_EPMS):
        with open(MODEL_EPMS, 'rb') as f:
            epms_model = pickle.load(f)
        epms_model.partial_fit(X_scaled, y_perf)
    else:
        epms_model = SGDRegressor(max_iter=1000, tol=1e-3, random_state=42)
        epms_model.fit(X_scaled, y_perf)
    with open(MODEL_EPMS, 'wb') as f:
        pickle.dump(epms_model, f)

    # Flight risk model: decision tree (not incremental, retrain fully)
    risk_model = DecisionTreeClassifier(max_depth=3, random_state=42)
    risk_model.fit(X_scaled, y_risk)
    with open(MODEL_RISK, 'wb') as f:
        pickle.dump(risk_model, f)

    print("🔁 Models trained/updated and saved.")

# -------------------------------------------------------------------
# Succession readiness engine
# -------------------------------------------------------------------
def succession_readiness(df, target_position):
    """Calculate readiness score for each employee for a target role.
       You can customise weights per role. Here a generic formula."""
    if df.empty:
        return pd.DataFrame()
    # Weighted sum: 40% performance, 30% competency match (average), 20% leadership, 10% tenure proxy
    df = df.copy()
    # Competency match: for simplicity, use average of all competencies
    df['Competency_Avg'] = df[COMPETENCIES].mean(axis=1)
    df['Readiness_Score'] = (
        0.4 * df['Performance_Rating'] +
        0.3 * df['Competency_Avg'] +
        0.2 * df['Leadership'] +
        0.1 * (df['Performance_Rating'] / 10)   # placeholder for tenure
    )
    return df.sort_values('Readiness_Score', ascending=False)

# -------------------------------------------------------------------
# Interactive simulator
# -------------------------------------------------------------------
def main_menu():
    print("\n" + "="*60)
    print("   🏦 VIRTUAL TALENT LAB – AI SIMULATOR   ")
    print("   EPMS · Competencies · Succession Planning")
    print("="*60)
    print("1. Load data (generate demo / import CSV)")
    print("2. View workforce summary")
    print("3. Predict performance rating for an employee")
    print("4. Find succession candidates for a key role")
    print("5. Simulate 'what-if' (change competencies → see new rating)")
    print("6. Self-update models with new performance data")
    print("7. Educational tutorial (Learn mode)")
    print("8. Exit")
    return input("Choose an option (1-8): ")

def load_data_menu():
    choice = input("Generate demo data (d) or import from CSV (i)? ").lower()
    if choice == 'd':
        n = int(input("Number of employees to generate (e.g., 50): "))
        df = generate_demo_data(n)
        if input("Train models with this data? (y/n): ").lower() == 'y':
            train_or_update_models()
        return df
    elif choice == 'i':
        path = input("Enter CSV file path: ")
        try:
            df = pd.read_csv(path)
            print(f"✅ Loaded {len(df)} records.")
            if input("Train/update models with this data? (y/n): ").lower() == 'y':
                train_or_update_models(path)
            return df
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    else:
        print("Invalid choice.")
        return None

def view_summary(df):
    if df is None or df.empty:
        print("No data loaded.")
        return
    print("\n--- Workforce Summary ---")
    print(df.describe())
    print("\nFlight risk distribution:")
    print(df['Flight_Risk'].value_counts())

def predict_rating(df):
    if not os.path.exists(MODEL_EPMS):
        print("Model not trained. Train first (option 6) or load demo data with training.")
        return
    emp_id = input("Enter Employee ID: ")
    emp = df[df['Employee_ID'] == emp_id]
    if emp.empty:
        print("Employee not found.")
        return
    with open(MODEL_EPMS, 'rb') as f:
        model = pickle.load(f)
    with open(SCALER_FILE, 'rb') as f:
        scaler = pickle.load(f)
    X = scaler.transform(emp[COMPETENCIES].values)
    pred = model.predict(X)[0]
    actual = emp['Performance_Rating'].values[0]
    print(f"Predicted rating: {pred:.1f}   |   Actual rating: {actual:.1f}")
    print("(If actual is from data, the prediction uses learned patterns.)")

def succession_planning(df):
    if df is None or df.empty:
        print("No data loaded.")
        return
    print("Key positions:", KEY_POSITIONS)
    pos = input("Enter target position (exactly as listed): ")
    if pos not in KEY_POSITIONS:
        print("Position not in predefined list, but will calculate readiness anyway.")
    # In a real bank, you'd map competencies per role. Here we use generic.
    candidates = succession_readiness(df, pos)
    print("\n🏆 Top Succession Candidates (ranked by readiness):")
    print(candidates[['Employee_ID', 'Job_Family', 'Readiness_Score']].head(5).to_string(index=False))

def simulate_whatif(df):
    if df is None or df.empty:
        print("No data loaded.")
        return
    emp_id = input("Enter Employee ID to simulate: ")
    emp = df[df['Employee_ID'] == emp_id]
    if emp.empty:
        print("Not found.")
        return
    print("Current competencies:", dict(emp[COMPETENCIES].iloc[0]))
    changes = {}
    for comp in COMPETENCIES:
        new_val = input(f"New value for {comp} (press Enter to keep {emp[comp].values[0]}): ")
        if new_val.strip():
            changes[comp] = float(new_val)
    if not changes:
        print("No changes made.")
        return
    # Update temporary copy
    emp_sim = emp.copy()
    for comp, val in changes.items():
        emp_sim[comp] = val
    # Predict using model
    if os.path.exists(MODEL_EPMS):
        with open(MODEL_EPMS, 'rb') as f:
            model = pickle.load(f)
        with open(SCALER_FILE, 'rb') as f:
            scaler = pickle.load(f)
        X = scaler.transform(emp_sim[COMPETENCIES].values)
        new_rating = model.predict(X)[0]
        print(f"Simulated performance rating after changes: {new_rating:.1f}")
    else:
        # Fallback simple weighted average
        w = np.array([0.25, 0.2, 0.2, 0.2, 0.15])
        new_rating = np.dot(emp_sim[COMPETENCIES].values[0], w)
        print(f"Simple weighted estimate (no trained model): {new_rating:.1f}")
    # Also show impact on succession readiness
    emp_sim['Performance_Rating'] = new_rating
    readiness = succession_readiness(emp_sim, 'Generic')[['Employee_ID', 'Readiness_Score']]
    print("Updated readiness score:", readiness.iloc[0]['Readiness_Score'])

def self_update():
    file = input("Enter path to new performance CSV (must have same columns): ")
    if not os.path.exists(file):
        print("File not found.")
        return
    train_or_update_models(data_file=file, incremental=True)
    print("✅ Models self-updated with new data. All predictions now reflect latest trends.")

def tutorial():
    print("\n" + "="*60)
    print("   📚 EDUCATIONAL TUTORIAL – How the AI works   ")
    print("="*60)
    print("This simulator uses a simple AI to help you understand EPMS, competencies")
    print("and succession planning without needing a real HR system.")
    print()
    print("1. EPMS PREDICTION: The model learns how competency scores influence performance")
    print("   ratings from your bank's historical data. You can then predict ratings.")
    print("2. COMPETENCY FRAMEWORK: The tool maps employee skills to job requirements.")
    print("   You can see which competencies drive success and where gaps exist.")
    print("3. SUCCESSION PLANNING: It ranks employees by 'Readiness Score' – a combination")
    print("   of performance, competency match, leadership, and tenure. The CEO can see")
    print("   who is ready to step into critical roles.")
    print("4. SELF-UPDATING: When you feed new appraisal data, the AI incrementally learns,")
    print("   so it always reflects the current workforce.")
    print("5. FOR EVERYONE: New employees can use the 'What-if' simulator to set development")
    print("   goals. Managers can identify talent gaps. The CEO sees a succession heatmap.")
    print("All data stays on your computer. No cloud. No external dependencies after setup.")
    input("\nPress Enter to return to menu.")

# -------------------------------------------------------------------
# Main program
# -------------------------------------------------------------------
def main():
    df = None
    # If demo data exists, load it silently
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        print(f"📂 Loaded existing {DATA_FILE}.")
    while True:
        choice = main_menu()
        if choice == '1':
            df = load_data_menu()
        elif choice == '2':
            view_summary(df)
        elif choice == '3':
            predict_rating(df)
        elif choice == '4':
            succession_planning(df)
        elif choice == '5':
            simulate_whatif(df)
        elif choice == '6':
            self_update()
        elif choice == '7':
            tutorial()
        elif choice == '8':
            print("Exiting Virtual Talent Lab. Goodbye!")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    # Check requirements
    try:
        import pandas, sklearn
    except ImportError:
        print("Please install required libraries: pip install pandas scikit-learn")
        exit(1)
    main()