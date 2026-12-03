"""
Session REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: session

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_current_sessions: Returns all the current sessions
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


def get_returns_current_sessions(
) -> dict:
    """
    Returns all the current sessions
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.LOGINSESSIONS
    
    return getGmsRestSession(url)