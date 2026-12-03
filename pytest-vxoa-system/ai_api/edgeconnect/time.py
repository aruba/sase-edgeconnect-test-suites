"""
Time REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: time

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_time_appliance: Get current time on the appliance.
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)


logger = logging.getLogger(__name__)


def get_current_time_appliance(
    appliance: dict,
) -> dict:
    """
    Get current time on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_time_appliance(appliance)
    """
    logger.debug(f"get_current_time_appliance(appliance={appliance})")
    
    url = RestURL.TIME
    
    return applianceGetBySp(url, appliance)