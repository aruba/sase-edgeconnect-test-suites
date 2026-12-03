"""
REST API functions for netflow

This module provides functions to interact with the Netflow REST API endpoints.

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


def get_flow_export(nePk, cached):
    """
    Get flow export data from appliance or gmsdb

    Endpoint: GET /netFlow

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually looks like '0.NE'.
        cached (boolean, required): If true, get data from gmsdb, otherwise get from appliance.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NETFLOW_APPLIANCE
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
