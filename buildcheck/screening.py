"""Narrow arithmetic helper, not a zoning eligibility engine."""
import math

def state_size_screen(principal_gfa=None, proposed_gfa=None):
    for value in (principal_gfa, proposed_gfa):
        if value is not None and (isinstance(value, bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value <= 0):
            raise ValueError('Area must be a finite positive number or None')
    cap = min(900, principal_gfa / 2) if principal_gfa is not None else None
    result = 'unknown' if cap is None or proposed_gfa is None else ('within_state_size_threshold' if proposed_gfa <= cap else 'above_state_size_threshold')
    return {'state_size_threshold_sqft':cap,'size_screen':result,'eligibility':'not_determined','note':'Use regulatory gross floor area, not assessor living area. Local rules may be more permissive. Other conditions apply.','source':'https://www.mass.gov/regulations/760-cmr-7100-protected-use-accessory-dwelling-units'}
