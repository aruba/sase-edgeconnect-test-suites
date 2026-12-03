"""
REST API functions for saasoptimization

This module provides functions to interact with the Saasoptimization REST API endpoints.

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


def get_saas_optimization(nePk, cached):
    """
    Get SaaS Optimization configuration information for appliance

    Endpoint: GET /cloudApplications/config

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDAPPLICATIONS_CONFIG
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
def is_monitor_enabled(nePk, cached):
    """
    Get reachability/RTT values for SaaS App subnets enabled for advertisement

    Endpoint: GET /cloudApplications/monitor

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CLOUDAPPLICATIONS_MONITOR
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

