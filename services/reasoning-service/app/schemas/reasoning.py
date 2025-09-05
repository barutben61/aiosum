from pydantic import BaseModel
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum

class ReasoningType(str, Enum):
    DEDUCTIVE = "deductive"
    INDUCTIVE = "inductive"
    ABDUCTIVE = "abductive"
    CAUSAL = "causal"
    ANALOGICAL = "analogical"

class ConfidenceLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    VERY_HIGH = "very_high"

class ReasoningStep(BaseModel):
    step_number: int
    description: str
    reasoning_type: ReasoningType
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    confidence: float
    evidence: List[str]
    assumptions: List[str]

class ReasoningRequest(BaseModel):
    query: str
    context: Optional[Dict[str, Any]] = {}
    reasoning_types: Optional[List[ReasoningType]] = None
    max_steps: Optional[int] = 5
    require_evidence: bool = True
    user_id: Optional[int] = None

class ReasoningResponse(BaseModel):
    query: str
    conclusion: str
    confidence: float
    confidence_level: ConfidenceLevel
    reasoning_steps: List[ReasoningStep]
    evidence_sources: List[str]
    alternative_conclusions: List[str]
    processing_time: float
    model_used: str

class PlanningRequest(BaseModel):
    goal: str
    constraints: Optional[List[str]] = []
    resources: Optional[Dict[str, Any]] = {}
    time_horizon: Optional[str] = "short_term"  # short_term, medium_term, long_term
    user_id: Optional[int] = None

class PlanStep(BaseModel):
    step_number: int
    action: str
    description: str
    estimated_duration: Optional[str] = None
    required_resources: List[str]
    dependencies: List[int]  # step numbers this depends on
    success_criteria: List[str]
    risk_factors: List[str]

class PlanningResponse(BaseModel):
    goal: str
    plan_steps: List[PlanStep]
    total_estimated_time: Optional[str] = None
    success_probability: float
    risk_assessment: Dict[str, Any]
    alternative_plans: List[str]
    processing_time: float

class DecisionRequest(BaseModel):
    decision_context: str
    options: List[str]
    criteria: Optional[List[str]] = []
    weights: Optional[Dict[str, float]] = {}
    constraints: Optional[List[str]] = []
    user_preferences: Optional[Dict[str, Any]] = {}
    user_id: Optional[int] = None

class DecisionOption(BaseModel):
    option: str
    score: float
    pros: List[str]
    cons: List[str]
    risk_level: str
    confidence: float

class DecisionResponse(BaseModel):
    context: str
    recommended_option: str
    recommendation_confidence: float
    all_options: List[DecisionOption]
    decision_rationale: str
    risk_analysis: Dict[str, Any]
    processing_time: float

class KnowledgeNode(BaseModel):
    id: str
    label: str
    type: str
    properties: Dict[str, Any]
    confidence: float

class KnowledgeRelation(BaseModel):
    source_id: str
    target_id: str
    relation_type: str
    properties: Dict[str, Any]
    confidence: float

class KnowledgeGraphRequest(BaseModel):
    query: str
    max_nodes: Optional[int] = 50
    include_relations: bool = True
    filter_types: Optional[List[str]] = None

class KnowledgeGraphResponse(BaseModel):
    query: str
    nodes: List[KnowledgeNode]
    relations: List[KnowledgeRelation]
    total_nodes: int
    total_relations: int
    processing_time: float

class ReasoningSession(BaseModel):
    id: str
    user_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    queries: List[str]
    conclusions: List[str]
    context: Dict[str, Any]
    is_active: bool
