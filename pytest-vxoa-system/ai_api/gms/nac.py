"""
Nac REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: nac

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - list_nac_security_configurations_appliance: Lists the NAC Security Configurations of an appliance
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


def list_nac_security_configurations_appliance(
) -> dict:
    """
    Lists the NAC Security Configurations of an appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.NAC
    
    return getGmsRestSession(url)