"""
Cpu REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: cpu

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_cpu_usage_json_queue: returns the CPU usage data in JSON queue format for the past 5 minutes, or since the specified time parameter in request, as well as a timestamp with the current time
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


def get_returns_cpu_usage_json_queue(
    appliance: dict,
) -> dict:
    """
    returns the CPU usage data in JSON queue format for the past 5 minutes, or since the specified time parameter in request, as well as a timestamp with the current time
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_cpu_usage_json_queue(appliance)
    """
    logger.debug(f"get_returns_cpu_usage_json_queue(appliance={appliance})")
    
    url = RestURL.CPUSTAT
    
    return applianceGetBySp(url, appliance)