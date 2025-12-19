"""
RetentionAI - SQLAlchemy Models
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    """User model for authentication."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    predictions = relationship("PredictionHistory", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"


class PredictionHistory(Base):
    """Prediction history model for logging predictions."""
    
    __tablename__ = "predictions_history"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    employee_id = Column(String(50), nullable=True)  # Optional employee identifier
    probability = Column(Float, nullable=False)
    
    # Employee features (stored for reference)
    age = Column(Integer, nullable=True)
    department = Column(String(100), nullable=True)
    job_role = Column(String(100), nullable=True)
    
    # Retention plan (if generated)
    retention_plan = Column(String(2000), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="predictions")
    
    def __repr__(self):
        return f"<PredictionHistory(id={self.id}, probability={self.probability})>"
