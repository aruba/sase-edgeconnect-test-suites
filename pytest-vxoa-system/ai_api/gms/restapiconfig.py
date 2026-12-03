"""
REST API functions for restapiconfig

This module provides functions to interact with the Restapiconfig REST API endpoints.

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


def get_rest_api():
    """
    Get the REST API config

    Get the REST API config

    Endpoint: GET /restApiConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RESTAPICONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_rest_api(communicateWithApplianceViaPortal):
    """
    Set the REST API config

    Endpoint: POST /restApiConfig

    Parameters:
        communicateWithApplianceViaPortal (boolean, required): the control value of connecting ECOS via portal WebSocket, true means allow connecting ECOS via portal WebSocket, false means disallow

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RESTAPICONFIG
    data = {}
    if communicateWithApplianceViaPortal is not None:
        data["communicateWithApplianceViaPortal"] = communicateWithApplianceViaPortal

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
