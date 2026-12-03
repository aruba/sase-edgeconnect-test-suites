"""
REST API functions for applianceresync

This module provides functions to interact with the Applianceresync REST API endpoints.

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


def add_synchronize_list(nePks):
    """
    Synchronize a list of appliances.

    Endpoint: POST /applianceResync

    Parameters:
        nePks (array, required): Array of appliance keys, for eg: ['0.NE','1.NE']

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_RESYNC
    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
