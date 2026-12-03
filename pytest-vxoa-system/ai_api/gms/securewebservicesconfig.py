"""
REST API functions for securewebservicesconfig

This module provides functions to interact with the Securewebservicesconfig REST API endpoints.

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


def get_secure_web(nePk):
    """
    Get Secure Web Services Config of an Appliance.

    Endpoint: GET /secureWebServicesConfig

    Parameters:
        nePk (string, required): Appliance nePk

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECUREWEBSERVICESCONFIG
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_url_lookup(urlLookUp):
    """
    Get Url LookUp.

    Endpoint: GET /secureWebServicesConfig/urlLookUp

    Parameters:
        urlLookUp (string, required): Webcc Url/IP Lookup

    Returns:
        Response data and status code
    """
    url = GmsRestURL.SECUREWEBSERVICESCONFIG_URLLOOKUP
    query_params = []
    if urlLookUp is not None:
        query_params.append(f"urlLookUp={urlLookUp}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
