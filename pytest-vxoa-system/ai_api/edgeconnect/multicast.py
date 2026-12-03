"""
Multicast REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: multicast

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - set_multicast: Set multicast configuration
    - get_multicast_including_rendezvous_point: Get multicast configuration, including rendezvous point and interface configurations
    - set_multicast_post: Set multicast configuration
    - get_multicast_enable_disable_state: Get multicast enable / disable state
    - add_enable_disable_multicast: Enable / disable multicast
    - get_multicast_interfaces_state: Get multicast interfaces state
    - get_multicast_neighbors_state: Get multicast neighbors state
    - get_multicast_routes_state: Get multicast routes state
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


def set_multicast(
    appliance: dict,
    vrf: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Set multicast configuration
    
    Args:
        appliance: Appliance dict object with session
        vrf: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_multicast(appliance)
    """
    logger.debug(f"set_multicast(appliance={appliance})")
    
    url = RestURL.MULTICAST_CONFIG_ALL
    
    payload = {
        "vrf": vrf,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_multicast_including_rendezvous_point(
    appliance: dict,
) -> dict:
    """
    Get multicast configuration, including rendezvous point and interface configurations
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multicast_including_rendezvous_point(appliance)
    """
    logger.debug(f"get_multicast_including_rendezvous_point(appliance={appliance})")
    
    url = RestURL.MULTICAST_CONFIG
    
    return applianceGetBySp(url, appliance)


def set_multicast_post(
    appliance: dict,
    vrf_id: int,
    igmp: Dict[str, Any],
    pim: Dict[str, Any],
    rp: str,
    filter_name: str = "",
) -> dict:
    """
    Set multicast configuration
    
    Args:
        appliance: Appliance dict object with session
        vrf_id: VRF ID
        igmp: No description
        pim: No description
        rp: rendezvous point IP address
        filter_name: whitelisted address group
    
    Returns:
        dict: API response
    
    Example:
        >>> set_multicast_post(appliance, vrf_id=100, igmp={...})
    """
    logger.debug(f"set_multicast_post(appliance={appliance})")
    
    url = RestURL.MULTICAST_CONFIG
    
    payload = {
        "vrf_id": vrf_id,
        "igmp": igmp,
        "pim": pim,
        "rp": rp,
        "filter_name": filter_name,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_multicast_enable_disable_state(
    appliance: dict,
) -> dict:
    """
    Get multicast enable / disable state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multicast_enable_disable_state(appliance)
    """
    logger.debug(f"get_multicast_enable_disable_state(appliance={appliance})")
    
    url = RestURL.MULTICAST_ENABLE
    
    return applianceGetBySp(url, appliance)


def add_enable_disable_multicast(
    appliance: dict,
    vrf_id: int,
    enable: bool,
) -> dict:
    """
    Enable / disable multicast
    
    Args:
        appliance: Appliance dict object with session
        vrf_id: VRF ID
        enable: enable or disable multicast
    
    Returns:
        dict: API response
    
    Example:
        >>> add_enable_disable_multicast(appliance, vrf_id=100, enable=True)
    """
    logger.debug(f"add_enable_disable_multicast(appliance={appliance})")
    
    url = RestURL.MULTICAST_ENABLE
    
    payload = {
        "vrf_id": vrf_id,
        "enable": enable,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_multicast_interfaces_state(
    appliance: dict,
) -> dict:
    """
    Get multicast interfaces state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multicast_interfaces_state(appliance)
    """
    logger.debug(f"get_multicast_interfaces_state(appliance={appliance})")
    
    url = RestURL.MULTICAST_INTERFACES
    
    return applianceGetBySp(url, appliance)


def get_multicast_neighbors_state(
    appliance: dict,
) -> dict:
    """
    Get multicast neighbors state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multicast_neighbors_state(appliance)
    """
    logger.debug(f"get_multicast_neighbors_state(appliance={appliance})")
    
    url = RestURL.MULTICAST_NEIGHBORS
    
    return applianceGetBySp(url, appliance)


def get_multicast_routes_state(
    appliance: dict,
) -> dict:
    """
    Get multicast routes state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_multicast_routes_state(appliance)
    """
    logger.debug(f"get_multicast_routes_state(appliance={appliance})")
    
    url = RestURL.MULTICAST_ROUTES
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_multicast(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure multicast with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_multicast("<redacted-ip>", config)
    """
    logger.info(f"Configuring multicast on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_multicast is a template - customize for your use case")
    return {}

