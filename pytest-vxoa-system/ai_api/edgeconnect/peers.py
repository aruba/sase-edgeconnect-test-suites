"""
Peers REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: peers

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_peers_current_appliance: Get the peers of current appliance.
    - get_silver_peak_peers_current: Get the Ecorg peers of current appliance.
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


def get_peers_current_appliance(
    appliance: dict,
) -> dict:
    """
    Get the peers of current appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_peers_current_appliance(appliance)
    """
    logger.debug(f"get_peers_current_appliance(appliance={appliance})")
    
    url = RestURL.PEERS
    
    return applianceGetBySp(url, appliance)


def get_silver_peak_peers_current(
    appliance: dict,
) -> dict:
    """
    Get the Ecorg peers of current appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_silver_peak_peers_current(appliance)
    """
    logger.debug(f"get_silver_peak_peers_current(appliance={appliance})")
    
    url = RestURL.PEERS_SP_PEERS
    
    return applianceGetBySp(url, appliance)