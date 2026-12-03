"""
Application REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: application

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_bandwidth_stats_about_applications: Returns bandwidth stats about applications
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


def get_returns_bandwidth_stats_about_applications(
) -> dict:
    """
    Returns bandwidth stats about applications
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLICATIONTRENDS
    
    return getGmsRestSession(url)