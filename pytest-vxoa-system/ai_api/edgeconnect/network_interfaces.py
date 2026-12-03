"""
Network Interfaces REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: networkInterfaces

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_network_interface: Get appliance's network interface information.
    - set_appliance_network_interface: Set appliance's network interface configuration.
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


def get_appliance_network_interface(
    appliance: dict,
) -> dict:
    """
    Get appliance's network interface information.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_network_interface(appliance)
    """
    logger.debug(f"get_appliance_network_interface(appliance={appliance})")
    
    url = RestURL.NETWORK_INTERFACES
    
    return applianceGetBySp(url, appliance)


def set_appliance_network_interface(
    appliance: dict,
    if_info: Optional[List[Dict[str, Any]]] = None,
) -> dict:
    """
    Set appliance's network interface configuration.
    
    Args:
        appliance: Appliance dict object with session
        if_info: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_appliance_network_interface(appliance)
    """
    logger.debug(f"set_appliance_network_interface(appliance={appliance})")
    
    url = RestURL.NETWORK_INTERFACES
    
    payload = {
        "ifInfo": if_info,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_networkInterface(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure networkInterface with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_networkInterface("<redacted-ip>", config)
    """
    logger.info(f"Configuring networkInterface on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_networkInterface is a template - customize for your use case")
    return {}

