"""
REST API functions for bridgegroups

This module provides functions to interact with the Bridgegroups REST API endpoints.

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


def get_bridge_groups(nePk, cached):
    """
    Get bridge groups configuration data on the appliance

    Endpoint: GET /bridgeGroups

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve status information
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.BRIDGE_GROUP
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
