"""
REST API functions for topologyconfig

This module provides functions to interact with the Topologyconfig REST API endpoints.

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


def get_configuration_topology():
    """
    Returns the configuration for the topology tab. The key in the configuration will be the username.

    Endpoint: GET /gms/topologyConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def updates_topology(user_preferences):
    """
    Updates the topology configuration for the given user

    Endpoint: POST /gms/topologyConfig

    Parameters:
        user_preferences (dict, required): User-specific topology preferences

    Request Body Schema:
        {
            "<username>": {
                "panx": string (e.g., "10px"),
                "pany": string (e.g., "10px"),
                "zoomLevel": number
            }
        }

    Example:
        updates_topology({
            "john.doe": {
                "panx": "100px",
                "pany": "50px",
                "zoomLevel": 1.5
            }
        })

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG
    response = postGmsRestSession(url, user_preferences)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_topology_info(tunnelType, nePk=None):
    """
    Returns topology info in csv format.

    Endpoint: GET /gms/topologyConfig/export

    Parameters:
        nePk (string, optional): nePk of the appliance, 'all' means all appliances
        tunnelType (string, required): The type of tunnel you want to retrieve the topology details for. 'all' means all types of tunnel

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG_EXPORT
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if tunnelType is not None:
        query_params.append(f"tunnelType={tunnelType}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_topology_info(ne_pks):
    """
    Returns topology info in csv format.

    Endpoint: POST /gms/topologyConfig/export

    Parameters:
        ne_pks (list, required): List of appliance IDs (nePks)

    Request Body Schema:
        {
            "nePks": [
                string,
                string,
                ...
            ]
        }

    Example:
        add_topology_info(["0.NE", "1.NE", "2.NE"])

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG_EXPORT
    data = {"nePks": ne_pks}
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_overlay_tunnel():
    """
    Returns overlay tunnel's topology info for given nePks in csv format.

    Endpoint: POST /gms/topologyConfig/export/overlay

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG_EXPORT_OVERLAY
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_passthrough_tunnel():
    """
    Returns passthrough tunnel's topology info for given nePks in csv format.

    Endpoint: POST /gms/topologyConfig/export/passthrough

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG_EXPORT_PASSTHROUGH
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_underlay_tunnel():
    """
    Returns underlay tunnel's topology info for given nePks in csv format.

    Endpoint: POST /gms/topologyConfig/export/underlay

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG_EXPORT_UNDERLAY
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def linkinfo353(overlayId):
    """
    Endpoint: GET /gms/topologyConfig/linkInfo

    Parameters:
        overlayId (string, required): Overlay ID

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG_LINKINFOC
    query_params = []
    if overlayId is not None:
        query_params.append(f"overlayId={overlayId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_map_image(default=None):
    """
    Update the map image

    Endpoint: POST /gms/topologyConfig/map

    Parameters:
        default (object, optional): The key should always be 'default', because the map image is stored under default only.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_TOPOLOGYCONFIG_MAP
    data = {}
    if default is not None:
        data["default"] = default

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
