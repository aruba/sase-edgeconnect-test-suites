"""
Management Interface REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: managementInterface

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_management_interface_address: Get the management interface address.
    - set_management_interface_address: Set management interface address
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


def get_management_interface_address(
    appliance: dict,
) -> dict:
    """
    Get the management interface address.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_management_interface_address(appliance)
    """
    logger.debug(f"get_management_interface_address(appliance={appliance})")
    
    url = RestURL.MANAGE_INTERFACE
    
    return applianceGetBySp(url, appliance)


def set_management_interface_address(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Set management interface address
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> set_management_interface_address(appliance)
    """
    logger.debug(f"set_management_interface_address(appliance={appliance})")
    
    url = RestURL.MANAGE_INTERFACE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_managementInterface(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure managementInterface with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_managementInterface("<redacted-ip>", config)
    """
    logger.info(f"Configuring managementInterface on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_managementInterface is a template - customize for your use case")
    return {}

