"""
Vrf Zones Map REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: vrfZonesMap

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_vrf_firewall_zones_map: Returns vrf firewall zones map
    - add_edit_vrf_firewall_zones: Add/Edit vrf firewall zones map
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


def get_returns_vrf_firewall_zones_map(
    appliance: dict,
) -> dict:
    """
    Returns vrf firewall zones map
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_vrf_firewall_zones_map(appliance)
    """
    logger.debug(f"get_returns_vrf_firewall_zones_map(appliance={appliance})")
    
    url = RestURL.VRF_ZONES_MAP
    
    return applianceGetBySp(url, appliance)


def add_edit_vrf_firewall_zones(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Add/Edit vrf firewall zones map
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_vrf_firewall_zones(appliance)
    """
    logger.debug(f"add_edit_vrf_firewall_zones(appliance={appliance})")
    
    url = RestURL.VRF_ZONES_MAP
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def get_vrf_zones_map(appliance: dict) -> dict:
    """
    Get VRF firewall zones mapping.
    
    Args:
        appliance: Appliance dict object with session
    
    Returns:
        dict: VRF to firewall zones map
    
    Example:
        >>> zones_map = get_vrf_zones_map(appliance)
    """
    logger.info("Getting VRF zones map")
    return get_returns_vrf_firewall_zones_map(appliance)


def update_vrf_zones_mapping(appliance: dict, mapping_data: dict) -> dict:
    """
    Update VRF firewall zones mapping.
    
    Args:
        appliance: Appliance dict object with session
        mapping_data: VRF to zones mapping
    
    Returns:
        dict: API response
    
    Example:
        >>> mapping = {"vrf0": {"zone": 1}}
        >>> result = update_vrf_zones_mapping(appliance, mapping)
    """
    logger.info("Updating VRF zones map")
    return add_edit_vrf_firewall_zones(appliance, data=mapping_data)

