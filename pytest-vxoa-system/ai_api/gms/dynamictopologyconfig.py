"""
REST API functions for dynamictopologyconfig

This module provides functions to interact with the Dynamictopologyconfig REST API endpoints.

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


def get_configuration_dynamic():
    """
    Returns the configuration for the dynamic topology tab.

    Endpoint: GET /gms/dynamicTopologyConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_DYNAMICTOPOLOGYCONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def updates_dynamic(username):
    """
    Updates the dynamic topology configuration for the given user

    Endpoint: POST /gms/dynamicTopologyConfig

    Parameters:
        username (object, required): 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_DYNAMICTOPOLOGYCONFIG
    data = {}
    if username is not None:
        data["username"] = username

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response

