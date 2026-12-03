"""
REST API functions for rbacdebugabilityrestapis

This module provides functions to interact with the Rbacdebugabilityrestapis REST API endpoints.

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


def get_all_debugability_rest(method=None):
    """
    Get all debugability rest endpoints.

    Endpoint: GET /rbac/allowedRestApis

    Parameters:
        method (string, optional): Allowed HTTP methods are GET, POST, PUT, DELETE. If no method is specified, the response will include endpoints for all methods.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ALLOWEDRESTAPIS
    query_params = []
    if method is not None:
        query_params.append(f"method={method}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
