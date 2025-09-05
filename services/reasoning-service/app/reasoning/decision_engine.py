from typing import List, Dict, Any, Tuple
from app.schemas.reasoning import DecisionOption
import random

class DecisionEngine:
    def __init__(self):
        self.decision_methods = {
            "weighted_scoring": self._weighted_scoring,
            "pros_cons": self._pros_cons_analysis,
            "risk_assessment": self._risk_assessment,
            "multi_criteria": self._multi_criteria_analysis
        }

    async def make_decision(self, context: str, options: List[str], 
                          criteria: List[str], weights: Dict[str, float],
                          constraints: List[str]) -> Tuple[str, List[DecisionOption], str]:
        """Make a decision based on options and criteria"""
        
        # Analyze each option
        analyzed_options = []
        
        for option in options:
            analyzed_option = await self._analyze_option(option, context, criteria, constraints)
            analyzed_options.append(analyzed_option)
        
        # Apply decision methods
        scored_options = await self._weighted_scoring(analyzed_options, criteria, weights)
        
        # Find best option
        best_option = max(scored_options, key=lambda x: x.score)
        
        # Generate rationale
        rationale = await self._generate_rationale(best_option, scored_options, criteria)
        
        return best_option.option, scored_options, rationale

    async def _analyze_option(self, option: str, context: str, 
                            criteria: List[str], constraints: List[str]) -> DecisionOption:
        """Analyze a single option"""
        
        # Generate pros and cons
        pros, cons = await self._generate_pros_cons(option, context, criteria)
        
        # Assess risk level
        risk_level = await self._assess_risk(option, constraints)
        
        # Calculate base score
        base_score = len(pros) * 0.2 - len(cons) * 0.15
        base_score = max(0.1, min(1.0, base_score + 0.5))
        
        # Adjust for risk
        risk_multiplier = {"low": 1.0, "medium": 0.9, "high": 0.7, "very_high": 0.5}
        final_score = base_score * risk_multiplier.get(risk_level, 0.8)
        
        return DecisionOption(
            option=option,
            score=final_score,
            pros=pros,
            cons=cons,
            risk_level=risk_level,
            confidence=0.7 + random.uniform(-0.1, 0.2)
        )

    async def _generate_pros_cons(self, option: str, context: str, 
                                criteria: List[str]) -> Tuple[List[str], List[str]]:
        """Generate pros and cons for an option"""
        
        pros = []
        cons = []
        
        # Analyze based on common patterns
        option_lower = option.lower()
        
        # Cost-related analysis
        if "cheap" in option_lower or "free" in option_lower:
            pros.append("Cost-effective solution")
        elif "expensive" in option_lower or "premium" in option_lower:
            cons.append("High cost")
            pros.append("Potentially higher quality")
        
        # Time-related analysis
        if "quick" in option_lower or "fast" in option_lower:
            pros.append("Quick implementation")
            cons.append("May sacrifice quality for speed")
        elif "slow" in option_lower or "gradual" in option_lower:
            pros.append("Thorough and careful approach")
            cons.append("Takes longer to implement")
        
        # Quality-related analysis
        if "quality" in option_lower or "best" in option_lower:
            pros.append("High quality outcome")
        elif "basic" in option_lower or "simple" in option_lower:
            pros.append("Simple and straightforward")
            cons.append("Limited features")
        
        # Risk-related analysis
        if "safe" in option_lower or "secure" in option_lower:
            pros.append("Low risk approach")
            cons.append("May be overly conservative")
        elif "innovative" in option_lower or "new" in option_lower:
            pros.append("Innovative solution")
            cons.append("Unproven approach")
        
        # Default pros/cons if none found
        if not pros:
            pros = [
                "Addresses the main requirement",
                "Feasible with current resources",
                "Aligns with stated goals"
            ]
        
        if not cons:
            cons = [
                "May have hidden costs",
                "Requires careful implementation",
                "Success depends on external factors"
            ]
        
        return pros[:5], cons[:5]  # Limit to 5 each

    async def _assess_risk(self, option: str, constraints: List[str]) -> str:
        """Assess risk level for an option"""
        
        risk_indicators = {
            "high": ["untested", "experimental", "risky", "uncertain", "complex"],
            "medium": ["new", "challenging", "ambitious", "innovative"],
            "low": ["proven", "safe", "simple", "standard", "reliable"]
        }
        
        option_lower = option.lower()
        
        # Check for risk indicators
        for risk_level, indicators in risk_indicators.items():
            if any(indicator in option_lower for indicator in indicators):
                return risk_level
        
        # Check constraints
        constraint_risks = 0
        for constraint in constraints:
            if any(word in constraint.lower() for word in ["budget", "time", "resource"]):
                constraint_risks += 1
        
        if constraint_risks >= 3:
            return "high"
        elif constraint_risks >= 2:
            return "medium"
        else:
            return "low"

    async def _weighted_scoring(self, options: List[DecisionOption], 
                              criteria: List[str], weights: Dict[str, float]) -> List[DecisionOption]:
        """Apply weighted scoring to options"""
        
        # If no weights provided, use equal weights
        if not weights and criteria:
            weights = {criterion: 1.0 / len(criteria) for criterion in criteria}
        
        # Adjust scores based on criteria weights
        for option in options:
            weighted_score = option.score
            
            # Apply criteria-based adjustments
            for criterion in criteria:
                weight = weights.get(criterion, 0.1)
                
                # Simple criterion matching
                if criterion.lower() in option.option.lower():
                    weighted_score += weight * 0.2
                
                # Check pros for criterion match
                for pro in option.pros:
                    if criterion.lower() in pro.lower():
                        weighted_score += weight * 0.1
            
            option.score = min(1.0, weighted_score)
        
        return sorted(options, key=lambda x: x.score, reverse=True)

    async def _pros_cons_analysis(self, options: List[DecisionOption], 
                                criteria: List[str], weights: Dict[str, float]) -> List[DecisionOption]:
        """Pros and cons analysis method"""
        # This method is already implemented in _weighted_scoring
        # Just return the options as they already have pros/cons
        return options

    async def _risk_assessment(self, options: List[DecisionOption], 
                             criteria: List[str], weights: Dict[str, float]) -> List[DecisionOption]:
        """Risk assessment method"""
        # Sort by risk level (lower risk = higher score)
        risk_scores = {"low": 1.0, "medium": 0.7, "high": 0.4, "very_high": 0.2}
        
        for option in options:
            risk_score = risk_scores.get(option.risk_level, 0.5)
            option.score = (option.score + risk_score) / 2
        
        return sorted(options, key=lambda x: x.score, reverse=True)

    async def _multi_criteria_analysis(self, options: List[DecisionOption], 
                                     criteria: List[str], weights: Dict[str, float]) -> List[DecisionOption]:
        """Multi-criteria analysis method"""
        # Enhanced version of weighted scoring with more sophisticated analysis
        
        for option in options:
            criteria_scores = []
            
            for criterion in criteria:
                # Score each criterion for this option
                criterion_score = 0.5  # Base score
                
                # Check if criterion is mentioned in option
                if criterion.lower() in option.option.lower():
                    criterion_score += 0.3
                
                # Check pros for positive mentions
                for pro in option.pros:
                    if criterion.lower() in pro.lower():
                        criterion_score += 0.2
                
                # Check cons for negative mentions
                for con in option.cons:
                    if criterion.lower() in con.lower():
                        criterion_score -= 0.1
                
                criterion_score = max(0.0, min(1.0, criterion_score))
                criteria_scores.append(criterion_score)
            
            # Calculate weighted average
            if criteria and weights:
                weighted_sum = sum(
                    score * weights.get(criteria[i], 1.0) 
                    for i, score in enumerate(criteria_scores)
                )
                total_weight = sum(weights.get(criterion, 1.0) for criterion in criteria)
                option.score = weighted_sum / total_weight if total_weight > 0 else 0.5
            else:
                option.score = sum(criteria_scores) / len(criteria_scores) if criteria_scores else 0.5
        
        return sorted(options, key=lambda x: x.score, reverse=True)

    async def _generate_rationale(self, best_option: DecisionOption, 
                                all_options: List[DecisionOption], criteria: List[str]) -> str:
        """Generate decision rationale"""
        
        rationale_parts = []
        
        # Main recommendation
        rationale_parts.append(f"Recommended option: '{best_option.option}' with a score of {best_option.score:.2f}")
        
        # Key strengths
        if best_option.pros:
            rationale_parts.append(f"Key advantages: {', '.join(best_option.pros[:3])}")
        
        # Risk consideration
        rationale_parts.append(f"Risk level: {best_option.risk_level}")
        
        # Comparison with alternatives
        if len(all_options) > 1:
            second_best = all_options[1]
            score_diff = best_option.score - second_best.score
            if score_diff < 0.1:
                rationale_parts.append(f"Close alternative: '{second_best.option}' (score difference: {score_diff:.2f})")
            else:
                rationale_parts.append(f"Clear preference over alternatives (margin: {score_diff:.2f})")
        
        # Criteria consideration
        if criteria:
            rationale_parts.append(f"Decision based on {len(criteria)} criteria: {', '.join(criteria[:3])}")
        
        return ". ".join(rationale_parts) + "."

    def calculate_decision_confidence(self, options: List[DecisionOption]) -> float:
        """Calculate confidence in the decision"""
        if len(options) < 2:
            return 0.5
        
        # Sort by score
        sorted_options = sorted(options, key=lambda x: x.score, reverse=True)
        
        # Calculate confidence based on score separation
        best_score = sorted_options[0].score
        second_score = sorted_options[1].score
        
        score_separation = best_score - second_score
        
        # Higher separation = higher confidence
        confidence = 0.5 + (score_separation * 2)
        return min(0.95, max(0.1, confidence))
