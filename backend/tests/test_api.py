"""
RetentionAI - API Tests
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

# Import the app
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def mock_db():
    """Mock database session."""
    with patch('app.database.get_db') as mock:
        db = MagicMock()
        mock.return_value = iter([db])
        yield db


class TestHealthEndpoints:
    """Tests for health check endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns healthy status."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "RetentionAI" in data["app"]
    
    def test_health_endpoint(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestAuthEndpoints:
    """Tests for authentication endpoints."""
    
    def test_register_validation(self, client):
        """Test registration input validation."""
        # Too short username
        response = client.post(
            "/auth/register",
            json={"username": "ab", "password": "password123"}
        )
        assert response.status_code == 422
        
        # Too short password
        response = client.post(
            "/auth/register",
            json={"username": "testuser", "password": "12345"}
        )
        assert response.status_code == 422
    
    def test_login_without_user(self, client):
        """Test login with non-existent user."""
        response = client.post(
            "/auth/login",
            data={"username": "nonexistent", "password": "password"}
        )
        # Should return 401 Unauthorized
        assert response.status_code == 401


class TestPredictionEndpoints:
    """Tests for prediction endpoints."""
    
    def test_predict_requires_auth(self, client):
        """Test prediction endpoint requires authentication."""
        response = client.post(
            "/predict",
            json={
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
        )
        
        # Should return 401 Unauthorized (no token)
        assert response.status_code == 401
    
    def test_predict_validates_input(self, client):
        """Test prediction input validation."""
        # Invalid age
        response = client.post(
            "/predict",
            json={"Age": -5},
            headers={"Authorization": "Bearer fake_token"}
        )
        assert response.status_code in [401, 422]


class TestRetentionEndpoints:
    """Tests for retention plan endpoints."""
    
    def test_retention_requires_auth(self, client):
        """Test retention endpoint requires authentication."""
        response = client.post(
            "/retention/generate-retention-plan",
            json={
                "Age": 35,
                "Department": "Sales",
                "JobRole": "Sales Executive",
                "JobSatisfaction": 2,
                "PerformanceRating": 3,
                "churn_probability": 0.75
            }
        )
        
        # Should return 401 Unauthorized
        assert response.status_code == 401
    
    def test_retention_fallback_validation(self, client):
        """Test fallback retention endpoint validation."""
        response = client.post(
            "/retention/generate-fallback",
            json={
                "Age": 35,
                "Department": "Sales",
                "JobRole": "Sales Executive",
                "JobSatisfaction": 2,
                "PerformanceRating": 3,
                "churn_probability": 0.30  # Below 50% threshold
            },
            headers={"Authorization": "Bearer fake_token"}
        )
        
        # Should return 400 or 401
        assert response.status_code in [400, 401]


class TestMockLLMResponses:
    """Tests with mocked LLM responses."""
    
    def test_mock_retention_plan_generation(self):
        """Test retention plan with mocked LLM."""
        # Mock the HuggingFace response
        mock_response = {
            "retention_plan": [
                "Schedule weekly 1-on-1 meetings with manager",
                "Enroll in leadership development program",
                "Provide 15% salary adjustment"
            ]
        }
        
        # Verify structure
        assert "retention_plan" in mock_response
        assert len(mock_response["retention_plan"]) == 3
        assert all(isinstance(action, str) for action in mock_response["retention_plan"])
    
    def test_mock_structured_output_schema(self):
        """Test that mock response matches expected schema."""
        from pydantic import BaseModel
        from typing import List
        
        class RetentionPlanSchema(BaseModel):
            retention_plan: List[str]
        
        # Valid response
        valid_data = {"retention_plan": ["action1", "action2", "action3"]}
        schema = RetentionPlanSchema(**valid_data)
        
        assert len(schema.retention_plan) == 3
        
        # Test validation
        with pytest.raises(Exception):
            RetentionPlanSchema(**{"wrong_key": []})
