"""
REST API functions for dnsproxy

This module provides functions to interact with the Dnsproxy REST API endpoints.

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


def get_dns_proxy(nePk, cached):
    """
    Get the DNS proxy config

    Endpoint: GET /dnsProxy/config

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DNS_PROXY_CONFIG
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
