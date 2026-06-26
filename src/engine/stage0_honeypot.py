from typing import Tuple
from src.models.candidate import Candidate
from src.utils.config import RIEConfig
from datetime import datetime

class HoneypotFilter:
    """
    Stage 0: Deterministic checks for logical impossibilities.
    Any candidate failing these checks is flagged as an adversarial honeypot trap.
    """
    
    IMPLAUSIBLE_MARGIN_MONTHS = 24  # 2 years grace period for rounding/freelancing overlap
    MAX_CONCURRENT_OVERLAP_DAYS = 365 # Overlaps > 1 year are flagged as impossible
    
    @staticmethod
    def is_honeypot(candidate: Candidate) -> Tuple[bool, str]:
        """
        Returns (is_honeypot, reason_string)
        """
        
        # Check 1: Expert/Advanced proficiency with missing/0 duration
        for skill in candidate.skills:
            if skill.proficiency.lower() in ["expert", "advanced"]:
                if skill.duration_months is None or skill.duration_months <= 0:
                    return True, f"Honeypot: {skill.proficiency} proficiency in '{skill.name}' but duration is {skill.duration_months}"
                    
        # Check 2: Total career history duration exceeds years_of_experience * 12
        total_career_months = sum(role.duration_months for role in candidate.career_history)
        expected_months = candidate.profile.years_of_experience * 12
        
        if total_career_months > (expected_months + HoneypotFilter.IMPLAUSIBLE_MARGIN_MONTHS):
            return True, f"Honeypot: Total career history ({total_career_months} months) vastly exceeds stated experience ({expected_months} months)"
            
        # Check 3 & 4: Implausible overlapping employment dates & 'current' role anomalies
        if len(candidate.career_history) > 1:
            try:
                # Malformed start_dates raise ValueError here without crashing
                sorted_history = sorted(candidate.career_history, key=lambda x: datetime.strptime(x.start_date, "%Y-%m-%d"))
                
                # Check 4: A role is marked as current/open-ended, but it is not the most recent role chronologically
                for i, role in enumerate(sorted_history):
                    is_last = (i == len(sorted_history) - 1)
                    if not is_last and (role.is_current or role.end_date is None):
                        return True, f"Honeypot: Role at '{role.company}' is marked current/open-ended, but starts before the latest role at '{sorted_history[-1].company}'"

                # Check 3: Overlaps
                for i in range(len(sorted_history) - 1):
                    current = sorted_history[i]
                    next_role = sorted_history[i+1]
                    
                    if current.end_date:
                        current_end = datetime.strptime(current.end_date, "%Y-%m-%d")
                    else:
                        current_end = RIEConfig.REFERENCE_DATE
                        
                    next_start = datetime.strptime(next_role.start_date, "%Y-%m-%d")
                    
                    if next_start < current_end:
                        overlap_days = (current_end - next_start).days
                        if overlap_days > HoneypotFilter.MAX_CONCURRENT_OVERLAP_DAYS:
                            return True, f"Honeypot: Implausible overlap of {overlap_days} days between '{current.company}' and '{next_role.company}'"
            except ValueError:
                # Malformed dates are handled by the Stage 1 Data Validator, not Stage 0.
                pass
                
        return False, ""
