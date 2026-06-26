from typing import List, Dict, Any
from src.models.candidate import Candidate
from src.feature_pipeline.pipeline import FeaturePipeline
from src.engine.semantic import SemanticMatcher
from src.engine.trajectory import TrajectoryAnalyzer
from src.engine.reasoning import ReasoningEngine
from src.engine.predictive_fit import PredictiveFitModel
from src.utils.config import RIEConfig
from datetime import datetime

class RankingEngine:
    def __init__(self):
        self.feature_pipeline = FeaturePipeline()
        self.semantic_matcher = SemanticMatcher()
        self.predictive_fit = PredictiveFitModel()
        
    def _apply_redrob_multipliers(self, base_score: float, signals: dict) -> float:
        """
        Applies redrob availability/trust signals as structural multiplicative gates.
        """
        multiplier = 1.0
        
        # 1. Recruiter response rate acts as a direct probability multiplier
        multiplier *= signals.get("recruiter_response_rate", 1.0)
        
        # 2. Notice period penalty
        notice_days = signals.get("notice_period_days", 30)
        if notice_days > RIEConfig.NOTICE_PERIOD_THRESHOLD_DAYS:
            multiplier *= RIEConfig.NOTICE_PERIOD_PENALTY 
            
        # 3. Last active recency decay
        last_active_str = signals.get("last_active_date")
        if last_active_str:
            try:
                last_active = datetime.strptime(last_active_str, "%Y-%m-%d")
                days_inactive = (RIEConfig.REFERENCE_DATE - last_active).days
                if days_inactive > RIEConfig.INACTIVE_THRESHOLD_DAYS:
                    multiplier *= RIEConfig.INACTIVE_PENALTY
            except ValueError:
                pass # Malformed dates handled gracefully by not penalizing
                
        # Enforce floor to prevent runaway compounding penalties on stellar technical fits
        final_multiplier = max(multiplier, RIEConfig.MULTIPLIER_FLOOR)
        return base_score * final_multiplier

    def score_candidates(self, candidates: List[Candidate], jd_text: str) -> List[Dict[str, Any]]:
        results = []
        stage2_pool = []
        dropped_pool = []
        
        # 1. Feature Extraction & Stage 1 Fast Pre-Filter
        for candidate in candidates:
            features = self.feature_pipeline.process(candidate)
            
            if not features.has_target_title and not features.has_recsys_keyword:
                dropped_pool.append((candidate, features))
                continue
                
            stage2_pool.append((candidate, features))
            
        # 2. Semantic Matching (Multi-Vector Max Pooling)
        def get_candidate_roles(c: Candidate) -> List[str]:
            return [role.description for role in c.career_history if role.description and role.description.strip()]
            
        if stage2_pool:
            semantic_roles = [get_candidate_roles(c) for c, f in stage2_pool]
            semantic_scores = self.semantic_matcher.compute_agreement(jd_text, semantic_roles)
        else:
            semantic_scores = []
            
        # 3. Stage 3 Scoring & Multiplicative Signals
        for idx, (candidate, features) in enumerate(stage2_pool):
            sem_score = float(semantic_scores[idx])
            
            # Deterministic Agreement: Weighted combination of title and keywords
            det_score = 0.0
            if features.has_recsys_keyword: det_score += 0.6
            if features.has_target_title: det_score += 0.4
            
            # Evidence Coverage
            evidence_coverage = min(len(features.provenance_graph) / 5.0, 1.0)
            data_quality = 1.0 if any(r.description for r in candidate.career_history) else 0.5
            
            # Strict implementation of ADR 0005 Confidence Formula
            base_score = (0.45 * sem_score) + (0.30 * det_score) + (0.15 * evidence_coverage) + (0.10 * data_quality)
            
            # Apply Redrob Multipliers
            availability_adjusted_score = self._apply_redrob_multipliers(base_score, candidate.redrob_signals)
            
            # Trajectory Analysis
            trajectory_data = TrajectoryAnalyzer.analyze(candidate)
            
            # Predictive Company Fit Boost
            company_fit_multiplier = self.predictive_fit.calculate_multiplier(candidate, trajectory_data)
            final_score = availability_adjusted_score * company_fit_multiplier
            
            # Reasoning Generation
            report = ReasoningEngine.generate_report(candidate, features, jd_text, trajectory_data)
            
            evidence_chain = []
            for evidence_list in features.provenance_graph.values():
                evidence_chain.extend([e.model_dump() for e in evidence_list])
                
            results.append({
                "candidate_id": candidate.candidate_id,
                "score": round(final_score, 4),
                "should_interview": final_score > 0.5,
                "strengths": report["strengths"],
                "risks": report["risks"],
                "interview_questions": report["interview_questions"],
                "evidence": evidence_chain
            })
            
        # Sort survivors
        results.sort(key=lambda x: x["score"], reverse=True)
        
        # 4. Fallback Backfill
        for c, f in dropped_pool:
            results.append({
                "candidate_id": c.candidate_id,
                "score": 0.0,
                "should_interview": False,
                "strengths": [],
                "risks": ["Filtered during initial structural screening due to lacking hard requirements."],
                "interview_questions": [],
                "evidence": []
            })
            
        return results
