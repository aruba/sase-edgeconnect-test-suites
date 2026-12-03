"""
Multicast REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: multicast

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_multicast_config_info_appliance: Get multicast config info on the appliance
    - get_multicast_enabled_info_appliance: Get multicast enabled info on the appliance
    - get_multicast_interface_state_info: Get multicast interface state info on the appliance
    - get_multicast_neighbor_state_info: Get multicast neighbor state  info on the appliance
    - get_multicast_route_state_info: Get multicast route state  info on the appliance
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


def get_multicast_config_info_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Get multicast config info on the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving multicast config for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.MULTICAST_CONFIG}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_multicast_enabled_info_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Get multicast enabled info on the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving multicast enabled status for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.MULTICAST_ENABLE}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_multicast_interface_state_info(ne_pk: str, cached: bool = True) -> dict:
    """
    Get multicast interface state info on the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving multicast interface state for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.MULTICAST_STATE_INTERFACES}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_multicast_neighbor_state_info(ne_pk: str, cached: bool = True) -> dict:
    """
    Get multicast neighbor state info on the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving multicast neighbor state for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.MULTICAST_STATE_NEIGHBORS}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_multicast_route_state_info(ne_pk: str, cached: bool = True) -> dict:
    """
    Get multicast route state info on the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving multicast route state for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.MULTICAST_STATE_ROUTES}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)