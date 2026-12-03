"""
Tca REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: tca

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_system_threshold_crossing_alerts: Get system threshold crossing alerts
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


def get_system_threshold_crossing_alerts(
) -> dict:
    """
    Get system threshold crossing alerts
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TCA
    
    return getGmsRestSession(url)