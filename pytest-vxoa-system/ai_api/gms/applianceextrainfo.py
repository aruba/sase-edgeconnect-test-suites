"""
REST API functions for applianceextrainfo

This module provides functions to interact with the Applianceextrainfo REST API endpoints.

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


def delete_extra_information(nePk):
    """
    Delete the extra information of an appliance

    Endpoint: DELETE /appliance/extraInfo

    Parameters:
        nePk (string, required): The nePk of the appliance

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_EXTRAINFO_NEPK
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_extra_information(nePk):
    """
    Get the extra information of an appliance

    Endpoint: GET /appliance/extraInfo

    Parameters:
        nePk (string, required): The nePk of the appliance

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_EXTRAINFO_NEPK
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_saves_extra(nePk, location, contact=None, overlaySettings=None):
    """
    Saves the extra information for the appliance

    Endpoint: POST /appliance/extraInfo

    Parameters:
        nePk (string, required): The nePk of the appliance
        contact (object, optional): The contact information for the appliance
        location (object, required): The location of the appliance
        overlaySettings (object, optional): Appliance specific overlay settings

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_EXTRAINFO_NEPK
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if contact is not None:
        data["contact"] = contact
    if location is not None:
        data["location"] = location
    if overlaySettings is not None:
        data["overlaySettings"] = overlaySettings

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
