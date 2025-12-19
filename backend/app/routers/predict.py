"""
RetentionAI - Prediction Router
"""

from pathlib import Path
from typing import Optional

import pandas as pd
import joblib
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User, PredictionHistory
from ..schemas import EmployeeData, PredictionResponse
from .auth import get_current_user

router = APIRouter(prefix="/predict", tags=["Prediction"])

# Model paths
MODEL_PATH = Path(__file__).parent.parent.parent / "ml" / "model.pkl"

# Cached model
_model = None


def load_model():
    """Load the trained ML model."""
    global _model
    
    if _model is None:
        if not MODEL_PATH.exists():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="ML model not found. Please train the model first."
            )
        _model = joblib.load(MODEL_PATH)
    
    return _model


def get_risk_level(probability: float) -> str:
    """Convert probability to risk level category."""
    if probability < 0.3:
        return "Low"
    elif probability < 0.5:
        return "Medium"
    else:
        return "High"


@router.post("", response_model=PredictionResponse)
async def predict_churn(
    employee: EmployeeData,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Predict employee churn probability.
    
    This endpoint is **JWT-protected**. Include the access token in the Authorization header.
    
    Returns:
    - **churn_probability**: Probability of employee leaving (0-1)
    - **risk_level**: Low (<30%), Medium (30-50%), High (>50%)
    """
    try:
        # Load model
        model = load_model()
        
        # Prepare input data
        input_data = {
            "Age": employee.Age,
            "BusinessTravel": employee.BusinessTravel,
            "DailyRate": employee.DailyRate,
            "Department": employee.Department,
            "DistanceFromHome": employee.DistanceFromHome,
            "Education": employee.Education,
            "EducationField": employee.EducationField,
            "EnvironmentSatisfaction": employee.EnvironmentSatisfaction,
            "Gender": employee.Gender,
            "HourlyRate": employee.HourlyRate,
            "JobInvolvement": employee.JobInvolvement,
            "JobLevel": employee.JobLevel,
            "JobRole": employee.JobRole,
            "JobSatisfaction": employee.JobSatisfaction,
            "MaritalStatus": employee.MaritalStatus,
            "MonthlyIncome": employee.MonthlyIncome,
            "MonthlyRate": employee.MonthlyRate,
            "NumCompaniesWorked": employee.NumCompaniesWorked,
            "OverTime": employee.OverTime,
            "PercentSalaryHike": employee.PercentSalaryHike,
            "PerformanceRating": employee.PerformanceRating,
            "RelationshipSatisfaction": employee.RelationshipSatisfaction,
            "StockOptionLevel": employee.StockOptionLevel,
            "TotalWorkingYears": employee.TotalWorkingYears,
            "TrainingTimesLastYear": employee.TrainingTimesLastYear,
            "WorkLifeBalance": employee.WorkLifeBalance,
            "YearsAtCompany": employee.YearsAtCompany,
            "YearsInCurrentRole": employee.YearsInCurrentRole,
            "YearsSinceLastPromotion": employee.YearsSinceLastPromotion,
            "YearsWithCurrManager": employee.YearsWithCurrManager,
        }
        
        # DEBUG: Write to file
        import json
        with open("prediction_debug.log", "a") as f:
            f.write(f"\n--- PREDICTION {pd.Timestamp.now()} ---\n")
            f.write(json.dumps(input_data, indent=2, default=str))
            f.write("\n")
        
        # Create DataFrame for prediction
        df = pd.DataFrame([input_data])
        
        # Get prediction probability
        probability = model.predict_proba(df)[0, 1]
        
        with open("prediction_debug.log", "a") as f:
            f.write(f"PROBABILITY: {probability}\n")
            f.write(f"Risk Level: {get_risk_level(probability)}\n")
            f.write("------------------------------------------\n")

        risk_level = get_risk_level(probability)
        
        # Log prediction to database
        prediction_record = PredictionHistory(
            user_id=current_user.id,
            employee_id=employee.employee_id,
            probability=float(probability),
            age=employee.Age,
            department=employee.Department,
            job_role=employee.JobRole
        )
        db.add(prediction_record)
        db.commit()
        
        return PredictionResponse(
            churn_probability=round(float(probability), 4),
            risk_level=risk_level,
            employee_id=employee.employee_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prediction failed: {str(e)}"
        )


@router.get("/history")
async def get_prediction_history(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get prediction history for the current user.
    
    - **limit**: Maximum number of records to return (default: 50)
    """
    predictions = (
        db.query(PredictionHistory)
        .filter(PredictionHistory.user_id == current_user.id)
        .order_by(PredictionHistory.timestamp.desc())
        .limit(limit)
        .all()
    )
    
    return [
        {
            "id": p.id,
            "timestamp": p.timestamp.isoformat(),
            "employee_id": p.employee_id,
            "probability": p.probability,
            "risk_level": get_risk_level(p.probability),
            "age": p.age,
            "department": p.department,
            "job_role": p.job_role,
            "retention_plan": p.retention_plan
        }
        for p in predictions
    ]
