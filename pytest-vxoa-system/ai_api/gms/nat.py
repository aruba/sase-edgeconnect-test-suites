"""
Nat REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: nat

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_nat_config: Returns all NAT Config
    - get_nat_maps: Get NAT Maps
    - get_returns_nat_pools: Returns all NAT Pools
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


def get_returns_nat_config(
) -> dict:
    """
    Returns all NAT Config
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.NAT
    
    return getGmsRestSession(url)


def get_nat_maps(
) -> dict:
    """
    Get NAT Maps
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.NAT_MAPS
    
    return getGmsRestSession(url)


def get_returns_nat_pools(
) -> dict:
    """
    Returns all NAT Pools
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.NAT_NAT_POOLS
    
    return getGmsRestSession(url)