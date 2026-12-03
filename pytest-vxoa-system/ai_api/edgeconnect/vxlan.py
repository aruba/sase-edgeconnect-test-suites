"""
Vxlan REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: vxlan

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_common_vxlan: Returns common VXLAN settings
    - add_edit_common_vxlan: Add/Edit common VXLAN settings
    - get_returns_vrf_and_vni_map: Returns vrf and vni map
    - add_edit_vrf_vni_map: Add/Edit vrf vni map
    - get_returns_vxlan_state: Returns the VXLAN state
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


def get_returns_common_vxlan(
    appliance: dict,
) -> dict:
    """
    Returns common VXLAN settings
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_common_vxlan(appliance)
    """
    logger.debug(f"get_returns_common_vxlan(appliance={appliance})")
    
    url = RestURL.VXLAN_CONFIG
    
    return applianceGetBySp(url, appliance)


def add_edit_common_vxlan(
    appliance: dict,
    port: int,
    vtep_if: str,
) -> dict:
    """
    Add/Edit common VXLAN settings
    
    Args:
        appliance: Appliance dict object with session
        port: Destination UDP port. Default: 4789
        vtep_if: VTEP source interface
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_common_vxlan(appliance, port=100, vtep_if="example")
    """
    logger.debug(f"add_edit_common_vxlan(appliance={appliance})")
    
    url = RestURL.VXLAN_CONFIG
    
    payload = {
        "port": port,
        "vtepIf": vtep_if,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_vrf_and_vni_map(
    appliance: dict,
) -> dict:
    """
    Returns vrf and vni map
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_vrf_and_vni_map(appliance)
    """
    logger.debug(f"get_returns_vrf_and_vni_map(appliance={appliance})")
    
    url = RestURL.VXLAN_SEGVNIMAP
    
    return applianceGetBySp(url, appliance)


def add_edit_vrf_vni_map(
    appliance: dict,
    vrfid: str,
    vni: int,
    zone_id: int,
    role: int,
) -> dict:
    """
    Add/Edit vrf vni map
    
    Args:
        appliance: Appliance dict object with session
        vrfid: Dynamic key: <vrfId>
        vni: Virtual Network Identifier (VNI Id)
        zone_id: Zone id
        role: Fallback role id
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_vrf_vni_map(appliance, vni=100, zone_id=100)
    """
    logger.debug(f"add_edit_vrf_vni_map(appliance={appliance})")
    
    url = RestURL.VXLAN_SEGVNIMAP
    
    # Build payload with dynamic key
    data = {
        vrfid: {
            "vni": vni,
            "zoneId": zone_id,
            "role": role,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


def get_returns_vxlan_state(
    appliance: dict,
) -> dict:
    """
    Returns the VXLAN state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_vxlan_state(appliance)
    """
    logger.debug(f"get_returns_vxlan_state(appliance={appliance})")
    
    url = RestURL.VXLAN_STATE
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_vxlan(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure vxlan with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_vxlan("<redacted-ip>", config)
    """
    logger.info(f"Configuring vxlan on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_vxlan is a template - customize for your use case")
    return {}

