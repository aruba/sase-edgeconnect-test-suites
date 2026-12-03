"""
Backtrace REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: backtrace

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_crash_info_this_appliance: Get the crash info of this appliance.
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


def get_crash_info_this_appliance(
    appliance: dict,
) -> dict:
    """
    Get the crash info of this appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_crash_info_this_appliance(appliance)
    """
    logger.debug(f"get_crash_info_this_appliance(appliance={appliance})")
    
    url = RestURL.BACKTRACE
    
    return applianceGetBySp(url, appliance)