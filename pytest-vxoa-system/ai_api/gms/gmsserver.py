"""
REST API functions for gmsserver

This module provides functions to interact with the Gmsserver REST API endpoints.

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


def get_orchestrator_versions():
    """
    Returns available orchestrator versions

    Endpoint: GET /gms/versions

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_VERSIONS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchestrator_operating():
    """
    Returns Orchestrator Operating system type 

    Endpoint: GET /gmsOperatingSystem

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSOPERATINGSYSTEMO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchestrator_disk():
    """
    Returns Orchestrator Disk Space notification boolean flag value

    Endpoint: GET /gmsOperatingSystem/diskSpaceFull

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSOPERATINGSYSTEM_DISKSPACEFULL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_orchestrator_disk(description=None, isDismissed=None):
    """
    Update Orchestrator Disk Space notification boolean flag value

    Endpoint: PUT /gmsOperatingSystem/diskSpaceFull

    Parameters:
        description (string, optional)
        isDismissed (boolean, optional): Disk Space Info notify flag

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSOPERATINGSYSTEM_DISKSPACEFULL
    data = {}
    if description is not None:
        data["description"] = description
    if isDismissed is not None:
        data["isDismissed"] = isDismissed

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def get_orchestrator_root():
    """
    Returns Orchestrator Root Password Changed notification boolean flag value

    Endpoint: GET /gmsOperatingSystem/root/passwordChanged

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSOPERATINGSYSTEM_ROOT_PASSWORDCHANGED
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_orchestrator_root(passwordChanged=None):
    """
    Update Orchestrator Root Password Changed notification boolean flag value

    Endpoint: POST /gmsOperatingSystem/root/passwordChanged

    Parameters:
        passwordChanged (boolean, optional): Root password Info notify flag

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSOPERATINGSYSTEM_ROOT_PASSWORDCHANGED
    data = {}
    if passwordChanged is not None:
        data["passwordChanged"] = passwordChanged

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_orchestrator_server():
    """
    Returns orchestrator server brief information such as up time, release, timeZone, container mode etc...

    Endpoint: GET /gmsserver/briefInfo

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSERVER_BRIEFINFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_hello_message():
    """
    Returns hello message.

    Endpoint: GET /gmsserver/hello

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSERVER_HELLO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchestrator_server():
    """
    Returns orchestrator server information such as used disk space, hostname,release etc...

    Endpoint: GET /gmsserver/info

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSERVER_INFO
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchestrator_server():
    """
    Returns orchestrator server information such as hostname, up time, version, dbHelth, message etc...

    Endpoint: GET /gmsserver/ping

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMSSERVER_PING
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

