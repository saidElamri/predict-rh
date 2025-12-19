"""
RetentionAI - Pydantic Schemas
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ==================== Authentication ====================

class UserCreate(BaseModel):
    """Schema for user registration."""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=100)


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    username: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    """Schema for JWT token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schema for token payload data."""
    username: Optional[str] = None


# ==================== Prediction ====================

class EmployeeData(BaseModel):
    """Schema for employee input data."""
    Age: int = Field(..., ge=18, le=70)
    BusinessTravel: str = Field(..., description="Travel_Rarely, Travel_Frequently, Non-Travel")
    DailyRate: int = Field(..., ge=100, le=2000)
    Department: str = Field(..., description="Sales, Research & Development, Human Resources")
    DistanceFromHome: int = Field(..., ge=1, le=30)
    Education: int = Field(..., ge=1, le=5)
    EducationField: str
    EnvironmentSatisfaction: int = Field(..., ge=1, le=4)
    Gender: str = Field(..., description="Male or Female")
    HourlyRate: int = Field(..., ge=30, le=100)
    JobInvolvement: int = Field(..., ge=1, le=4)
    JobLevel: int = Field(..., ge=1, le=5)
    JobRole: str
    JobSatisfaction: int = Field(..., ge=1, le=4)
    MaritalStatus: str = Field(..., description="Single, Married, Divorced")
    MonthlyIncome: int = Field(..., ge=1000, le=25000)
    MonthlyRate: int = Field(..., ge=2000, le=30000)
    NumCompaniesWorked: int = Field(..., ge=0, le=10)
    OverTime: str = Field(..., description="Yes or No")
    PercentSalaryHike: int = Field(..., ge=10, le=30)
    PerformanceRating: int = Field(..., ge=1, le=4)
    RelationshipSatisfaction: int = Field(..., ge=1, le=4)
    StockOptionLevel: int = Field(..., ge=0, le=3)
    TotalWorkingYears: int = Field(..., ge=0, le=45)
    TrainingTimesLastYear: int = Field(..., ge=0, le=10)
    WorkLifeBalance: int = Field(..., ge=1, le=4)
    YearsAtCompany: int = Field(..., ge=0, le=45)
    YearsInCurrentRole: int = Field(..., ge=0, le=20)
    YearsSinceLastPromotion: int = Field(..., ge=0, le=20)
    YearsWithCurrManager: int = Field(..., ge=0, le=20)
    
    # Optional employee identifier
    employee_id: Optional[str] = None


class PredictionResponse(BaseModel):
    """Schema for prediction response."""
    churn_probability: float = Field(..., ge=0.0, le=1.0)
    risk_level: str = Field(..., description="Low, Medium, or High")
    employee_id: Optional[str] = None


# ==================== Retention Plan ====================

class RetentionPlanRequest(BaseModel):
    """Schema for retention plan generation request."""
    Age: int
    Department: str
    JobRole: str
    JobSatisfaction: int = Field(..., ge=1, le=4)
    PerformanceRating: int = Field(..., ge=1, le=4)
    churn_probability: float = Field(..., ge=0.0, le=1.0)
    
    # Optional additional context
    EnvironmentSatisfaction: Optional[int] = None
    WorkLifeBalance: Optional[int] = None
    MonthlyIncome: Optional[int] = None
    YearsAtCompany: Optional[int] = None


class RetentionPlanResponse(BaseModel):
    """Schema for retention plan response."""
    retention_plan: List[str] = Field(..., min_length=3, max_length=5)
    generated_at: datetime = Field(default_factory=datetime.utcnow)


# ==================== History ====================

class PredictionHistoryResponse(BaseModel):
    """Schema for prediction history response."""
    id: int
    timestamp: datetime
    employee_id: Optional[str]
    probability: float
    age: Optional[int]
    department: Optional[str]
    job_role: Optional[str]
    retention_plan: Optional[str]
    
    class Config:
        from_attributes = True
