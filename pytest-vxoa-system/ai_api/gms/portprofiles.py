"""
REST API functions for portprofiles

This module provides functions to interact with the Portprofiles REST API endpoints.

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


def delete_deployment_profile(id):
    """
    Delete a Deployment Profile template matching the id

    Endpoint: DELETE /portProfiles/config

    Parameters:
        id (string, required): System generated unique identifier for the Deployment Profile

    Returns:
        Response data and status code
    """
    url = GmsRestURL.PORTPROFILES_CONFIGP
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_deployment_profile(id=None):
    """
    Get a Deployment Profile template matching the id

    Endpoint: GET /portProfiles/config

    Parameters:
        id (string, optional): System generated unique identifier for the Deployment Profile

    Returns:
        Response data and status code
    """
    url = GmsRestURL.PORTPROFILES_CONFIGP
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def create_deployment_profile(name, profile_id=None, config=None):
    """
    Create a new Deployment Profile template

    Endpoint: POST /portProfiles/config

    Parameters:
        name (string, required): Profile name
        profile_id (string, optional): Profile ID
        config (dict, optional): Port profiles configuration object

    Request Body Schema:
        {
            "id": string (optional),
            "name": string (required),
            "config": portProfilesConfig object (optional)
        }

    Example:
        create_deployment_profile(
            name="MyProfile",
            profile_id="profile_001",
            config={"port": 8080, "protocol": "https"}
        )

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.PORTPROFILES_CONFIGP
    
    data = {"name": name}
    if profile_id is not None:
        data["id"] = profile_id
    if config is not None:
        data["config"] = config
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_deployment_profile(id, id, name, config=None):
    """
    Update a Deployment Profile template matching the id

    Endpoint: PUT /portProfiles/config

    Parameters:
        id (string, required): System generated unique identifier for the Deployment Profile
        config (object, optional)
        id (string, required): System generated unique identifier for the Deployment Profile, leave empty or null when creating new Deployment Profile template
        name (string, required): Deployment Profile template name

    Returns:
        Response data and status code
    """
    url = GmsRestURL.PORTPROFILES_CONFIGP
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if config is not None:
        data["config"] = config
    if id is not None:
        data["id"] = id
    if name is not None:
        data["name"] = name

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def get_if_interface_label_is_in_use_by_any_existing_deployment_profiles_status(id, side):
    """
    Check if an interface label is in use by any of the existing deployment profiles

    Endpoint: GET /portProfiles/isLabelInUse

    Parameters:
        id (string, required): Unique id for interface label
        side (string, required): Enum to donate LAN/WAN side label. Valid values (lan or wan)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.PORTPROFILES_ISLABELINUSE
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if side is not None:
        query_params.append(f"side={side}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
