from fastapi import APIRouter, HTTPException
from app.schemas.reasoning import DecisionRequest, DecisionResponse
from app.services.reasoning_service import ReasoningService
from typing import List, Dict, Any

router = APIRouter()

@router.post("/", response_model=DecisionResponse)
async def make_decision(request: DecisionRequest):
    """Make a decision based on options and criteria"""
    
    try:
        reasoning_service = ReasoningService()
        await reasoning_service.initialize()
        
        response = await reasoning_service.process_decision_request(
            context=request.decision_context,
            options=request.options,
            criteria=request.criteria,
            weights=request.weights,
            constraints=request.constraints,
            user_preferences=request.user_preferences,
            user_id=request.user_id
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error making decision: {str(e)}")

@router.get("/methods")
async def get_decision_methods():
    """Get available decision making methods"""
    return {
        "methods": [
            {
                "name": "Weighted Scoring",
                "description": "Score options based on weighted criteria",
                "best_for": "Multiple criteria with different importance levels"
            },
            {
                "name": "Pros and Cons",
                "description": "List advantages and disadvantages",
                "best_for": "Simple binary decisions"
            },
            {
                "name": "Risk Assessment",
                "description": "Evaluate options based on risk levels",
                "best_for": "High-stakes decisions with uncertainty"
            },
            {
                "name": "Multi-Criteria Analysis",
                "description": "Systematic evaluation across multiple dimensions",
                "best_for": "Complex decisions with many factors"
            }
        ]
    }

@router.post("/compare")
async def compare_options(
    option1: str,
    option2: str,
    context: str,
    criteria: List[str] = []
):
    """Compare two options directly"""
    
    try:
        # Mock comparison
        comparison = {
            "option1": option1,
            "option2": option2,
            "comparison_matrix": {
                "cost": {"option1": "medium", "option2": "low", "winner": "option2"},
                "quality": {"option1": "high", "option2": "medium", "winner": "option1"},
                "time": {"option1": "fast", "option2": "slow", "winner": "option1"},
                "risk": {"option1": "low", "option2": "medium", "winner": "option1"}
            },
            "overall_winner": option1,
            "win_margin": "moderate",
            "key_differentiators": [
                f"{option1} offers better quality and speed",
                f"{option2} is more cost-effective"
            ],
            "recommendation": f"Choose {option1} if quality and time are priorities, {option2} if cost is the main concern"
        }
        
        return comparison
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing options: {str(e)}")
