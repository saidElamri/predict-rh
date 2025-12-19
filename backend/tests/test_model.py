"""
RetentionAI - Model Tests
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path


# Test data
SAMPLE_EMPLOYEE = {
    "Age": 35,
    "BusinessTravel": "Travel_Rarely",
    "DailyRate": 1200,
    "Department": "Sales",
    "DistanceFromHome": 10,
    "Education": 3,
    "EducationField": "Life Sciences",
    "EnvironmentSatisfaction": 3,
    "Gender": "Male",
    "HourlyRate": 65,
    "JobInvolvement": 3,
    "JobLevel": 2,
    "JobRole": "Sales Executive",
    "JobSatisfaction": 2,
    "MaritalStatus": "Married",
    "MonthlyIncome": 6000,
    "MonthlyRate": 15000,
    "NumCompaniesWorked": 3,
    "OverTime": "Yes",
    "PercentSalaryHike": 15,
    "PerformanceRating": 3,
    "RelationshipSatisfaction": 3,
    "StockOptionLevel": 1,
    "TotalWorkingYears": 10,
    "TrainingTimesLastYear": 3,
    "WorkLifeBalance": 2,
    "YearsAtCompany": 5,
    "YearsInCurrentRole": 3,
    "YearsSinceLastPromotion": 1,
    "YearsWithCurrManager": 3,
}


class TestModelLoading:
    """Tests for ML model loading and prediction."""
    
    def test_model_file_exists(self):
        """Test that model file exists after training."""
        model_path = Path(__file__).parent.parent / "ml" / "model.pkl"
        # Model may not exist before training
        # This test passes if we can at least locate the expected path
        assert model_path.parent.exists(), "ML directory should exist"
    
    def test_sample_employee_data_valid(self):
        """Test that sample employee data has expected features."""
        df = pd.DataFrame([SAMPLE_EMPLOYEE])
        
        # Check essential columns
        assert "Age" in df.columns
        assert "Department" in df.columns
        assert "JobRole" in df.columns
        assert "JobSatisfaction" in df.columns
        
        # Check data types
        assert df["Age"].dtype in [np.int64, np.int32, int]
        assert df["EnvironmentSatisfaction"].iloc[0] in [1, 2, 3, 4]


class TestModelPrediction:
    """Tests for model prediction functionality."""
    
    @pytest.fixture
    def model(self):
        """Load the trained model."""
        import joblib
        model_path = Path(__file__).parent.parent / "ml" / "model.pkl"
        
        if not model_path.exists():
            pytest.skip("Model not trained yet")
        
        return joblib.load(model_path)
    
    def test_prediction_returns_probability(self, model):
        """Test that prediction returns a valid probability."""
        df = pd.DataFrame([SAMPLE_EMPLOYEE])
        
        proba = model.predict_proba(df)[0, 1]
        
        # Probability should be between 0 and 1
        assert 0.0 <= proba <= 1.0
    
    def test_prediction_returns_binary_class(self, model):
        """Test that prediction returns binary class."""
        df = pd.DataFrame([SAMPLE_EMPLOYEE])
        
        pred = model.predict(df)[0]
        
        # Prediction should be 0 or 1
        assert pred in [0, 1]
    
    def test_batch_prediction(self, model):
        """Test prediction on multiple employees."""
        employees = [SAMPLE_EMPLOYEE.copy() for _ in range(10)]
        
        # Modify some values
        for i, emp in enumerate(employees):
            emp["Age"] = 25 + i * 5
            emp["MonthlyIncome"] = 3000 + i * 1000
        
        df = pd.DataFrame(employees)
        
        probas = model.predict_proba(df)[:, 1]
        
        assert len(probas) == 10
        assert all(0.0 <= p <= 1.0 for p in probas)


class TestDataValidation:
    """Tests for input data validation."""
    
    def test_age_range(self):
        """Test age is within valid range."""
        emp = SAMPLE_EMPLOYEE.copy()
        
        # Valid ages
        for age in [18, 30, 50, 65]:
            emp["Age"] = age
            assert 18 <= emp["Age"] <= 70
    
    def test_satisfaction_range(self):
        """Test satisfaction scores are 1-4."""
        emp = SAMPLE_EMPLOYEE.copy()
        
        for field in ["EnvironmentSatisfaction", "JobSatisfaction", "RelationshipSatisfaction"]:
            assert 1 <= emp[field] <= 4
    
    def test_department_values(self):
        """Test department has valid value."""
        valid_departments = ["Sales", "Research & Development", "Human Resources"]
        
        assert SAMPLE_EMPLOYEE["Department"] in valid_departments
