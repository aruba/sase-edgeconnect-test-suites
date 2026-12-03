"""
Vxlan REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: vxlan

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_common_vxlan: Returns common VXLAN settings
    - get_returns_vrf_and_vni_map: Returns vrf and vni map
    - get_returns_vxlan_state: Returns the VXLAN state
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


def get_returns_common_vxlan(
) -> dict:
    """
    Returns common VXLAN settings
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.VXLAN_CONFIG
    
    return getGmsRestSession(url)


def get_returns_vrf_and_vni_map(
) -> dict:
    """
    Returns vrf and vni map
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.VXLAN_SEGVNIMAP
    
    return getGmsRestSession(url)


def get_returns_vxlan_state(
) -> dict:
    """
    Returns the VXLAN state
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.VXLAN_STATE
    
    return getGmsRestSession(url)