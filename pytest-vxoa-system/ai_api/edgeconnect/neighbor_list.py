"""
Neighbor List REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: neighborList

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_neighbor_list: Returns Neighbor List.
    - create_neighbor_ips: Create Neighbor Ips.
    - delete_neighbor_ips: Delete Neighbor Ips.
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


def get_returns_neighbor_list(
    appliance: dict,
) -> dict:
    """
    Returns Neighbor List.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_neighbor_list(appliance)
    """
    logger.debug(f"get_returns_neighbor_list(appliance={appliance})")
    
    url = RestURL.NEIGHBORS
    
    return applianceGetBySp(url, appliance)


def create_neighbor_ips(
    appliance: dict,
    name: str = "",
    ip_address: str = "",
    mac_address: str = "",
) -> dict:
    """
    Create Neighbor Ips.
    
    Args:
        appliance: Appliance dict object with session
        name: lan or wan interface
        ip_address: Ipv4 or Ipv6 Address
        mac_address: MAc Address
    
    Returns:
        dict: API response
    
    Example:
        >>> create_neighbor_ips(appliance)
    """
    logger.debug(f"create_neighbor_ips(appliance={appliance})")
    
    url = RestURL.NEIGHBORS
    
    payload = {
        "name": name,
        "ipAddress": ip_address,
        "macAddress": mac_address,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_neighbor_ips(
    appliance: dict,
) -> dict:
    """
    Delete Neighbor Ips.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_neighbor_ips(appliance)
    """
    logger.debug(f"delete_neighbor_ips(appliance={appliance})")
    
    url = RestURL.NEIGHBORS
    
    return applianceRestDeleteBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_neighborList(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure neighborList with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_neighborList("<redacted-ip>", config)
    """
    logger.info(f"Configuring neighborList on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_neighborList is a template - customize for your use case")
    return {}
