"""
REST API functions for savechanges

This module provides functions to interact with the Savechanges REST API endpoints.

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


def add_save_configuration(nePks, nePk=None):
    """
    Save the configuration changes in memory to a file for an array of appliances in Orchestrator

    Endpoint: POST /appliance/saveChanges

    Parameters:
        nePk (string, optional): The nePk.
        nePks (array, required): an array of nePks, nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_SAVECHANGES
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
