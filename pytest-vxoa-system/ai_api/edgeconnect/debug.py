"""
Debug REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: debug

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_debug_generic_module: Returns debug information of a generic module
    - delete_generic_module: Deletes data of a generic module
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


def get_returns_debug_generic_module(
    appliance: dict,
    type: str,
) -> dict:
    """
    Returns debug information of a generic module
    
    Args:
        appliance: Appliance dict object with session
        type: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_debug_generic_module(appliance, type="value")
    """
    logger.debug(f"get_returns_debug_generic_module(appliance={appliance}, type={type})")
    
    url = RestURL.DEBUG_GENERIC_TYPE % (type)
    
    return applianceGetBySp(url, appliance)


def delete_generic_module(
    appliance: dict,
    type: str,
) -> dict:
    """
    Deletes data of a generic module
    
    Args:
        appliance: Appliance dict object with session
        type: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_generic_module(appliance, type="value")
    """
    logger.debug(f"delete_generic_module(appliance={appliance}, type={type})")
    
    url = RestURL.DEBUG_GENERIC_TYPE % (type)
    
    return applianceRestDeleteBySp(url, appliance)