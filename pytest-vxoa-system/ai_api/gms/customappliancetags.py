"""
REST API functions for customappliancetags

This module provides functions to interact with the Customappliancetags REST API endpoints.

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


def get_all_gets_users(nePk, cached):
    """
    Gets all users defined entries

    Endpoint: GET /customApplianceTags

    Parameters:
        nePk (string, required): Unique key assigned by Orchestrator to each appliance, for eg: '0.NE'
        cached (boolean, required): Get data from cache (true) or from appliance (false)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CUSTOMAPPLIANCETAGS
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
