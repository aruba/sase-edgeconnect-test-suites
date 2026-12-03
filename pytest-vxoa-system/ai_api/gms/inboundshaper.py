"""
REST API functions for inboundshaper

This module provides functions to interact with the Inboundshaper REST API endpoints.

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


def get_inbound_shapers(nePk, cached):
    """
    Get  inbound shapers settings

    Endpoint: GET /inboundShaper

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.INBOUNDSHAPER
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
