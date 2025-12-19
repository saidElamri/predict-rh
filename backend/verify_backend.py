import requests
import sys

BASE_URL = "http://127.0.0.1:8000"

def log(msg, success=True):
    icon = "✅" if success else "❌"
    print(f"{icon} {msg}")

def verify():
    # 1. Health Check
    try:
        r = requests.get(f"{BASE_URL}/health")
        if r.status_code == 200:
            log("Health check passed")
        else:
            log(f"Health check failed: {r.status_code}", False)
            return False
    except Exception as e:
        log(f"Server unreachable: {e}", False)
        return False

    # 2. Register
    username = "verify_user_01"
    password = "password123"
    auth_data = {"username": username, "password": password}
    
    r = requests.post(f"{BASE_URL}/auth/register", json=auth_data)
    if r.status_code in [200, 201, 400]: # 201 created, 400 exists
        log("Registration passed (or user exists)")
    else:
        log(f"Registration failed: {r.text}", False)
        return False

    # 3. Login
    r = requests.post(f"{BASE_URL}/auth/login", data=auth_data)
    if r.status_code == 200:
        token = r.json()["access_token"]
        log("Login passed (Token received)")
    else:
        log(f"Login failed: {r.text}", False)
        return False

    # 4. Predict
    headers = {"Authorization": f"Bearer {token}"}
    employee_data = {
        "Age": 30,
        "BusinessTravel": "Travel_Rarely",
        "DailyRate": 800,
        "Department": "Sales",
        "DistanceFromHome": 5,
        "Education": 3,
        "EducationField": "Marketing",
        "EnvironmentSatisfaction": 3,
        "Gender": "Male",
        "HourlyRate": 60,
        "JobInvolvement": 3,
        "JobLevel": 2,
        "JobRole": "Sales Executive",
        "JobSatisfaction": 3,
        "MaritalStatus": "Single",
        "MonthlyIncome": 5000,
        "MonthlyRate": 10000,
        "NumCompaniesWorked": 1,
        "OverTime": "No",
        "PercentSalaryHike": 12,
        "PerformanceRating": 3,
        "RelationshipSatisfaction": 3,
        "StockOptionLevel": 0,
        "TotalWorkingYears": 8,
        "TrainingTimesLastYear": 2,
        "WorkLifeBalance": 3,
        "YearsAtCompany": 5,
        "YearsInCurrentRole": 2,
        "YearsSinceLastPromotion": 1,
        "YearsWithCurrManager": 2,
        "employee_id": "EMP-001"
    }

    r = requests.post(f"{BASE_URL}/predict", json=employee_data, headers=headers)
    if r.status_code == 200:
        res = r.json()
        log(f"Prediction passed: Risk={res['risk_level']}, Prob={res['churn_probability']}")
    else:
        log(f"Prediction failed: {r.text}", False)
        return False

    return True

if __name__ == "__main__":
    success = verify()
    sys.exit(0 if success else 1)
