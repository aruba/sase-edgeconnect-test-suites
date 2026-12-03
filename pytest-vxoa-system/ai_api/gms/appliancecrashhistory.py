"""
REST API functions for appliancecrashhistory

This module provides functions to interact with the Appliancecrashhistory REST API endpoints.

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


def get_method_obsolete(action=None):
    """
    This method is obsolete, no longer support this API

    Endpoint: GET /gms/applianceCrashHistory

    Parameters:
        action (string, optional): if the value is empty it returns all the appliance history otherwise it will send all the crash reports to portal 

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCECRASHHISTORY
    query_params = []
    if action is not None:
        query_params.append(f"action={action}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
