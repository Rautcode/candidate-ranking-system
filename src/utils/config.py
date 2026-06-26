from datetime import datetime

class RIEConfig:
    # Fixed reference date to guarantee bitwise reproducibility across runs
    REFERENCE_DATE = datetime(2026, 7, 1)
    
    # Redrob Multiplier Thresholds (Pending Sensitivity Analysis)
    NOTICE_PERIOD_THRESHOLD_DAYS = 60
    NOTICE_PERIOD_PENALTY = 0.5
    
    INACTIVE_THRESHOLD_DAYS = 180
    INACTIVE_PENALTY = 0.8
    
    MULTIPLIER_FLOOR = 0.1  # Prevents compounding multipliers from zeroing a perfect technical fit
