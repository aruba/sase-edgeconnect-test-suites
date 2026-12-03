"""
Location REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: location

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_lookup_latitude_longitude_address: Lookup the latitude,longitude of an address
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_lookup_latitude_longitude_address(
) -> dict:
    """
    Lookup the latitude,longitude of an address
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.LOCATION_ADDRESSTOLOCATION
    
    return getGmsRestSession(url)