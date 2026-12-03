"""
REST API functions for trafficbehaviormode

This module provides functions to interact with the Trafficbehaviormode REST API endpoints.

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


def get_traffic_behavior(nePk):
    """
    Return traffic behavior mode

    Endpoint: GET /trafficBehaviorMode

    Parameters:
        nePk (string, required): Appliance ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.TRAFFICBEHAVIORMODE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
