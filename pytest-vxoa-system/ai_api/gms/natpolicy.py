"""
REST API functions for natpolicy

This module provides functions to interact with the Natpolicy REST API endpoints.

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


def get_all_nat_inbound(nePk, cached):
    """
    Get NAT all inbound/outbound settings

    Endpoint: GET /natAll

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually looks like '0.NE'.
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NATALL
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
def get_nat_policy(nePk, cached):
    """
    Get NAT policy settings

    Endpoint: GET /natMaps

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually looks like '0.NE'.
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NATMAPS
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
def get_dynamic_nat(nePk, cached):
    """
    Get dynamic NAT rules settings

    Endpoint: GET /natMapsDynamic

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually looks like '0.NE'.
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NAT_MAP_DYNAMIC_NEID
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
