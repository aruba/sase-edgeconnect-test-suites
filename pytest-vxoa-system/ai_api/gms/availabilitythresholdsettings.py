"""
REST API functions for availabilitythresholdsettings

This module provides functions to interact with the Availabilitythresholdsettings REST API endpoints.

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


def get_availability_threshold():
    """
    Get availability threshold settings

    This operation is used to retrieve Availability Threshold Settings.

    Endpoint: GET /stats/config/availabilityThreshold

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_CONFIG_AVAILABILITYTHRESHOLD
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_availability_threshold(threshold_settings):
    """
    Set availability threshold settings

    This operation is used to set availability threshold settings.

    Endpoint: POST /stats/config/availabilityThreshold

    Parameters:
        threshold_settings (dict, required): availabilityThresholdSettings object containing:
            - overlayAvailability (dict): Threshold limits for overlay availability
            - networkRoleAvailability (dict): Threshold limits for network role availability
            - interfaceAvailability (dict): Threshold limits for interface availability
            - reachability (dict): Threshold limits for reachability
            - underlayAvailability (dict): Threshold limits for underlay availability
            Each dict contains limits with error/warning threshold values

    Expected Response Codes:
        201: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> settings = {
        ...     "overlayAvailability": {"errorThreshold": 80, "warningThreshold": 90},
        ...     "networkRoleAvailability": {"errorThreshold": 75, "warningThreshold": 85},
        ...     "interfaceAvailability": {"errorThreshold": 80, "warningThreshold": 90}
        ... }
        >>> update_availability_threshold(settings)
    """
    url = GmsRestURL.STATS_CONFIG_AVAILABILITYTHRESHOLD
    response = postGmsRestSession(url, threshold_settings)
    
    # Validate response
    # Expected success codes: 201
    return response

