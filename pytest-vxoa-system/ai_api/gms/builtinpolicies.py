"""
REST API functions for builtinpolicies

This module provides functions to interact with the Builtinpolicies REST API endpoints.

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


def get_built_policy(nePk):
    """
    Get built-in policy information

    Endpoint: GET /saMap

    Parameters:
        nePk (string, required): Appliance nePk

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BUILT_IN_POLICY
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
