"""
REST API functions for appliancepreconfig

This module provides functions to interact with the Appliancepreconfig REST API endpoints.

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


def get_preconfigurations(filter=None, preconfigId=None):
    """
    Get preconfigurations

    Endpoint: GET /gms/appliance/preconfiguration

    Parameters:
        filter (string, optional): Any additional filters to be applied. Ex. proto 17 src <redacted-ip>
        preconfigId (integer, optional): The ID of the preconfiguration

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION
    query_params = []
    if filter is not None:
        query_params.append(f"filter={filter}")
    if preconfigId is not None:
        query_params.append(f"preconfigId={preconfigId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_preconfiguration(name, configData, autoApply=None, comment=None, serialNum=None, tag=None):
    """
    Create a preconfiguration

    Endpoint: POST /gms/appliance/preconfiguration

    Parameters:
        name (string, required): Name of preconfiguration
        configData (string, required): Base64 encoded preconfiguration YAML
        autoApply (boolean, optional): Auto-apply on discovery
        comment (string, optional): User provided comment
        serialNum (string, optional): Serial number to match
        tag (string, optional): Tag to match

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> add_preconfiguration(
        ...     name="MyPreconfig",
        ...     configData="base64_encoded_yaml_here",
        ...     autoApply=True,
        ...     comment="Test preconfiguration",
        ...     tag="branch-office"
        ... )
    """
    url = GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION
    
    data = {
        "name": name,
        "configData": configData
    }
    
    if autoApply is not None:
        data["autoApply"] = autoApply
    if comment is not None:
        data["comment"] = comment
    if serialNum is not None:
        data["serialNum"] = serialNum
    if tag is not None:
        data["tag"] = tag
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_preconfiguration_preconfigid(preconfigId):
    """
    Update preconfiguration given by preconfigId

    Endpoint: PUT /gms/appliance/preconfiguration

    Parameters:
        preconfigId (integer, required): The ID of the preconfiguration

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION
    query_params = []
    if preconfigId is not None:
        query_params.append(f"preconfigId={preconfigId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = putGmsRestSession(url, {})
    
    # Validate response
    return response
def delete_one_preconfiguration(preconfigId):
    """
    Delete one preconfiguration

    Endpoint: DELETE /gms/appliance/preconfiguration

    Parameters:
        preconfigId (string, required): The ID of the preconfiguration

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION
    query_params = []
    if preconfigId is not None:
        query_params.append(f"preconfigId={preconfigId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_all_default_preconfiguration():
    """
    Get the default preconfiguration, this contains the template YAML which has all possible configuration items. You will have to base64 decode configData to see the YAML in plain text

    Endpoint: GET /gms/appliance/preconfiguration/default

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_DEFAULT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_first_matching(serial=None, tag=None):
    """
    Get the first matching preconfiguration, matching by serial then tag

    Endpoint: POST /gms/appliance/preconfiguration/findMatch

    Parameters:
        serial (string, optional): Serial number to match on
        tag (string, optional): Tag to match on

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_FINDMATCH
    data = {}
    if serial is not None:
        data["serial"] = serial
    if tag is not None:
        data["tag"] = tag

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_validate_preconfig(name, configData, autoApply=None, comment=None, serialNum=None, tag=None):
    """
    Validate the preconfig given as request body

    Endpoint: POST /gms/appliance/preconfiguration/validate

    Parameters:
        name (string, required): Name of preconfiguration
        configData (string, required): Base64 encoded preconfiguration YAML
        autoApply (boolean, optional): Auto-apply on discovery
        comment (string, optional): User provided comment
        serialNum (string, optional): Serial number to match
        tag (string, optional): Tag to match

    Expected Response Codes:
        200: No response was specified
        400: Preconfiguration isn't valid, response body will give the reason

    Returns:
        Response data and status code
        
    Example:
        >>> add_validate_preconfig(
        ...     name="MyPreconfig",
        ...     configData="base64_encoded_yaml_here",
        ...     tag="branch-office"
        ... )
    """
    url = GmsRestURL.GMS_PRECONFIGURATION_VALIDATION
    
    data = {
        "name": name,
        "configData": configData
    }
    
    if autoApply is not None:
        data["autoApply"] = autoApply
    if comment is not None:
        data["comment"] = comment
    if serialNum is not None:
        data["serialNum"] = serialNum
    if tag is not None:
        data["tag"] = tag
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliance_information(nePk):
    """
    Get the appliance information that is relevant for preconfiguration

    Endpoint: GET /gms/appliance/preconfiguration/appliance

    Parameters:
        nePk (string, required): Appliance ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_APPLIANCE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_apply_preconfiguration_status(preconfigId):
    """
    Get the apply status of a preconfiguration

    Endpoint: GET /gms/appliance/preconfiguration/apply

    Parameters:
        preconfigId (string, required): The ID of the preconfiguration

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE
    query_params = []
    if preconfigId is not None:
        query_params.append(f"preconfigId={preconfigId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_apply_preconfiguration(preconfigId, discoveredId):
    """
    Apply preconfiguration to an already managed appliance

    Endpoint: POST /gms/appliance/preconfiguration/apply/discovered

    Parameters:
        preconfigId (string, required): The ID of the preconfiguration
        discoveredId (string, required): The ID of the target discovered appliance

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE
    query_params = []
    if preconfigId is not None:
        query_params.append(f"preconfigId={preconfigId}")
    if discoveredId is not None:
        query_params.append(f"discoveredId={discoveredId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_apply_preconfiguration(preconfigId, discoveredId):
    """
    Apply preconfiguration to discovered appliance

    Use this API when you want to apply preconfiguration to a discovered appliance (this is an appliance that is in the discovered tab in the UI). Applying will happen in the asynchronously, so poll using GET /gms/appliance/preconfiguration/apply.

    Endpoint: POST /gms/appliance/preconfiguration/apply/discovered

    Parameters:
        preconfigId (string, required): The ID of the preconfiguration
        discoveredId (string, required): The ID of the target discovered appliance

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_PRECONFIGURATION_APPLY_DISCOVERED
    query_params = []
    if preconfigId is not None:
        query_params.append(f"preconfigId={preconfigId}")
    if discoveredId is not None:
        query_params.append(f"discoveredId={discoveredId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response

