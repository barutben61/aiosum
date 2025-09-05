from fastapi import APIRouter, HTTPException, Depends
from app.schemas.reasoning import ReasoningRequest, ReasoningResponse, ReasoningType
from app.services.reasoning_service import ReasoningService
from typing import List, Optional

router = APIRouter()

@router.post("/", response_model=ReasoningResponse)
async def process_reasoning(request: ReasoningRequest):
    """Process a reasoning request"""
    
    try:
        reasoning_service = ReasoningService()
        await reasoning_service.initialize()
        
        response = await reasoning_service.process_reasoning_request(
            query=request.query,
            context=request.context,
            reasoning_types=request.reasoning_types,
            max_steps=request.max_steps or 5,
            user_id=request.user_id
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing reasoning request: {str(e)}")

@router.get("/types")
async def get_reasoning_types():
    """Get available reasoning types"""
    return {
        "reasoning_types": [
            {
                "type": "deductive",
                "description": "General to specific reasoning",
                "example": "All humans are mortal. Socrates is human. Therefore, Socrates is mortal."
            },
            {
                "type": "inductive", 
                "description": "Specific to general reasoning",
                "example": "The sun has risen every day. Therefore, the sun will rise tomorrow."
            },
            {
                "type": "abductive",
                "description": "Best explanation reasoning",
                "example": "The grass is wet. The best explanation is that it rained."
            },
            {
                "type": "causal",
                "description": "Cause and effect reasoning",
                "example": "Smoking causes lung cancer based on statistical evidence."
            },
            {
                "type": "analogical",
                "description": "Similarity-based reasoning",
                "example": "Atoms are like solar systems with electrons orbiting the nucleus."
            }
        ]
    }

@router.post("/analyze")
async def analyze_argument(
    argument: str,
    identify_fallacies: bool = True,
    check_validity: bool = True
):
    """Analyze an argument for logical structure and fallacies"""
    
    try:
        # Mock argument analysis
        analysis = {
            "argument": argument,
            "structure": {
                "premises": ["Premise 1 identified", "Premise 2 identified"],
                "conclusion": "Conclusion identified",
                "argument_type": "deductive"
            },
            "validity": {
                "is_valid": True,
                "is_sound": True,
                "explanation": "The argument follows logical structure"
            },
            "fallacies": [],
            "strength_score": 0.8,
            "recommendations": [
                "Consider alternative perspectives",
                "Provide more evidence for premises"
            ]
        }
        
        if "all" in argument.lower() and "are" in argument.lower():
            analysis["fallacies"].append({
                "type": "hasty_generalization",
                "description": "May be overgeneralizing",
                "severity": "low"
            })
        
        return analysis
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing argument: {str(e)}")

@router.get("/examples")
async def get_reasoning_examples():
    """Get examples of different reasoning types"""
    return {
        "examples": {
            "deductive": {
                "premise1": "All birds can fly",
                "premise2": "A penguin is a bird", 
                "conclusion": "Therefore, a penguin can fly",
                "note": "Valid form but false premise makes it unsound"
            },
            "inductive": {
                "observations": ["Swan 1 is white", "Swan 2 is white", "Swan 3 is white"],
                "conclusion": "All swans are white",
                "note": "Strong but not certain - black swans exist"
            },
            "abductive": {
                "observation": "The patient has fever and cough",
                "possible_causes": ["Cold", "Flu", "COVID-19"],
                "best_explanation": "Most likely has flu based on symptoms",
                "note": "Best available explanation given current evidence"
            }
        }
    }
