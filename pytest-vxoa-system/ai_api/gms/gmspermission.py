"""
REST API functions for gmspermission

This module provides functions to interact with the Gmspermission REST API endpoints.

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


def get_permission_read(userID):
    """
    Get the permission (read-write/read-only) of the user specified in userId

    Endpoint: GET /gms/permissions

    Parameters:
        userID (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_PERMISSIONS
    query_params = []
    if userID is not None:
        query_params.append(f"userID={userID}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
