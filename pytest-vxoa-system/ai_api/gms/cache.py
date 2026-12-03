"""
Cache REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: cache

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_built_applications: Get all built in applications
    - get_user_applications: Gets the user applications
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


def get_built_applications(
) -> dict:
    """
    Get all built in applications
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CACHE_BUILTINAPPS
    
    return getGmsRestSession(url)


def get_user_applications(
) -> dict:
    """
    Gets the user applications
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.CACHE_USERAPPS
    
    return getGmsRestSession(url)