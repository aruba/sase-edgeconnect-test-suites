"""
REST API functions for vrfsnatmaps

This module provides functions to interact with the Vrfsnatmaps REST API endpoints.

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


def gets_inter(nePk, cached):
    """
    Gets Inter-Segment SNAT configurations of selected appliance

    Endpoint: GET /snatMaps

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve config information, usually look like '0.NE'.
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SNATMAPS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

