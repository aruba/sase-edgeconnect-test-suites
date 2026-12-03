"""
Nexthops REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: nexthops

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_path_next_hops: Get appliance's data path next hops information.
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


def get_appliance_path_next_hops(
    appliance: dict,
) -> dict:
    """
    Get appliance's data path next hops information.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_path_next_hops(appliance)
    """
    logger.debug(f"get_appliance_path_next_hops(appliance={appliance})")
    
    url = RestURL.NEXTHOP
    
    return applianceGetBySp(url, appliance)