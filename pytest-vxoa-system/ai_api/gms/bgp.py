"""
Bgp REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: bgp

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_vrf_neighbors: Get all vrf neighbors configuration data for a specific appliance
    - get_vrf_bgp_system: Get All vrf BGP system configuration data for a specific appliance
    - get_specific_neighbor: Get specific neighbor configuration data for a specific appliance
    - get_bgp_system: Get BGP system configuration data for a specific appliance
    - get_vrf_bgp_state: Get all vrf bgp state details for a specific appliance
    - get_specific_appliance_bgp_state: Get specific appliance bgp state details with optional filtering
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_vrf_neighbors(nePk: str, fromGms: bool = False) -> dict:
    """
    Get all vrf neighbors configuration data.
    
    Args:
        nePk: neId of the appliance
        fromGms: Get data from cache (True) or from appliance (False)
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving VRF BGP neighbors configuration for appliance {nePk} (fromGms={fromGms})")
    url = f"{GmsRestURL.BGP_CONFIG_ALL_VRFS_NEIGHBOR}?nePk={nePk}&fromGms={str(fromGms).lower()}"
    
    return getGmsRestSession(url)


def get_vrf_bgp_system(nePk: str, fromGms: bool = False) -> dict:
    """
    Get All vrf BGP system configuration data.
    
    Args:
        nePk: neId of the appliance
        fromGms: Get data from cache (True) or from appliance (False)
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving VRF BGP system configuration for appliance {nePk} (fromGms={fromGms})")
    url = f"{GmsRestURL.BGP_CONFIG_ALLVRFS_SYSTEM}?nePk={nePk}&fromGms={str(fromGms).lower()}"
    
    return getGmsRestSession(url)


def get_specific_neighbor(nePk: str, fromGms: bool = False) -> dict:
    """
    Get specific neighbor configuration data.
    
    Args:
        nePk: neId of the appliance
        fromGms: Get data from cache (True) or from appliance (False)
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving neighbor configuration for appliance {nePk} (fromGms={fromGms})")
    url = f"{GmsRestURL.BGP_CONFIG_NEIGHBOR}?nePk={nePk}&fromGms={str(fromGms).lower()}"
    
    return getGmsRestSession(url)


def get_bgp_system(nePk: str, fromGms: bool = False) -> dict:
    """
    Get BGP system configuration data.
    
    Args:
        nePk: neId of the appliance
        fromGms: Get data from cache (True) or from appliance (False)
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving BGP system configuration for appliance {nePk} (fromGms={fromGms})")
    url = f"{GmsRestURL.BGPCONFIG}?nePk={nePk}&fromGms={str(fromGms).lower()}"
    
    return getGmsRestSession(url)


def get_vrf_bgp_state(nePk: str, fromGms: Optional[bool] = None) -> dict:
    """
    Get all vrf bgp state details.
    
    Args:
        nePk: neId of the appliance
        fromGms: If True, get data from Orchestrator; if False, get from appliance (optional)
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving VRF BGP state details for appliance {nePk}")
    url = GmsRestURL.BGP_STATE_ALL_VRFS % nePk
    if fromGms is not None:
        url = f"{url}&fromGms={str(fromGms).lower()}"
    
    return getGmsRestSession(url)


def get_specific_appliance_bgp_state(nePk: str, cached: Optional[bool] = None, vrfId: Optional[str] = None) -> dict:
    """
    Get specific appliance bgp state details.
    
    Args:
        nePk: neId of the appliance
        cached: Get the data from Orchestrator database (optional)
        vrfId: Provide the segment ID if applicable (optional)
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving BGP state for appliance {nePk}")
    url = f"{GmsRestURL.BGP_STATE}?nePk={nePk}"
    if cached is not None:
        url += f"&cached={str(cached).lower()}"
    if vrfId is not None:
        url += f"&vrfId={vrfId}"
    
    return getGmsRestSession(url)