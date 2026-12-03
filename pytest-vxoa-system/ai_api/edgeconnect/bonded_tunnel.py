"""
Bonded Tunnel REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: bondedTunnel

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_find_bonded_tunnels_with_matching: Find bonded tunnels with matching aliases
    - get_current_list_bonded_tunnels: Get the current list of bonded tunnels
    - get_current_list_tunnels_and: Get the current list of tunnels and their configuration fields only.
    - add_and_modify_tunnels: Add and modify tunnels.
    - delete_tunnel_name: Delete a tunnel by id (name)
    - get_specific_tunnel_name: Get a specific tunnel by id (name)
    - delete_multiple_bondedTunnels: Delete multiple bonded tunnels
    - get_multiple_bondedTunnels: Get multiple bonded tunnels
    - get_multiple_bonded_tunnels_state: Get multiple bonded tunnels state
    - get_current_list_tunnels_and_get: Get the current list of tunnels and their configuration as well as some state information like uptime and operational state
    - get_specific_bounded_tunnel_live: Get a specific bounded tunnel live view state by id (name)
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


def get_find_bonded_tunnels_with_matching(
    appliance: dict,
) -> dict:
    """
    Find bonded tunnels with matching aliases
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_find_bonded_tunnels_with_matching(appliance)
    """
    logger.debug(f"get_find_bonded_tunnels_with_matching(appliance={appliance})")
    
    url = RestURL.BONDED_TUNNELS_ALIASES
    
    return applianceGetBySp(url, appliance)


def get_current_list_bonded_tunnels(
    appliance: dict,
) -> dict:
    """
    Get the current list of bonded tunnels
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_list_bonded_tunnels(appliance)
    """
    logger.debug(f"get_current_list_bonded_tunnels(appliance={appliance})")
    
    url = RestURL.BONDED_TUNNELS_ALL_I_DS
    
    return applianceGetBySp(url, appliance)


def get_current_list_tunnels_and(
    appliance: dict,
) -> dict:
    """
    Get the current list of tunnels and their configuration fields only.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_list_tunnels_and(appliance)
    """
    logger.debug(f"get_current_list_tunnels_and(appliance={appliance})")
    
    url = RestURL.BONDEDTUNNELS_CONFIG
    
    return applianceGetBySp(url, appliance)


def add_and_modify_tunnels(
    appliance: dict,
    tunnel_name1: Dict[str, Any],
) -> dict:
    """
    Add and modify tunnels.
    
    Args:
        appliance: Appliance dict object with session
        tunnel_name1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_and_modify_tunnels(appliance, tunnel_name1={...})
    """
    logger.debug(f"add_and_modify_tunnels(appliance={appliance})")
    
    url = RestURL.BONDEDTUNNELS_CONFIG
    
    payload = {
        "tunnelName1": tunnel_name1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_tunnel_name(
    appliance: dict,
    id: str,
) -> dict:
    """
    Delete a tunnel by id (name)
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_tunnel_name(appliance, id="value")
    """
    logger.debug(f"delete_tunnel_name(appliance={appliance}, id={id})")
    
    url = RestURL.BONDEDTUNNELS_CONFIG_ID % (id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_specific_tunnel_name(
    appliance: dict,
    id: str,
) -> dict:
    """
    Get a specific tunnel by id (name)
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_tunnel_name(appliance, id="value")
    """
    logger.debug(f"get_specific_tunnel_name(appliance={appliance}, id={id})")
    
    url = RestURL.BONDEDTUNNELS_CONFIG_ID % (id)
    
    return applianceGetBySp(url, appliance)


def delete_multiple_bondedTunnels(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Delete multiple bonded tunnels
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_bondedTunnels(appliance)
    """
    logger.debug(f"delete_multiple_bondedTunnels(appliance={appliance})")
    
    url = RestURL.BONDEDTUNNELS_DELETE_MULTI
    
    
    return appliancePostBySp(url, data, appliance)


def get_multiple_bondedTunnels(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Get multiple bonded tunnels
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multiple_bondedTunnels(appliance)
    """
    logger.debug(f"get_multiple_bondedTunnels(appliance={appliance})")
    
    url = RestURL.BONDED_TUNNELS_GET_MULTIPLE
    
    
    return appliancePostBySp(url, data, appliance)


def get_multiple_bonded_tunnels_state(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Get multiple bonded tunnels state
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multiple_bonded_tunnels_state(appliance)
    """
    logger.debug(f"get_multiple_bonded_tunnels_state(appliance={appliance})")
    
    url = RestURL.BONDED_TUNNELS_GET_STATE_MULTIPLE
    
    
    return appliancePostBySp(url, data, appliance)


def get_current_list_tunnels_and_get(
    appliance: dict,
) -> dict:
    """
    Get the current list of tunnels and their configuration as well as some state information like uptime and operational state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_list_tunnels_and_get(appliance)
    """
    logger.debug(f"get_current_list_tunnels_and_get(appliance={appliance})")
    
    url = RestURL.BONDED_TUNNELS_STATE
    
    return applianceGetBySp(url, appliance)


def get_specific_bounded_tunnel_live(
    appliance: dict,
    id: str,
) -> dict:
    """
    Get a specific bounded tunnel live view state by id (name)
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_bounded_tunnel_live(appliance, id="value")
    """
    logger.debug(f"get_specific_bounded_tunnel_live(appliance={appliance}, id={id})")
    
    url = RestURL.LIVE_VIEW_INFO_ID % (id)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_bondedTunnel(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure bondedTunnel with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_bondedTunnel("<redacted-ip>", config)
    """
    logger.info(f"Configuring bondedTunnel on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_bondedTunnel is a template - customize for your use case")
    return {}
