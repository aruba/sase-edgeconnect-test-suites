"""
REST API functions for peerpriority

This module provides functions to interact with the Peerpriority REST API endpoints.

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


def get_all_peer_priority(nePk, cached):
    """
    Get all peer priority data on the appliance

    Endpoint: GET /appliance/peerPriorityList

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve status information
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_PEERPRIORITYLIST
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
