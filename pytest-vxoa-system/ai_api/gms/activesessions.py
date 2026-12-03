"""
REST API functions for activesessions

This module provides functions to interact with the Activesessions REST API endpoints.

Auto-generated from OpenAPI specification
"""

from typing import Optional, Dict, Any, Union
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)
from api.common.http_exceptions import EnhancedHTTPException
import logging

logger = logging.getLogger(__name__)


def get_all_active_sessions():
    """
    Returns all the current active sessions

    Endpoint: GET /session/activeSessions

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SESSION_ACTIVESESSIONS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_certain_sessions(sessions):
    """
    Delete certain sessions

    Endpoint: POST /session/activeSessions/delete

    Parameters:
        sessions (list, required): Array of activeSessionsItems objects
            Each object contains:
            - username (string, required)
            - remote_host (string): IP address
            - type (string): Protocol (web, ssh, etc.)
            - login_time (integer): EPOCH time in seconds
            - idle_time (integer): Idle duration in seconds
            - roles (string): User roles

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> sessions = [{
        ...     "username": "admin",
        ...     "remote_host": "<redacted-ip>",
        ...     "type": "web",
        ...     "login_time": 1609459200,
        ...     "idle_time": 300,
        ...     "roles": "admin"
        ... }]
        >>> add_certain_sessions(sessions)
    """
    url = GmsRestURL.SESSION_ACTIVESESSIONS_DELETES
    response = postGmsRestSession(url, sessions)
    
    # Validate response
    # Expected success codes: 200
    return response

