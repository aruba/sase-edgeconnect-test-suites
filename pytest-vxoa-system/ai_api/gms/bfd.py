"""
Bfd REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: bfd

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_bfd_global_level: Get appliance BFD global level configuration data for specific VRF.
    - get_appliance_bfd_state_vrfs: Get appliance BFD state information for all VRFs.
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


def get_appliance_bfd_global_level(
) -> dict:
    """
    Get appliance BFD global level configuration data for specific VRF.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.BFD_CONFIG_VRFS
    
    return getGmsRestSession(url)


def get_appliance_bfd_state_vrfs(
) -> dict:
    """
    Get appliance BFD state information for all VRFs.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.BFD_STATE_VRFS
    
    return getGmsRestSession(url)