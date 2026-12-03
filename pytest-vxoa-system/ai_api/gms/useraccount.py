"""
REST API functions for useraccount

This module provides functions to interact with the Useraccount REST API endpoints.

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


def get_all_gets_user(nePk, cached):
    """
    Gets all user details and sessions of appliance

    Endpoint: GET /userAccount

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        cached (string, required): 'cached = true' will retrieve the user account details from cache .

    Returns:
        Response data and status code
    """
    url = GmsRestURL.USERACCOUNT
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_gets_password(nePk, cached):
    """
    Gets all Password Settings of appliance

    Endpoint: GET /userAccount/passwordSettings

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        cached (string, required): 'cached = true' will retrieve the user account details from cache .

    Returns:
        Response data and status code
    """
    url = GmsRestURL.USERACCOUNT_PASSWORDSETTINGS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if cached is not None:
        query_params.append(f"cached={cached}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
