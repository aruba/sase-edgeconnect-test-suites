"""
REST API functions for ipallowlist

This module provides functions to interact with the Ipallowlist REST API endpoints.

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


def get_ip_addresses():
    """
    Get the IP addresses of the dropped requests to this server

    The IP addresses of the dropped requests on this server

    Endpoint: GET /gms/ipAllowList/drops

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_IPALLOWLIST_DROPS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_external_ip():
    """
    Get the external IP/mask allow list

    This is the list of external subnet addresses allowed to access this server.

    Endpoint: GET /gms/ipAllowList/external

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_IPALLOWLIST_EXTERNAL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_external_ip(ip_whitelist):
    """
    Set the external IP/mask allow list

    This is the list of external subnet addresses allowed to access this server.

    Endpoint: POST /gms/ipAllowList/external

    Parameters:
        ip_whitelist (list, required): Array of IpWhitelist objects:
            [
                {
                    "subnet": string (required) - The subnet address allowed to access this server,
                    "comment": string (required) - The comment for the subnet address
                }
            ]

    Expected Response Codes:
        200: No response was specified

    Example:
        whitelist = [
            {"subnet": "<redacted-ip>/24", "comment": "Office network"},
            {"subnet": "<redacted-ip>/8", "comment": "Internal network"}
        ]
        add_external_ip(whitelist)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_IPALLOWLIST_EXTERNAL
    response = postGmsRestSession(url, ip_whitelist)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_value_use():
    """
    Retrieve the value of Use scoket IP.

    Retrieve the value of Use scoket IP.

    Endpoint: GET /gms/ipAllowList/useSocketIP

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_IPALLOWLIST_USESOCKETIP
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_boolean_value(Use_socket_IP_address):
    """
    Set the boolean value of Use Socket Ip

    Endpoint: POST /gms/ipAllowList/useSocketIP

    Parameters:
        Use_socket_IP_address (boolean, required): Set the boolean value of Use Socket Ip

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_IPALLOWLIST_USESOCKETIP
    data = {}
    if Use_socket_IP_address is not None:
        data["Use_socket_IP_address"] = Use_socket_IP_address

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
