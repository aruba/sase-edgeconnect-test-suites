"""
Cached Role REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: cachedRole

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_role_cache_collected_radius: returns role cache data collected from radius snooping and nacd sorted by user session start time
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


def get_returns_role_cache_collected_radius(
    appliance: dict,
) -> dict:
    """
    returns role cache data collected from radius snooping and nacd sorted by user session start time
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_role_cache_collected_radius(appliance)
    """
    logger.debug(f"get_returns_role_cache_collected_radius(appliance={appliance})")
    
    url = RestURL.CACHED_ROLE
    
    return applianceGetBySp(url, appliance)