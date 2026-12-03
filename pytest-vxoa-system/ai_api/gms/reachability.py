"""
Reachability REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: reachability

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_reachability_status_appliance: Get the reachability status from the appliance
    - get_reachability_status_orchestrator: Get the reachability status from the Orchestrator
    - get_reachability_status_orchestrator_get: Get the reachability status from the Orchestrator
    - get_reachability_status_appliances_orchestrator: Get the reachability status for all appliances from the Orchestrator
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


def get_reachability_status_appliance(
) -> dict:
    """
    Get the reachability status from the appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REACHABILITY_APPLIANCE
    
    return getGmsRestSession(url)


def get_reachability_status_orchestrator(
) -> dict:
    """
    Get the reachability status from the Orchestrator
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REACHABILITY_GMS
    
    return getGmsRestSession(url)


def get_reachability_status_orchestrator_get(
) -> dict:
    """
    Get the reachability status from the Orchestrator
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REACHABILITY_GMS2
    
    return getGmsRestSession(url)


def get_reachability_status_appliances_orchestrator(
) -> dict:
    """
    Get the reachability status for all appliances from the Orchestrator
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REACHABILITY_GMS2_APPLIANCESREACHABILITY
    
    return getGmsRestSession(url)