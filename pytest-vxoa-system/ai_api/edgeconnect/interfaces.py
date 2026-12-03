"""
Interfaces REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: interfaces

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_interface_related: Get interface related information.
    - get_specific_interfaces_attribute: Get a specific interfaces attribute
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


def get_interface_related(
    appliance: dict,
) -> dict:
    """
    Get interface related information.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_interface_related(appliance)
    """
    logger.debug(f"get_interface_related(appliance={appliance})")
    
    url = RestURL.INTERFACES
    
    return applianceGetBySp(url, appliance)


def get_specific_interfaces_attribute(
    appliance: dict,
    attribute: str,
) -> dict:
    """
    Get a specific interfaces attribute
    
    Args:
        appliance: Appliance dict object with session
        attribute: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_interfaces_attribute(appliance, attribute="value")
    """
    logger.debug(f"get_specific_interfaces_attribute(appliance={appliance}, attribute={attribute})")
    
    url = RestURL.INTERFACES_ATTRIBUTE % (attribute)
    
    return applianceGetBySp(url, appliance)