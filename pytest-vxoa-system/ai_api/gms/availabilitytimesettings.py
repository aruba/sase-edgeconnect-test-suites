"""
REST API functions for availabilitytimesettings

This module provides functions to interact with the Availabilitytimesettings REST API endpoints.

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


def update_availability_time(nePks):
    """
    Get availability time settings for provided appliance ids(NePk)

    Endpoint: POST /stats/config/applianceBusinessHours/get

    Parameters:
        nePks (list, required): Array of appliance IDs in Orchestrator
                                Example: ["1.NE", "2.NE", "3.NE"]

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> nePks = ["1.NE", "2.NE"]
        >>> update_availability_time(nePks)
    """
    url = GmsRestURL.STATS_CONFIG_APPLIANCEBUSINESSHOURS_GET
    
    data = {
        "nePks": nePks
    }
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_availability_time(business_hour_configs):
    """
    Post availability time settings for appliances

    Endpoint: POST /stats/config/applianceBusinessHours

    Parameters:
        business_hour_configs (list, required): Array of applianceBusinessHourConfig objects
            Each object defines business hours for an appliance

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> configs = [
        ...     {
        ...         \"nePk\": \"1.NE\",
        ...         \"businessHours\": {
        ...             \"monday\": {\"start\": \"08:00\", \"end\": \"17:00\"},
        ...             \"tuesday\": {\"start\": \"08:00\", \"end\": \"17:00\"}
        ...         }
        ...     }
        ... ]
        >>> add_availability_time(configs)
    """
    url = GmsRestURL.STATS_CONFIG_APPLIANCEBUSINESSHOURS
    response = postGmsRestSession(url, business_hour_configs)
    
    # Validate response
    # Expected success codes: 200
    return response
    
    # Validate response
    # Expected success codes: 200
    return response

