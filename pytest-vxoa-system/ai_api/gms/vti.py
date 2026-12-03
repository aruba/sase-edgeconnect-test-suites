"""
Vti REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: vti

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_vti_interface_appliance: Get VTI interface configuration on the appliance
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


def get_vti_interface_appliance(
) -> dict:
    """
    Get VTI interface configuration on the appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.VTI
    
    return getGmsRestSession(url)