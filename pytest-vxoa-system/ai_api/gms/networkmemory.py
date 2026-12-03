"""
REST API functions for networkmemory

This module provides functions to interact with the Networkmemory REST API endpoints.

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


def add_erase_network(erase, nePks):
    """
    Erase Network Memory on one or more appliances.

    Endpoint: POST /networkMemory

    Parameters:
        erase (boolean, required): Should be always true, if you want to erase NM
        nePks (array, required): Array of appliance keys, for eg: ['0.NE','1.NE']

    Returns:
        Response data and status code
    """
    url = GmsRestURL.NETWORKMEMORY
    data = {}
    if erase is not None:
        data["erase"] = erase
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
