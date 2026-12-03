"""
REST API functions for configurationlimit

This module provides functions to interact with the Configurationlimit REST API endpoints.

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


def get_configuration_limit(nePk):
    """
    Get configuration limit data from the specified appliance.

    Endpoint: GET /configurationLimit

    Parameters:
        nePk (string, required): The node Id of the appliance.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.CONFIGURATIONLIMIT
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
