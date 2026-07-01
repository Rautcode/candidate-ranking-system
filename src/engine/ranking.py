from typing import List, Dict, Any
from src.models.candidate import Candidate
from src.feature_pipeline.pipeline import FeaturePipeline
from src.engine.semantic import SemanticMatcher
from src.utils.config import RIEConfig
from datetime import datetime

class RankingEngine:
    def __init__(self):
        self.feature_pipeline = FeaturePipeline()
        self.semantic_matcher = SemanticMatcher()
        
    def _generate_reasoning(self, sem_score: float, features: Any, winning_role_name: str = None, risk_flags: List[str] = None) -> str:
        """
        Generates a dynamic, evidence-grounded reasoning string.
        Appends explicit risk flags if the Redrob multipliers penalized the candidate.
        """
        reasons = []
        if features.has_target_title:
            reasons.append("Holds a highly relevant target engineering title.")
        if features.has_recsys_keyword:
            reasons.append("Demonstrates direct, verifiable experience with recommendation systems, search, or retrieval architecture.")
        if features.leadership_months > 0:
            reasons.append(f"Brings {features.leadership_months} months of explicit engineering leadership experience.")
            
        if sem_score > 0.8:
            if winning_role_name:
                reasons.append(f"Career history (specifically at {winning_role_name}) aligns exceptionally well with the core JD requirements.")
            else:
                reasons.append("Career history aligns exceptionally well with the core JD requirements.")
        elif sem_score > 0.6:
            if winning_role_name:
                reasons.append(f"Shows solid foundational overlap with the JD's technical expectations, particularly during their time at {winning_role_name}.")
            else:
                reasons.append("Shows solid foundational overlap with the JD's technical expectations.")
        else:
            reasons.append("Low Semantic Match with the JD requirements.")
            
        base_reason = " ".join(reasons) if reasons else "Candidate presents generic software engineering experience without strong specific alignment to the JD."
        
        if risk_flags:
            return base_reason + " " + " ".join(risk_flags)
        return base_reason
        
    def _apply_redrob_multipliers(self, base_score: float, signals: dict, risk_flags: List[str]) -> float:
        """
        Applies redrob availability/trust signals as structural multiplicative gates,
        and records explicit risk flags for the reasoning string.
        """
        multiplier = 1.0
        
        # 1. Recruiter response rate acts as a direct probability multiplier
        response_rate = signals.get("recruiter_response_rate", 1.0)
        if response_rate < 0.5:
            risk_flags.append(f"[Risk: Low Recruiter Response Rate ({response_rate*100:.0f}%)]")
        multiplier *= response_rate
        
        # 2. Notice period penalty
        notice_days = signals.get("notice_period_days", 30)
        if notice_days > RIEConfig.NOTICE_PERIOD_THRESHOLD_DAYS:
            risk_flags.append(f"[Risk: High Notice Period ({notice_days} days)]")
            multiplier *= RIEConfig.NOTICE_PERIOD_PENALTY 
            
        # 3. Last active recency decay
        last_active_str = signals.get("last_active_date")
        if last_active_str:
            try:
                last_active = datetime.strptime(last_active_str, "%Y-%m-%d")
                days_inactive = (RIEConfig.REFERENCE_DATE - last_active).days
                if days_inactive > RIEConfig.INACTIVE_THRESHOLD_DAYS:
                    risk_flags.append(f"[Risk: Inactive for {days_inactive} days]")
                    multiplier *= RIEConfig.INACTIVE_PENALTY
            except ValueError:
                pass # Malformed dates handled gracefully by not penalizing
                
        # Enforce floor to prevent runaway compounding penalties on stellar technical fits
        final_multiplier = max(multiplier, RIEConfig.MULTIPLIER_FLOOR)
        return base_score * final_multiplier

    def _assemble_final_hundred(self, survivors: List[dict], dropped_ids: List[str]) -> List[dict]:
        """
        Validates output to exactly 100 rows per hackathon constraints.
        Sorts descending by score, breaking ties by candidate_id ascending.
        """
        # 1. Sort the survivors
        survivors.sort(key=lambda x: (-x["score"], x["candidate_id"]))
        
        # 2. Pad if we somehow have fewer than 100 survivors
        if len(survivors) < 100:
            dropped_results = []
            for cid in dropped_ids:
                dropped_results.append({
                    "candidate_id": cid,
                    "score": 0.0,
                    "reasoning": "Candidate filtered during initial structural screening.",
                    "evidence": []
                })
            # Tie-break sort the dropped ones too
            dropped_results.sort(key=lambda x: x["candidate_id"])
            
            needed = 100 - len(survivors)
            survivors.extend(dropped_results[:needed])
            
        # 3. Slice to exactly 100
        return survivors[:100]

    def score_candidates(self, candidates: List[Candidate], jd_text: str, pre_dropped_ids: List[str] = None) -> List[Dict[str, Any]]:
        results = []
        stage2_pool = []
        dropped_ids = pre_dropped_ids.copy() if pre_dropped_ids else []
        
        # 1. Feature Extraction & Stage 1 Fast Pre-Filter
        for candidate in candidates:
            features = self.feature_pipeline.process(candidate)
            
            if not features.has_target_title and not features.has_recsys_keyword:
                dropped_ids.append(candidate.candidate_id)
                continue
                
            stage2_pool.append((candidate, features))
            
        # USER HEURISTIC: Cap Stage 2 shortlist to strictly bound BGE worst-case runtime.
        # If the dataset yields 55k+ survivors, BGE will exceed 5 mins.
        if len(stage2_pool) > 5000:
            stage2_pool.sort(key=lambda x: (
                -int(x[1].has_recsys_keyword),
                -int(x[1].has_target_title),
                -x[1].leadership_months,
                -len(x[1].extracted_skills),
                x[0].candidate_id
            ))
            
            for c, f in stage2_pool[5000:]:
                dropped_ids.append(c.candidate_id)
            stage2_pool = stage2_pool[:5000]
            
        # 2. Semantic Matching (Execute only on capped survivors)
        def get_valid_roles(c):
            return [role for role in c.career_history if role.description]
            
        if stage2_pool:
            # Truncate to strictly bound the sequence length for BGE-small (CPU bottleneck)
            semantic_roles_list = [[r.description[:500] for r in get_valid_roles(c)] for c, f in stage2_pool]
            semantic_results = self.semantic_matcher.compute_agreement(jd_text, semantic_roles_list)
        else:
            semantic_results = []
            
        # 3. Stage 3 Scoring & Multiplicative Signals
        for idx, (candidate, features) in enumerate(stage2_pool):
            sem_score, winning_role_idx = semantic_results[idx]
            
            winning_role_name = None
            if winning_role_idx >= 0:
                valid_roles = get_valid_roles(candidate)
                best_role = valid_roles[winning_role_idx]
                winning_role_name = f"{best_role.title} at {best_role.company}"
            
            # Deterministic Agreement: Weighted combination of title and keywords
            det_score = 0.0
            if features.has_recsys_keyword: det_score += 0.6
            if features.has_target_title: det_score += 0.4
            
            # Evidence Coverage
            evidence_coverage = min(len(features.provenance_graph) / 5.0, 1.0)
            data_quality = 1.0 if any(r.description for r in candidate.career_history) else 0.5
            
            # Strict implementation of ADR 0005 Confidence Formula
            base_score = (0.45 * sem_score) + (0.30 * det_score) + (0.15 * evidence_coverage) + (0.10 * data_quality)
            
            # Apply Redrob Multipliers and capture risk flags
            risk_flags = []
            final_score = self._apply_redrob_multipliers(base_score, candidate.redrob_signals, risk_flags)
            
            evidence_chain = []
            for evidence_list in features.provenance_graph.values():
                evidence_chain.extend([e.model_dump() for e in evidence_list])
                
            results.append({
                "candidate_id": candidate.candidate_id,
                "score": round(final_score, 4),
                "reasoning": self._generate_reasoning(sem_score, features, winning_role_name, risk_flags),
                "evidence": evidence_chain
            })
            
        return self._assemble_final_hundred(results, dropped_ids)
