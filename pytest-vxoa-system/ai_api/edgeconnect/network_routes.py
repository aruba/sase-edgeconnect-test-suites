"""
Network Routes REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: networkRoutes

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_management_lan_network: Get appliance's management/LAN network routes and WAN next-hops information.
    - set_appliance_management_and_lan: Set appliance's management and LAN network routes configuration.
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


def get_appliance_management_lan_network(
    appliance: dict,
) -> dict:
    """
    Get appliance's management/LAN network routes and WAN next-hops information.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_management_lan_network(appliance)
    """
    logger.debug(f"get_appliance_management_lan_network(appliance={appliance})")
    
    url = RestURL.NETWORK_ROUTES
    
    return applianceGetBySp(url, appliance)


def set_appliance_management_and_lan(
    appliance: dict,
    lan: Optional[List[Dict[str, Any]]] = None,
    lan_routing_mode: int = 0,
    mgmt: Optional[List[Dict[str, Any]]] = None,
) -> dict:
    """
    Set appliance's management and LAN network routes configuration.
    
    Args:
        appliance: Appliance dict object with session
        lan: Routing table for LAN-side of data path
        lan_routing_mode: LAN routing mode - 0 for none, or 3 to enable inter-VLAN routing
        mgmt: Routing table for Management network
    
    Returns:
        dict: API response
    
    Example:
        >>> set_appliance_management_and_lan(appliance)
    """
    logger.debug(f"set_appliance_management_and_lan(appliance={appliance})")
    
    url = RestURL.NETWORK_ROUTES
    
    payload = {
        "lan": lan,
        "lanRoutingMode": lan_routing_mode,
        "mgmt": mgmt,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_networkRoute(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure networkRoute with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_networkRoute("<redacted-ip>", config)
    """
    logger.info(f"Configuring networkRoute on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_networkRoute is a template - customize for your use case")
    return {}

