"""
System Info REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: systemInfo

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_system_appliance: Get system information on the appliance.
    - retrieve_power_supply: Retrieves all power supply data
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


def get_system_appliance(
    appliance: dict,
) -> dict:
    """
    Get system information on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_system_appliance(appliance)
    """
    logger.debug(f"get_system_appliance(appliance={appliance})")
    
    url = RestURL.SYSTEM_INFO
    
    return applianceGetBySp(url, appliance)


def retrieve_power_supply(
    appliance: dict,
) -> dict:
    """
    Retrieves all power supply data
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_power_supply(appliance)
    """
    logger.debug(f"retrieve_power_supply(appliance={appliance})")
    
    url = RestURL.POWER_SUPPLY
    
    return applianceGetBySp(url, appliance)