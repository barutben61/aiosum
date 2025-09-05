import asyncio
from typing import List, Dict, Any, Optional
from app.schemas.reasoning import PlanStep
import re

class PlanningEngine:
    def __init__(self):
        self.planning_strategies = {
            "short_term": self._short_term_planning,
            "medium_term": self._medium_term_planning,
            "long_term": self._long_term_planning
        }

    async def create_plan(self, goal: str, constraints: List[str], 
                         resources: Dict[str, Any], time_horizon: str) -> List[PlanStep]:
        """Create a plan to achieve the goal"""
        
        # Use appropriate planning strategy
        strategy = self.planning_strategies.get(time_horizon, self._short_term_planning)
        steps = await strategy(goal, constraints, resources)
        
        # Add dependencies and validate plan
        steps = self._add_dependencies(steps)
        steps = self._validate_plan(steps, constraints)
        
        return steps

    async def _short_term_planning(self, goal: str, constraints: List[str], resources: Dict[str, Any]) -> List[PlanStep]:
        """Short-term planning (hours to days)"""
        
        steps = []
        
        # Analyze goal
        if "learn" in goal.lower():
            steps = [
                PlanStep(
                    step_number=1,
                    action="research",
                    description="Research the topic and gather information",
                    estimated_duration="2 hours",
                    required_resources=["internet", "time"],
                    dependencies=[],
                    success_criteria=["Found relevant resources", "Basic understanding achieved"],
                    risk_factors=["Information overload", "Outdated sources"]
                ),
                PlanStep(
                    step_number=2,
                    action="practice",
                    description="Practice and apply the learned concepts",
                    estimated_duration="4 hours",
                    required_resources=["practice materials", "time"],
                    dependencies=[1],
                    success_criteria=["Completed exercises", "Can explain concepts"],
                    risk_factors=["Lack of practice materials", "Insufficient time"]
                ),
                PlanStep(
                    step_number=3,
                    action="evaluate",
                    description="Test understanding and identify gaps",
                    estimated_duration="1 hour",
                    required_resources=["assessment tools"],
                    dependencies=[2],
                    success_criteria=["Passed assessment", "Identified areas for improvement"],
                    risk_factors=["Test anxiety", "Unrealistic expectations"]
                )
            ]
        elif "create" in goal.lower() or "build" in goal.lower():
            steps = [
                PlanStep(
                    step_number=1,
                    action="plan",
                    description="Define requirements and create detailed plan",
                    estimated_duration="1 hour",
                    required_resources=["planning tools"],
                    dependencies=[],
                    success_criteria=["Clear requirements", "Detailed timeline"],
                    risk_factors=["Unclear requirements", "Scope creep"]
                ),
                PlanStep(
                    step_number=2,
                    action="implement",
                    description="Execute the plan and build the solution",
                    estimated_duration="6 hours",
                    required_resources=["development tools", "materials"],
                    dependencies=[1],
                    success_criteria=["Working prototype", "Meets basic requirements"],
                    risk_factors=["Technical difficulties", "Resource constraints"]
                ),
                PlanStep(
                    step_number=3,
                    action="test",
                    description="Test and refine the solution",
                    estimated_duration="2 hours",
                    required_resources=["testing tools"],
                    dependencies=[2],
                    success_criteria=["Passes all tests", "Ready for use"],
                    risk_factors=["Bugs found", "Performance issues"]
                )
            ]
        else:
            # Generic planning
            steps = [
                PlanStep(
                    step_number=1,
                    action="analyze",
                    description=f"Analyze the goal: {goal}",
                    estimated_duration="30 minutes",
                    required_resources=["time"],
                    dependencies=[],
                    success_criteria=["Clear understanding of goal"],
                    risk_factors=["Misunderstanding requirements"]
                ),
                PlanStep(
                    step_number=2,
                    action="execute",
                    description="Take action towards the goal",
                    estimated_duration="2 hours",
                    required_resources=["relevant tools"],
                    dependencies=[1],
                    success_criteria=["Progress made towards goal"],
                    risk_factors=["Unexpected obstacles"]
                ),
                PlanStep(
                    step_number=3,
                    action="review",
                    description="Review progress and adjust if needed",
                    estimated_duration="15 minutes",
                    required_resources=["time"],
                    dependencies=[2],
                    success_criteria=["Goal achieved or plan adjusted"],
                    risk_factors=["Insufficient progress"]
                )
            ]
        
        return steps

    async def _medium_term_planning(self, goal: str, constraints: List[str], resources: Dict[str, Any]) -> List[PlanStep]:
        """Medium-term planning (weeks to months)"""
        
        # Break down into phases
        steps = [
            PlanStep(
                step_number=1,
                action="research_and_plan",
                description="Comprehensive research and detailed planning phase",
                estimated_duration="1 week",
                required_resources=["research tools", "planning software"],
                dependencies=[],
                success_criteria=["Detailed project plan", "Risk assessment completed"],
                risk_factors=["Incomplete research", "Changing requirements"]
            ),
            PlanStep(
                step_number=2,
                action="preparation",
                description="Gather resources and prepare for execution",
                estimated_duration="2 weeks",
                required_resources=["budget", "team", "tools"],
                dependencies=[1],
                success_criteria=["All resources secured", "Team ready"],
                risk_factors=["Resource unavailability", "Budget constraints"]
            ),
            PlanStep(
                step_number=3,
                action="execution_phase_1",
                description="First phase of goal execution",
                estimated_duration="4 weeks",
                required_resources=["team", "tools", "materials"],
                dependencies=[2],
                success_criteria=["Phase 1 milestones achieved"],
                risk_factors=["Technical challenges", "Timeline delays"]
            ),
            PlanStep(
                step_number=4,
                action="review_and_adjust",
                description="Mid-point review and plan adjustment",
                estimated_duration="1 week",
                required_resources=["evaluation tools"],
                dependencies=[3],
                success_criteria=["Progress evaluated", "Plan adjusted if needed"],
                risk_factors=["Major issues discovered"]
            ),
            PlanStep(
                step_number=5,
                action="execution_phase_2",
                description="Final execution phase",
                estimated_duration="4 weeks",
                required_resources=["team", "tools", "materials"],
                dependencies=[4],
                success_criteria=["Goal achieved", "Quality standards met"],
                risk_factors=["Last-minute issues", "Quality problems"]
            )
        ]
        
        return steps

    async def _long_term_planning(self, goal: str, constraints: List[str], resources: Dict[str, Any]) -> List[PlanStep]:
        """Long-term planning (months to years)"""
        
        steps = [
            PlanStep(
                step_number=1,
                action="vision_and_strategy",
                description="Define long-term vision and strategy",
                estimated_duration="1 month",
                required_resources=["strategic planning tools", "stakeholder input"],
                dependencies=[],
                success_criteria=["Clear vision defined", "Strategy documented"],
                risk_factors=["Unclear vision", "Stakeholder disagreement"]
            ),
            PlanStep(
                step_number=2,
                action="milestone_planning",
                description="Break down into major milestones",
                estimated_duration="2 weeks",
                required_resources=["project management tools"],
                dependencies=[1],
                success_criteria=["Milestones defined", "Timeline created"],
                risk_factors=["Unrealistic timelines", "Missing dependencies"]
            ),
            PlanStep(
                step_number=3,
                action="resource_allocation",
                description="Plan and allocate resources for the long term",
                estimated_duration="3 weeks",
                required_resources=["budget planning tools", "resource management"],
                dependencies=[2],
                success_criteria=["Resources allocated", "Budget approved"],
                risk_factors=["Budget constraints", "Resource conflicts"]
            ),
            PlanStep(
                step_number=4,
                action="execution_monitoring",
                description="Execute plan with regular monitoring and adjustments",
                estimated_duration="6-12 months",
                required_resources=["monitoring tools", "team", "budget"],
                dependencies=[3],
                success_criteria=["Regular progress towards milestones"],
                risk_factors=["Market changes", "Technology shifts", "Resource constraints"]
            ),
            PlanStep(
                step_number=5,
                action="evaluation_and_optimization",
                description="Evaluate results and optimize for future",
                estimated_duration="1 month",
                required_resources=["evaluation tools", "analytics"],
                dependencies=[4],
                success_criteria=["Goal achieved", "Lessons learned documented"],
                risk_factors=["Incomplete evaluation", "Missed opportunities"]
            )
        ]
        
        return steps

    def _add_dependencies(self, steps: List[PlanStep]) -> List[PlanStep]:
        """Add logical dependencies between steps"""
        # Dependencies are already set in the step creation
        # This method could add additional logic-based dependencies
        return steps

    def _validate_plan(self, steps: List[PlanStep], constraints: List[str]) -> List[PlanStep]:
        """Validate plan against constraints"""
        # Check constraints and adjust steps if needed
        for constraint in constraints:
            if "time" in constraint.lower():
                # Adjust time estimates
                for step in steps:
                    if "hours" in step.estimated_duration:
                        # Could reduce time estimates
                        pass
            elif "budget" in constraint.lower():
                # Adjust resource requirements
                for step in steps:
                    step.risk_factors.append("Budget constraints")
        
        return steps

    def calculate_success_probability(self, steps: List[PlanStep]) -> float:
        """Calculate overall success probability"""
        if not steps:
            return 0.0
        
        # Simple model: success probability decreases with complexity and risk
        base_probability = 0.8
        complexity_penalty = len(steps) * 0.05
        
        # Count risk factors
        total_risks = sum(len(step.risk_factors) for step in steps)
        risk_penalty = total_risks * 0.02
        
        probability = max(0.1, base_probability - complexity_penalty - risk_penalty)
        return min(1.0, probability)
