"""
REST API functions for modelspec

This module provides functions to interact with the Modelspec REST API endpoints.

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


def post_modelSpec(partNums, searchKeys):
    """
    Get model spec of an Appliance

    Endpoint: POST /modelSpec

    Parameters:
        partNums (array, required): 
            Array of any
        searchKeys (array, required): 
            Array of any

    Expected Response Codes:
        200: 

    Returns:
        Response data and status code
    """
    url = GmsRestURL.MODELSPEC
    data = {}
    if partNums is not None:
        data["partNums"] = partNums
    if searchKeys is not None:
        data["searchKeys"] = searchKeys

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def post_modelSpec_portList(partNums):
    """
    Get port list of an Appliance

    Endpoint: POST /modelSpec/portList

    Parameters:
        partNums (array, required): 
            Array of any

    Expected Response Codes:
        200: 

    Returns:
        Response data and status code
    """
    url = GmsRestURL.MODELSPEC_PORTLIST
    data = {}
    if partNums is not None:
        data["partNums"] = partNums

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response

