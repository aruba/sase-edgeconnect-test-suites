"""
REST API functions for debugfiles

This module provides functions to interact with the Debugfiles REST API endpoints.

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


def add_cancel_download():
    """
    Cancel download the file

    Cancel download the file

    Endpoint: POST /debugFiles/cancel

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DEBUGFILES_CANCEL
    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_orchestrator_appliance(nePk=None, fileName=None, group=None, local_filename=None):
    """
    Delete the Orchestrator or appliance debug file

    Endpoint: POST /debugFiles/delete

    Parameters:
        nePk (string, optional): Leave this empty to indicate Orchestrator, otherwise provide the nePk of the appliance's device key assigned by Orchestrator, e.g. '0.NE'.
        fileName (string, optional): For Orchestrator only: the name of the Orchestrator file to delete
        group (string, optional): For appliance only: the group of the appliance file to delete
        local_filename (string, optional): For appliance only: the name of the appliance file to delete

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DEBUGFILES_DELETE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if fileName is not None:
        data["fileName"] = fileName
    if group is not None:
        data["group"] = group
    if local_filename is not None:
        data["local_filename"] = local_filename

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_proxy_config():
    """
    Get the proxy config settings

    Return data is an object, the keys contains 'proxyHost', 'proxyPassword', 'proxyPort', 'proxyUser' and 'useProxy'

    Endpoint: GET /debugFiles/proxyConfig 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DEBUGFILES_PROXYCONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_proxy_config(proxyHost, proxyPassword, proxyPort, proxyUser, useProxy):
    """
    Set the proxy config settings

    Set the proxy config settings

    Endpoint: POST /debugFiles/proxyConfig 

    Parameters:
        proxyHost (string, required): The host of the proxy
        proxyPassword (string, required): The password
        proxyPort (integer, required): The port of the proxy
        proxyUser (string, required): The user name
        useProxy (boolean, required): Use the proxy or not

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DEBUGFILES_PROXYCONFIG
    data = {}
    if proxyHost is not None:
        data["proxyHost"] = proxyHost
    if proxyPassword is not None:
        data["proxyPassword"] = proxyPassword
    if proxyPort is not None:
        data["proxyPort"] = proxyPort
    if proxyUser is not None:
        data["proxyUser"] = proxyUser
    if useProxy is not None:
        data["useProxy"] = useProxy

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_debug_files(nePk):
    """
    Get the debug files

    Endpoint: GET /debugFiles

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.DEBUGFILES
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
