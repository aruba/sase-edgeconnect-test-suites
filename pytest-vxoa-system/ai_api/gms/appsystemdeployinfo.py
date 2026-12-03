"""
REST API functions for appsystemdeployinfo

This module provides functions to interact with the Appsystemdeployinfo REST API endpoints.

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


def get_appliance_system(nePk, cached=None):
    """
    Get Appliance System  Deployment Information

    Endpoint: GET /systemInfo/system

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        cached (boolean, optional): Get data from cache (true) or from appliance (false). If the parameter is not passed, then the default value as true will be considered.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SYSTEMINFO_SYS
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
