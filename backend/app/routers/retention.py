"""
RetentionAI - Retention Plan Router
Uses Hugging Face Inference API for structured JSON output
"""

import json
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from huggingface_hub import InferenceClient
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..models import User, PredictionHistory
from ..schemas import RetentionPlanRequest, RetentionPlanResponse
from .auth import get_current_user

router = APIRouter(prefix="/retention", tags=["Retention Plans"])


class RetentionPlanSchema(BaseModel):
    """Pydantic schema for LLM structured output."""
    retention_plan: list[str]


def get_satisfaction_label(score: int) -> str:
    """Convert satisfaction score to label."""
    labels = {1: "Low", 2: "Medium", 3: "High", 4: "Very High"}
    return labels.get(score, "Unknown")


def get_performance_label(score: int) -> str:
    """Convert performance rating to label."""
    labels = {1: "Low", 2: "Good", 3: "Excellent", 4: "Outstanding"}
    return labels.get(score, "Unknown")


def build_prompt(request: RetentionPlanRequest) -> str:
    """Build the prompt for the LLM."""
    satisfaction_label = get_satisfaction_label(request.JobSatisfaction)
    performance_label = get_performance_label(request.PerformanceRating)
    
    additional_context = []
    if request.EnvironmentSatisfaction:
        additional_context.append(f"- Environment Satisfaction: {get_satisfaction_label(request.EnvironmentSatisfaction)}")
    if request.WorkLifeBalance:
        additional_context.append(f"- Work-Life Balance: {get_satisfaction_label(request.WorkLifeBalance)}")
    if request.MonthlyIncome:
        additional_context.append(f"- Monthly Income: ${request.MonthlyIncome:,}")
    if request.YearsAtCompany:
        additional_context.append(f"- Years at Company: {request.YearsAtCompany}")
    
    additional_str = "\n".join(additional_context) if additional_context else "No additional data"
    
    prompt = f"""Act as an expert HR consultant specializing in employee retention.

Employee Information:
- Age: {request.Age}
- Department: {request.Department}
- Job Role: {request.JobRole}
- Job Satisfaction Level: {satisfaction_label} ({request.JobSatisfaction}/4)
- Performance Rating: {performance_label} ({request.PerformanceRating}/4)
- Churn Probability: {request.churn_probability:.1%} (HIGH RISK)

Additional Context:
{additional_str}

Task:
This employee has a HIGH churn probability of {request.churn_probability:.1%}. Generate exactly 3 concrete, personalized, and actionable retention actions that HR should implement immediately.

Each action should be:
1. Specific to this employee's profile
2. Implementable within 30 days
3. Measurable in impact

Return ONLY valid JSON in this exact format:
{{"retention_plan": ["action1", "action2", "action3"]}}"""

    return prompt


@router.post("/generate-retention-plan", response_model=RetentionPlanResponse)
async def generate_retention_plan(
    request: RetentionPlanRequest,
    prediction_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Generate a personalized retention plan using Generative AI.
    
    This endpoint is **JWT-protected** and only generates plans for employees
    with churn probability > 50%.
    
    Uses Hugging Face Inference API with structured JSON output.
    """
    # Business rule: Only generate for high-risk employees
    if request.churn_probability <= 0.5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Retention plans are only generated for employees with churn probability > 50%"
        )
    
    # Check HF token
    if not settings.HF_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Hugging Face API token not configured. Please set HF_TOKEN environment variable."
        )
    
    try:
        # Initialize HuggingFace client
        client = InferenceClient(
            provider=settings.HF_PROVIDER,
            api_key=settings.HF_TOKEN,
        )
        
        # Build prompt
        prompt = build_prompt(request)
        
        # Define response format for structured output
        response_format = {
            "type": "json_schema",
            "json_schema": {
                "name": "RetentionPlan",
                "schema": RetentionPlanSchema.model_json_schema(),
                "strict": True,
            },
        }
        
        # Generate response
        messages = [
            {
                "role": "system",
                "content": "You are an expert HR consultant. Always respond with valid JSON containing exactly 3 retention actions."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        response = client.chat_completion(
            messages=messages,
            response_format=response_format,
            model=settings.HF_MODEL,
            max_tokens=500,
        )
        
        # Parse response
        content = response.choices[0].message.content
        parsed = json.loads(content)
        
        # Validate response
        if "retention_plan" not in parsed:
            raise ValueError("Invalid response format: missing 'retention_plan' key")
        
        retention_actions = parsed["retention_plan"]
        
        if not isinstance(retention_actions, list) or len(retention_actions) < 3:
            raise ValueError("Invalid response: expected at least 3 retention actions")
        
        # Take first 3 actions
        retention_actions = retention_actions[:3]
        
        # Update prediction record if provided
        if prediction_id:
            prediction = db.query(PredictionHistory).filter(
                PredictionHistory.id == prediction_id,
                PredictionHistory.user_id == current_user.id
            ).first()
            
            if prediction:
                prediction.retention_plan = json.dumps(retention_actions)
                db.commit()
        
        return RetentionPlanResponse(
            retention_plan=retention_actions,
            generated_at=datetime.utcnow()
        )
        
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse LLM response as JSON: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate retention plan: {str(e)}"
        )


@router.post("/generate-fallback", response_model=RetentionPlanResponse)
async def generate_retention_plan_fallback(
    request: RetentionPlanRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Fallback retention plan generator (rule-based, no LLM).
    
    Use this endpoint if the LLM-based generation fails or is unavailable.
    """
    if request.churn_probability <= 0.5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Retention plans are only generated for employees with churn probability > 50%"
        )
    
    # Rule-based retention actions
    actions = []
    
    # Satisfaction-based actions
    if request.JobSatisfaction <= 2:
        actions.append(
            f"Schedule a one-on-one meeting with {request.JobRole} to understand "
            f"specific job dissatisfaction factors and create an improvement plan"
        )
    
    # Environment-based actions
    if request.EnvironmentSatisfaction and request.EnvironmentSatisfaction <= 2:
        actions.append(
            f"Evaluate and improve {request.Department} work environment based on "
            f"employee feedback, including workspace, tools, and team dynamics"
        )
    
    # Work-life balance actions
    if request.WorkLifeBalance and request.WorkLifeBalance <= 2:
        actions.append(
            "Implement flexible work arrangements including remote work options "
            "and flexible hours to improve work-life balance"
        )
    
    # Performance-based actions
    if request.PerformanceRating >= 3:
        actions.append(
            f"Create a career development path for this high-performing {request.JobRole} "
            f"including promotion timeline and skill development opportunities"
        )
    
    # Compensation review
    if request.MonthlyIncome and request.MonthlyIncome < 5000:
        actions.append(
            "Conduct a market compensation analysis and consider salary adjustment "
            "or additional benefits to ensure competitive total rewards"
        )
    
    # Tenure-based actions
    if request.YearsAtCompany and request.YearsAtCompany >= 5:
        actions.append(
            "Recognize long-term contribution with a retention bonus or sabbatical "
            "program, and discuss new challenging projects or role rotation"
        )
    
    # Default actions if not enough specific ones
    default_actions = [
        f"Assign a senior mentor within {request.Department} to provide guidance and support",
        f"Enroll in professional development training relevant to {request.JobRole} advancement",
        "Increase recognition through monthly achievements acknowledgment and team appreciation"
    ]
    
    # Ensure we have exactly 3 actions
    while len(actions) < 3:
        for action in default_actions:
            if action not in actions and len(actions) < 3:
                actions.append(action)
                break
    
    return RetentionPlanResponse(
        retention_plan=actions[:3],
        generated_at=datetime.utcnow()
    )
