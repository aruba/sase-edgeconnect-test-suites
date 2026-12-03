"""
REST API functions for linkaggregation

This module provides functions to interact with the Linkaggregation REST API endpoints.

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


def get_all_link_aggregation(nePk, cached):
    """
    Get all link aggregation data on the appliance

    Endpoint: GET /linkAggregation

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve status information
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LINKAGGREGATION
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
