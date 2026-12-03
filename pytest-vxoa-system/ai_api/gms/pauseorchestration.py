"""
REST API functions for pauseorchestration

This module provides functions to interact with the Pauseorchestration REST API endpoints.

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


def get_all_appliances_nepks():
    """
    Get all appliances' nePks which are paused from orchestration

    Get all appliances' nePks which are paused from orchestration

    Endpoint: GET /pauseOrchestration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.PAUSEORCHESTRATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_appliances_nepks(ne_pks):
    """
    Set all appliances' nePks which are intended to be paused from orchestration

    Set all appliances' nePks which are intended to be paused from orchestration

    Endpoint: POST /pauseOrchestration

    Parameters:
        ne_pks (list): Array of appliance nePks (e.g., ["0.NE", "1.NE"])

    Request Body Schema:
        Array of strings - appliance nePks
        Example: ["0.NE", "1.NE", "2.NE"]

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.PAUSEORCHESTRATION
    response = postGmsRestSession(url, ne_pks)
    
    # Validate response
    # Expected success codes: 200
    return response

