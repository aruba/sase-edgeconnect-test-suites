"""
Veth REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: veth

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_veth_interface_this_specifically: Returns veth interface details, this is specifically used for SSE Connector.
    - add_save_veth_interface_this_specifically: Save veth interface details, this is specifically used for SSE Connector.
    - remove_veth_interface_this_specifically: Removes veth interface details, this is specifically used for SSE Connector.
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


def get_returns_veth_interface_this_specifically(
    appliance: dict,
) -> dict:
    """
    Returns veth interface details, this is specifically used for SSE Connector.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_veth_interface_this_specifically(appliance)
    """
    logger.debug(f"get_returns_veth_interface_this_specifically(appliance={appliance})")
    
    url = RestURL.SSE_INTERFACE
    
    return applianceGetBySp(url, appliance)


def add_save_veth_interface_this_specifically(
    appliance: dict,
    ip_addr: str = "",
    mask: str = "",
    zone_id: int = 0,
    segment_id: int = 0,
    role_id: int = 0,
    label_id: str = "",
) -> dict:
    """
    Save veth interface details, this is specifically used for SSE Connector.
    
    Args:
        appliance: Appliance dict object with session
        ip_addr: IPv4 address assigned to the interface
        mask: mask associated with ip for the interface
        zone_id: Zone id
        segment_id: Segment id or VRF id
        role_id: Role id
        label_id: label id
    
    Returns:
        dict: API response
    
    Example:
        >>> add_save_veth_interface_this_specifically(appliance)
    """
    logger.debug(f"add_save_veth_interface_this_specifically(appliance={appliance})")
    
    url = RestURL.SSE_INTERFACE
    
    payload = {
        "ip_addr": ip_addr,
        "mask": mask,
        "zone_id": zone_id,
        "segment_id": segment_id,
        "role_id": role_id,
        "label_id": label_id,
    }
    
    return appliancePostBySp(url, payload, appliance)


def remove_veth_interface_this_specifically(
    appliance: dict,
) -> dict:
    """
    Removes veth interface details, this is specifically used for SSE Connector.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> remove_veth_interface_this_specifically(appliance)
    """
    logger.debug(f"remove_veth_interface_this_specifically(appliance={appliance})")
    
    url = RestURL.SSE_INTERFACE
    
    return applianceRestDeleteBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_veth(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure veth with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_veth("<redacted-ip>", config)
    """
    logger.info(f"Configuring veth on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_veth is a template - customize for your use case")
    return {}
