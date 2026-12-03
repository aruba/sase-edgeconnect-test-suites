"""
REST API functions for sessiontimeout

This module provides functions to interact with the Sessiontimeout REST API endpoints.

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


def get_information_auto():
    """
    Returns information of auto logout and max login session

    Endpoint: GET /gms/sessionTimeout

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SESSIONTIMEOUT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_auto_logout(autoLogout, maxSession):
    """
    Update auto logout and max login session

    Endpoint: PUT /gms/sessionTimeout

    Parameters:
        autoLogout (integer, required): max time a user can be idle before user is logged out automatically (1-10080 minutes)
        maxSession (integer, required): max number of concurrent user sessions allowed (5-10000)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_SESSIONTIMEOUT
    data = {}
    if autoLogout is not None:
        data["autoLogout"] = autoLogout
    if maxSession is not None:
        data["maxSession"] = maxSession

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
