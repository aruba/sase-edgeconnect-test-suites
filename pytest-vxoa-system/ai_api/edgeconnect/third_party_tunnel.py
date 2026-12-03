"""
Third Party Tunnel REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: thirdPartyTunnel

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_find_pass_through_tunnels_with: Find pass through tunnels with matching aliases
    - get_current_list_third_party: Get the current list of third party tunnels
    - get_current_list_tunnels_and: Get the current list of tunnels and their configuration fields only.
    - add_and_modify_tunnels: Add and modify tunnels.
    - delete_tunnel_name: Delete a tunnel by id (name)
    - get_specific_tunnel_name: Get a specific tunnel by id (name)
    - delete_multiple_thirdPartyTunnels: Delete multiple third party tunnels
    - get_multiple_thirdPartyTunnels: Get multiple third party tunnels
    - get_multiple_third_party_tunnels: Get multiple third party tunnels state
    - get_current_list_tunnels_and_get: Get the current list of tunnels and their configuration as well as some state information like uptime and operational state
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


def get_find_pass_through_tunnels_with(
    appliance: dict,
) -> dict:
    """
    Find pass through tunnels with matching aliases
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_find_pass_through_tunnels_with(appliance)
    """
    logger.debug(f"get_find_pass_through_tunnels_with(appliance={appliance})")
    
    url = RestURL.THIRD_PARTY_TUNNELS_ALIASES
    
    return applianceGetBySp(url, appliance)


def get_current_list_third_party(
    appliance: dict,
) -> dict:
    """
    Get the current list of third party tunnels
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_list_third_party(appliance)
    """
    logger.debug(f"get_current_list_third_party(appliance={appliance})")
    
    url = RestURL.THIRD_PARTY_TUNNELS_ALLIDS
    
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
    
    url = RestURL.THIRD_PARTY_TUNNELS_CONFIG
    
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
    
    url = RestURL.THIRD_PARTY_TUNNELS_CONFIG
    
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
    
    url = RestURL.THIRD_PARTY_TUNNELS_CONFIG_ID % (id)
    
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
    
    url = RestURL.THIRD_PARTY_TUNNELS_CONFIG_ID % (id)
    
    return applianceGetBySp(url, appliance)


def delete_multiple_thirdPartyTunnels(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Delete multiple third party tunnels
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_thirdPartyTunnels(appliance)
    """
    logger.debug(f"delete_multiple_thirdPartyTunnels(appliance={appliance})")
    
    url = RestURL.THIRD_PARTY_TUNNELS_DELETE
    
    
    return appliancePostBySp(url, data, appliance)


def get_multiple_thirdPartyTunnels(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Get multiple third party tunnels
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multiple_thirdPartyTunnels(appliance)
    """
    logger.debug(f"get_multiple_thirdPartyTunnels(appliance={appliance})")
    
    url = RestURL.THIRD_PARTY_TUNNELS_GET_MULTIPLE
    
    
    return appliancePostBySp(url, data, appliance)


def get_multiple_third_party_tunnels(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Get multiple third party tunnels state
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multiple_third_party_tunnels(appliance)
    """
    logger.debug(f"get_multiple_third_party_tunnels(appliance={appliance})")
    
    url = RestURL.THIRD_PARTY_TUNNELS_GET_STATE_MULTIPLE
    
    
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
    
    url = RestURL.THIRD_PARTY_TUNNELS_STATE
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_thirdPartyTunnel(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure thirdPartyTunnel with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_thirdPartyTunnel("<redacted-ip>", config)
    """
    logger.info(f"Configuring thirdPartyTunnel on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_thirdPartyTunnel is a template - customize for your use case")
    return {}
