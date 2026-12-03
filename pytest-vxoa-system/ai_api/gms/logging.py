"""
Logging REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: logging

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_logging_form_appliance_gmsdb: Get logging settings form appliance or gmsdb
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


def get_logging_form_appliance_gmsdb(
) -> dict:
    """
    Get logging settings form appliance or gmsdb
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.LOGGING
    
    return getGmsRestSession(url)