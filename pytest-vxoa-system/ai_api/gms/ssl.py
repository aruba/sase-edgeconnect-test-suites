"""
Ssl REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: ssl

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_ssl_certificates_appliance: Get all SSL certificates on the appliance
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


def get_ssl_certificates_appliance(
) -> dict:
    """
    Get all SSL certificates on the appliance
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.SSL
    
    return getGmsRestSession(url)