"""
REST API functions for syncstate

This module provides functions to interact with the Syncstate REST API endpoints.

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


def get_retrieves_cache():
    """
    Retrieves cache/DB sync state and values.

    Endpoint: GET /cache/syncState

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CACHE_SYNCSTATE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def updates_memory():
    """
    Updates in-memory cache with DB data (resource base/key)

    Endpoint: PUT /cache/syncState

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CACHE_SYNCSTATE
    response = putGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response

