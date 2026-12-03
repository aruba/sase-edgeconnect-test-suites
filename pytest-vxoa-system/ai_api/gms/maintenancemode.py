"""
REST API functions for maintenancemode

This module provides functions to interact with the Maintenancemode REST API endpoints.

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


def get_maintenance_mode():
    """
    Get maintenance mode appliances

    Includes pause orchestration list and suppress alarm list.

    Endpoint: GET /maintenanceMode

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.MAINTENANCEMODE
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_maintenance_mode(action, data, nePks=None):
    """
    Set maintenance mode for appliances

    Endpoint: POST /maintenanceMode

    Parameters:
        action (string, required): Take 'add' or 'remove' as values, which means add appliances identified by nePk list into pause orchestration and/or suppress alarm lists, or remove them from the lists
        nePks (array, optional): NePk list whose orchestration or alarm state would be changed
        data (object, required): Pause Orchestration NePk list and Suppress Alarm list

    Returns:
        Response data and status code
    """
    url = GmsRestURL.MAINTENANCEMODE
    data = {}
    if action is not None:
        data["action"] = action
    if nePks is not None:
        data["nePks"] = nePks
    if data is not None:
        data["data"] = data

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
