"""
REST API functions for gmswizard

This module provides functions to interact with the Gmswizard REST API endpoints.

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


def getgmswizard358():
    """
    Endpoint: GET /gms/wizard

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_WIZARD
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_applies_wizard(autoOpen=None):
    """
    Applies the wizard to an appliance in the background

    Endpoint: POST /gms/wizard

    Parameters:
        autoOpen (boolean, optional): Auto Open GMS Wizard

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_WIZARD
    data = {}
    if autoOpen is not None:
        data["autoOpen"] = autoOpen

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
