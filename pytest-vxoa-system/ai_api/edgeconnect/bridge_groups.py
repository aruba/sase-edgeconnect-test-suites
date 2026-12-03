"""
Bridge Groups REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: bridgeGroups

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_existing_bridge_groups: Get existing all bridge groups configuration
    - add_bridge_groups: Add/updates bridge groups
    - get_state_bridge_group_interface: Get state details of bridge group interface by unique interface name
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


def get_existing_bridge_groups(
    appliance: dict,
) -> dict:
    """
    Get existing all bridge groups configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_existing_bridge_groups(appliance)
    """
    logger.debug(f"get_existing_bridge_groups(appliance={appliance})")
    
    url = RestURL.BRIDGE_GROUP
    
    return applianceGetBySp(url, appliance)


def add_bridge_groups(
    appliance: dict,
    slan0: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Add/updates bridge groups
    
    Args:
        appliance: Appliance dict object with session
        slan0: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_bridge_groups(appliance)
    """
    logger.debug(f"add_bridge_groups(appliance={appliance})")
    
    url = RestURL.BRIDGE_GROUP
    
    payload = {
        "slan0": slan0,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_state_bridge_group_interface(
    appliance: dict,
    ifname: str,
) -> dict:
    """
    Get state details of bridge group interface by unique interface name
    
    Args:
        appliance: Appliance dict object with session
        ifname: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_state_bridge_group_interface(appliance, ifname="value")
    """
    logger.debug(f"get_state_bridge_group_interface(appliance={appliance}, ifname={ifname})")
    
    url = RestURL.BRIDGE_GROUPS_STATE_IFNAME % (ifname)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_bridgeGroup(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure bridgeGroup with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_bridgeGroup("<redacted-ip>", config)
    """
    logger.info(f"Configuring bridgeGroup on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_bridgeGroup is a template - customize for your use case")
    return {}

