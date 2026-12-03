"""
Vrrp REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: vrrp

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_list_vrrp_instances_configured: Get a list of VRRP instances configured on the appliance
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


def get_list_vrrp_instances_configured(
) -> dict:
    """
    Get a list of VRRP instances configured on the appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.VRRP
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================
