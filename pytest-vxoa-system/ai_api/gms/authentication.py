"""
Authentication REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: authentication

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_authentication_order_and_authorization: Get the authentication order and authorization information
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


def get_authentication_order_and_authorization() -> dict:
    """
    Get the authentication order and authorization information
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving authentication order and authorization information")
    url = GmsRestURL.AUTHRADIUSTACACS
    
    return getGmsRestSession(url)