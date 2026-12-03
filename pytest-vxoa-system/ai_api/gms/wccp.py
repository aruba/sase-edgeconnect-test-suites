"""
Wccp REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: wccp

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_wccp_service_groups_appliance: Get WCCP service groups settings for the appliance.
    - get_wccp_system_appliance: Get WCCP system settings for the appliance
    - get_wccp_state: Get WCCP state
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


def get_wccp_service_groups_appliance(
) -> dict:
    """
    Get WCCP service groups settings for the appliance.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.WCCP_CONFIG_GROUP
    
    return getGmsRestSession(url)


def get_wccp_system_appliance(
) -> dict:
    """
    Get WCCP system settings for the appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.WCCP_CONFIG_SYSTEM
    
    return getGmsRestSession(url)


def get_wccp_state(
) -> dict:
    """
    Get WCCP state
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.WCCP_STATE
    
    return getGmsRestSession(url)