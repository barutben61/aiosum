from fastapi import APIRouter, HTTPException
from app.schemas.reasoning import PlanningRequest, PlanningResponse
from app.services.reasoning_service import ReasoningService
from typing import List, Dict, Any, Optional

router = APIRouter()

@router.post("/", response_model=PlanningResponse)
async def create_plan(request: PlanningRequest):
    """Create a plan to achieve a goal"""
    
    try:
        reasoning_service = ReasoningService()
        await reasoning_service.initialize()
        
        response = await reasoning_service.process_planning_request(
            goal=request.goal,
            constraints=request.constraints,
            resources=request.resources,
            time_horizon=request.time_horizon,
            user_id=request.user_id
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating plan: {str(e)}")

@router.get("/templates")
async def get_planning_templates():
    """Get planning templates for common goals"""
    return {
        "templates": {
            "learning": {
                "goal_pattern": "Learn [subject/skill]",
                "typical_steps": ["Research", "Study", "Practice", "Test", "Apply"],
                "time_horizon": "short_term",
                "resources": ["time", "learning materials", "practice environment"]
            },
            "project": {
                "goal_pattern": "Complete [project name]",
                "typical_steps": ["Plan", "Design", "Implement", "Test", "Deploy"],
                "time_horizon": "medium_term", 
                "resources": ["team", "tools", "budget", "timeline"]
            },
            "career": {
                "goal_pattern": "Achieve [career objective]",
                "typical_steps": ["Assess current state", "Identify gaps", "Develop skills", "Network", "Apply"],
                "time_horizon": "long_term",
                "resources": ["education", "experience", "network", "certifications"]
            }
        }
    }

@router.post("/optimize")
async def optimize_plan(
    goal: str,
    current_plan: List[Dict[str, Any]],
    optimization_criteria: str = "time"
):
    """Optimize an existing plan"""
    
    try:
        # Mock plan optimization
        optimization_suggestions = []
        
        if optimization_criteria == "time":
            optimization_suggestions = [
                "Parallelize steps 2 and 3",
                "Reduce research time in step 1",
                "Combine testing phases"
            ]
        elif optimization_criteria == "cost":
            optimization_suggestions = [
                "Use free alternatives for tools",
                "Leverage existing resources",
                "Reduce scope of non-essential features"
            ]
        elif optimization_criteria == "quality":
            optimization_suggestions = [
                "Add additional review steps",
                "Increase testing coverage",
                "Include expert consultation"
            ]
        
        return {
            "original_plan_steps": len(current_plan),
            "optimization_criteria": optimization_criteria,
            "suggestions": optimization_suggestions,
            "estimated_improvement": "20-30% better performance",
            "trade_offs": [
                "May increase complexity",
                "Requires additional coordination"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error optimizing plan: {str(e)}")
