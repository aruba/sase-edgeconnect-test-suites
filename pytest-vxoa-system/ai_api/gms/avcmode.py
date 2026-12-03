"""
REST API functions for avcmode

This module provides functions to interact with the Avcmode REST API endpoints.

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


def get_orchestrator_avc(nePk=None):
    """
    Returns Orchestrator avc Mode

    Endpoint: GET /avcMode

    Parameters:
        nePk (string, optional): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.AVCMODE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
