"""
REST API functions for applicationgroup

This module provides functions to interact with the Applicationgroup REST API endpoints.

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


def get_all_built_user():
    """
    Get all built-in and user-defined applications

    The schema shows a single application group object

    Endpoint: GET /application

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_built_applications():
    """
    Get all built-in applications from all appliance

    Endpoint: GET /application/builtin

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATION_GROUP
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_userdefined_applications():
    """
    Get all userDefined applications from all appliance

    Endpoint: GET /application/userDefined

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATION_USERDEFINED
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_user_application(nePk, cached):
    """
    Get all user-defined application group on appliance

    Endpoint: GET /application/userDefinedConfig

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve status information
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATION_USERDEFINEDCONFIG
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
def get_all_applicationgroups_appliance(nePk, cached):
    """
    Get all applicationGroups on a appliance

    Endpoint: GET /applicationGroups

    Parameters:
        nePk (string, required): Internal Id of the appliance from which you want to retrieve status information
        cached (boolean, required): Get data from cache (true) or from appliance (false).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLICATIONGROUPS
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
