import asyncio
import time
from typing import List, Dict, Any, Optional
from app.reasoning.reasoning_engine import ReasoningEngine
from app.reasoning.planning_engine import PlanningEngine
from app.reasoning.decision_engine import DecisionEngine
from app.schemas.reasoning import (
    ReasoningType, ReasoningResponse, ConfidenceLevel,
    PlanningResponse, DecisionResponse
)

class ReasoningService:
    def __init__(self):
        self.reasoning_engine = ReasoningEngine()
        self.planning_engine = PlanningEngine()
        self.decision_engine = DecisionEngine()
        self.knowledge_base = {}

    async def initialize(self):
        """Initialize reasoning service"""
        try:
            print("Initializing reasoning engines...")
            
            # Load knowledge base
            await self._load_knowledge_base()
            
            print("Reasoning service initialized successfully")
        except Exception as e:
            print(f"Warning: Could not fully initialize reasoning service: {e}")

    async def process_reasoning_request(self, query: str, context: Dict[str, Any],
                                      reasoning_types: Optional[List[ReasoningType]] = None,
                                      max_steps: int = 5, user_id: Optional[int] = None) -> ReasoningResponse:
        """Process a reasoning request"""
        start_time = time.time()
        
        # Default reasoning types if not specified
        if not reasoning_types:
            reasoning_types = [ReasoningType.DEDUCTIVE, ReasoningType.INDUCTIVE]
        
        # Add user context if available
        if user_id:
            user_context = await self._get_user_context(user_id)
            context.update(user_context)
        
        # Perform reasoning
        conclusion, reasoning_steps, confidence = await self.reasoning_engine.reason(
            query, context, reasoning_types, max_steps
        )
        
        # Generate alternative conclusions
        alternative_conclusions = await self._generate_alternatives(query, context, reasoning_steps)
        
        # Collect evidence sources
        evidence_sources = []
        for step in reasoning_steps:
            evidence_sources.extend(step.evidence)
        
        processing_time = time.time() - start_time
        confidence_level = self.reasoning_engine.get_confidence_level(confidence)
        
        return ReasoningResponse(
            query=query,
            conclusion=conclusion,
            confidence=confidence,
            confidence_level=confidence_level,
            reasoning_steps=reasoning_steps,
            evidence_sources=list(set(evidence_sources)),
            alternative_conclusions=alternative_conclusions,
            processing_time=processing_time,
            model_used="EyayOS Reasoning Engine v1.0"
        )

    async def process_planning_request(self, goal: str, constraints: List[str],
                                     resources: Dict[str, Any], time_horizon: str,
                                     user_id: Optional[int] = None) -> PlanningResponse:
        """Process a planning request"""
        start_time = time.time()
        
        # Create plan
        plan_steps = await self.planning_engine.create_plan(
            goal, constraints, resources, time_horizon
        )
        
        # Calculate success probability
        success_probability = self.planning_engine.calculate_success_probability(plan_steps)
        
        # Estimate total time
        total_time = self._estimate_total_time(plan_steps)
        
        # Risk assessment
        risk_assessment = await self._assess_plan_risks(plan_steps, constraints)
        
        # Generate alternative plans
        alternative_plans = await self._generate_alternative_plans(goal, constraints)
        
        processing_time = time.time() - start_time
        
        return PlanningResponse(
            goal=goal,
            plan_steps=plan_steps,
            total_estimated_time=total_time,
            success_probability=success_probability,
            risk_assessment=risk_assessment,
            alternative_plans=alternative_plans,
            processing_time=processing_time
        )

    async def process_decision_request(self, context: str, options: List[str],
                                     criteria: List[str], weights: Dict[str, float],
                                     constraints: List[str], user_preferences: Dict[str, Any],
                                     user_id: Optional[int] = None) -> DecisionResponse:
        """Process a decision making request"""
        start_time = time.time()
        
        # Make decision
        recommended_option, all_options, rationale = await self.decision_engine.make_decision(
            context, options, criteria, weights, constraints
        )
        
        # Calculate confidence
        recommendation_confidence = self.decision_engine.calculate_decision_confidence(all_options)
        
        # Risk analysis
        risk_analysis = await self._analyze_decision_risks(all_options, constraints)
        
        processing_time = time.time() - start_time
        
        return DecisionResponse(
            context=context,
            recommended_option=recommended_option,
            recommendation_confidence=recommendation_confidence,
            all_options=all_options,
            decision_rationale=rationale,
            risk_analysis=risk_analysis,
            processing_time=processing_time
        )

    async def _load_knowledge_base(self):
        """Load knowledge base"""
        # Mock knowledge base
        self.knowledge_base = {
            "facts": [
                "Water boils at 100°C at sea level",
                "The Earth orbits the Sun",
                "Programming requires logical thinking"
            ],
            "rules": [
                "If A implies B, and A is true, then B is true",
                "Correlation does not imply causation",
                "The simplest explanation is often correct"
            ],
            "patterns": [
                "Cause and effect relationships",
                "Analogical reasoning patterns",
                "Inductive generalization patterns"
            ]
        }

    async def _get_user_context(self, user_id: int) -> Dict[str, Any]:
        """Get user-specific context"""
        # This would typically fetch from memory service
        return {
            "user_id": user_id,
            "preferences": {},
            "history": [],
            "expertise_areas": []
        }

    async def _generate_alternatives(self, query: str, context: Dict[str, Any],
                                   reasoning_steps: List) -> List[str]:
        """Generate alternative conclusions"""
        alternatives = [
            "Alternative perspective considering different assumptions",
            "Conclusion based on incomplete information",
            "Conservative interpretation of the evidence"
        ]
        return alternatives[:2]  # Limit to 2 alternatives

    def _estimate_total_time(self, plan_steps: List) -> str:
        """Estimate total time for plan execution"""
        total_hours = 0
        total_days = 0
        total_weeks = 0
        total_months = 0
        
        for step in plan_steps:
            duration = step.estimated_duration.lower()
            if "hour" in duration:
                hours = int(''.join(filter(str.isdigit, duration)) or "1")
                total_hours += hours
            elif "day" in duration:
                days = int(''.join(filter(str.isdigit, duration)) or "1")
                total_days += days
            elif "week" in duration:
                weeks = int(''.join(filter(str.isdigit, duration)) or "1")
                total_weeks += weeks
            elif "month" in duration:
                months = int(''.join(filter(str.isdigit, duration)) or "1")
                total_months += months
        
        # Convert to most appropriate unit
        if total_months > 0:
            return f"{total_months} months"
        elif total_weeks > 0:
            return f"{total_weeks} weeks"
        elif total_days > 0:
            return f"{total_days} days"
        else:
            return f"{total_hours} hours"

    async def _assess_plan_risks(self, plan_steps: List, constraints: List[str]) -> Dict[str, Any]:
        """Assess risks in the plan"""
        risk_factors = []
        mitigation_strategies = []
        
        # Collect all risk factors
        for step in plan_steps:
            risk_factors.extend(step.risk_factors)
        
        # Analyze constraint-related risks
        for constraint in constraints:
            if "budget" in constraint.lower():
                risk_factors.append("Budget overrun")
                mitigation_strategies.append("Regular budget monitoring")
            elif "time" in constraint.lower():
                risk_factors.append("Schedule delays")
                mitigation_strategies.append("Buffer time allocation")
        
        # Calculate overall risk level
        risk_count = len(set(risk_factors))
        if risk_count >= 5:
            overall_risk = "high"
        elif risk_count >= 3:
            overall_risk = "medium"
        else:
            overall_risk = "low"
        
        return {
            "overall_risk_level": overall_risk,
            "identified_risks": list(set(risk_factors)),
            "mitigation_strategies": mitigation_strategies,
            "risk_score": min(1.0, risk_count * 0.1)
        }

    async def _generate_alternative_plans(self, goal: str, constraints: List[str]) -> List[str]:
        """Generate alternative plan approaches"""
        alternatives = []
        
        if "learn" in goal.lower():
            alternatives = [
                "Self-paced online learning approach",
                "Structured course with deadlines",
                "Mentorship-based learning"
            ]
        elif "create" in goal.lower() or "build" in goal.lower():
            alternatives = [
                "Agile iterative development",
                "Waterfall sequential approach",
                "Prototype-first development"
            ]
        else:
            alternatives = [
                "Conservative step-by-step approach",
                "Aggressive fast-track approach",
                "Hybrid balanced approach"
            ]
        
        return alternatives[:3]

    async def _analyze_decision_risks(self, options: List, constraints: List[str]) -> Dict[str, Any]:
        """Analyze risks in decision options"""
        risk_analysis = {
            "overall_risk_level": "medium",
            "risk_factors": [],
            "risk_mitigation": [],
            "uncertainty_areas": []
        }
        
        # Analyze each option's risks
        high_risk_count = 0
        for option in options:
            if option.risk_level in ["high", "very_high"]:
                high_risk_count += 1
                risk_analysis["risk_factors"].append(f"High risk in option: {option.option}")
        
        # Overall risk assessment
        if high_risk_count >= len(options) * 0.5:
            risk_analysis["overall_risk_level"] = "high"
        elif high_risk_count == 0:
            risk_analysis["overall_risk_level"] = "low"
        
        # Add constraint-based risks
        for constraint in constraints:
            risk_analysis["risk_factors"].append(f"Constraint: {constraint}")
            risk_analysis["risk_mitigation"].append(f"Monitor {constraint} compliance")
        
        # Uncertainty areas
        risk_analysis["uncertainty_areas"] = [
            "External market conditions",
            "Resource availability",
            "Technology changes"
        ]
        
        return risk_analysis
