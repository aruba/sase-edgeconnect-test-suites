"""
Disk Usage REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: diskUsage

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_disk_usage_appliance: Get the disk usage of the appliance.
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


def get_disk_usage_appliance(
    appliance: dict,
) -> dict:
    """
    Get the disk usage of the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_disk_usage_appliance(appliance)
    """
    logger.debug(f"get_disk_usage_appliance(appliance={appliance})")
    
    url = RestURL.DISK_USAGE
    
    return applianceGetBySp(url, appliance)