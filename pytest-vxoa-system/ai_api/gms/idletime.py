"""
REST API functions for idletime

This module provides functions to interact with the Idletime REST API endpoints.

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


def get_idle_time():
    """
    Clear idle time

    Endpoint: GET /idle/clear

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.IDLE_CLEAR
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_increment_idle():
    """
    Increment idle time

    Endpoint: GET /idle/increment

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.IDLE_INCREMENT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

