"""
Link Aggregation REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: linkAggregation

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_link_aggregation_groups: Gets all link aggregation groups
    - add_link_aggregation_groups: add/updates link aggregation groups
    - get_link_aggregation_groups_state: Gets all link aggregation groups state details
    - get_state_bonded_interface_name: Get state details of bonded interface by name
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


def get_link_aggregation_groups(
    appliance: dict,
) -> dict:
    """
    Gets all link aggregation groups
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_link_aggregation_groups(appliance)
    """
    logger.debug(f"get_link_aggregation_groups(appliance={appliance})")
    
    url = RestURL.LINK_BONDING
    
    return applianceGetBySp(url, appliance)


def add_link_aggregation_groups(
    appliance: dict,
    blan0: Optional[Dict[str, Any]] = None,
    bwan0: Optional[Dict[str, Any]] = None,
    isforce_delete: bool = False,
) -> dict:
    """
    add/updates link aggregation groups
    
    Args:
        appliance: Appliance dict object with session
        blan0: No description
        bwan0: No description
        isforce_delete: Whether force duplicate interfaces from deployment
    
    Returns:
        dict: API response
    
    Example:
        >>> add_link_aggregation_groups(appliance)
    """
    logger.debug(f"add_link_aggregation_groups(appliance={appliance})")
    
    url = RestURL.LINK_BONDING
    
    payload = {
        "blan0": blan0,
        "bwan0": bwan0,
        "isforceDelete": isforce_delete,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_link_aggregation_groups_state(
    appliance: dict,
) -> dict:
    """
    Gets all link aggregation groups state details
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_link_aggregation_groups_state(appliance)
    """
    logger.debug(f"get_link_aggregation_groups_state(appliance={appliance})")
    
    url = RestURL.LINK_AGGREGATION_STATE
    
    return applianceGetBySp(url, appliance)


def get_state_bonded_interface_name(
    appliance: dict,
    ifname: str,
) -> dict:
    """
    Get state details of bonded interface by name
    
    Args:
        appliance: Appliance dict object with session
        ifname: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_state_bonded_interface_name(appliance, ifname="value")
    """
    logger.debug(f"get_state_bonded_interface_name(appliance={appliance}, ifname={ifname})")
    
    url = RestURL.VIRTUALIF_LINK_BONDING_STATE_IFNAME % (ifname)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_linkAggregation(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure linkAggregation with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_linkAggregation("<redacted-ip>", config)
    """
    logger.info(f"Configuring linkAggregation on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_linkAggregation is a template - customize for your use case")
    return {}

