"""
REST API functions for interfacestate

This module provides functions to interact with the Interfacestate REST API endpoints.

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


def get_node_configuration(cached, nePk):
    """
    Get node configuration data from Orchestrator database or from the specified appliance.

    Endpoint: GET /interfaceState

    Parameters:
        cached (boolean, required): True means to get data from Orchestrator database, and false means to get data from appliance.
        nePk (string, required): The node Id of the appliance.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.INTERFACESTATE_NEPK
    query_params = []
    if cached is not None:
        query_params.append(f"cached={cached}")
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
