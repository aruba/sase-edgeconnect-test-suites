"""
REST API functions for httpscertificate

This module provides functions to interact with the Httpscertificate REST API endpoints.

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


def get_https_certificate(nePk):
    """
    Returns the HTTPS certificate on the specified appliance

    Endpoint: GET /httpsCertificate

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.HTTPSCERTIFICATE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
