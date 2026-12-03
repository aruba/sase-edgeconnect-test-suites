"""
Loopback REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: loopback

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_loopback_interface_appliance: Get loopback interface configuration on the appliance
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


def get_loopback_interface_appliance(
) -> dict:
    """
    Get loopback interface configuration on the appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.VIRTUALIF_LOOPBACK
    
    return getGmsRestSession(url)