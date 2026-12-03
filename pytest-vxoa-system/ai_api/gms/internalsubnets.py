"""
REST API functions for internalsubnets

This module provides functions to interact with the Internalsubnets REST API endpoints.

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


def get_internal_subnets():
    """
    Get the internal subnets

    This is the list of internal subnets used to classify internet traffic. Any traffic not matching these internal subnets will be classified as internet traffic. This list will be pushed to appliances.

    Endpoint: GET /gms/internalSubnets2

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_INTERNALSUBNETS2
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_save_internal(ipv4=None, ipv6=None, segmentIpv4=None, segmentIpv6=None, nonDefaultRoutes=None):
    """
    Save internal subnets

    Endpoint: POST /gms/internalSubnets2

    Parameters:
        ipv4 (array, optional)
        ipv6 (array, optional)
        segmentIpv4 (array, optional): vrf segment ipv4 subnet list with format - id:ipv4
        segmentIpv6 (array, optional): vrf segment ipv6 subnet list with format - id:ipv6
        nonDefaultRoutes (boolean, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_INTERNALSUBNETS
    data = {}
    if ipv4 is not None:
        data["ipv4"] = ipv4
    if ipv6 is not None:
        data["ipv6"] = ipv6
    if segmentIpv4 is not None:
        data["segmentIpv4"] = segmentIpv4
    if segmentIpv6 is not None:
        data["segmentIpv6"] = segmentIpv6
    if nonDefaultRoutes is not None:
        data["nonDefaultRoutes"] = nonDefaultRoutes

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
