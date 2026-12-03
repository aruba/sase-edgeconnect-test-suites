"""
REST API functions for apikey

This module provides functions to interact with the Apikey REST API endpoints.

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


def get_all_list_api(name=None):
    """
    Get list of all API keys

    Endpoint: GET /apiKey

    Parameters:
        name (string, optional): name

    Returns:
        Response data and status code
    """
    url = GmsRestURL.API_KEY
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_new_api(name, permission, active, expiration, description=None, ipList=None, rbacRoles=None, applianceAccessGroup=None):
    """
    Add new API key

    Endpoint: POST /apiKey

    Parameters:
        name (string, required): API Key Name
        permission (string, required): "net_read_write" or "net_read"
        active (boolean, required): Active/inactive status
        expiration (integer, required): UNIX timestamp for expiration
        description (string, optional): Description of API key
        ipList (list, optional): Array of allowed IP addresses
        rbacRoles (list, optional): RBAC roles for the API key
        applianceAccessGroup (string, optional): Appliance access group

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
        
    Example:
        >>> add_new_api(
        ...     name="MyAPIKey",
        ...     permission="net_read_write",
        ...     active=True,
        ...     expiration=1893456000,
        ...     description="Test API Key",
        ...     ipList=["<redacted-ip>/24"]
        ... )
    """
    url = GmsRestURL.API_KEY
    
    data = {
        "name": name,
        "permission": permission,
        "active": active,
        "expiration": expiration
    }
    
    if description is not None:
        data["description"] = description
    if ipList is not None:
        data["ipList"] = ipList
    if rbacRoles is not None:
        data["rbacRoles"] = rbacRoles
    if applianceAccessGroup is not None:
        data["applianceAccessGroup"] = applianceAccessGroup
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_api_key(name):
    """
    Delete API key entry

    Endpoint: DELETE /apiKey

    Parameters:
        name (string, required): name

    Returns:
        Response data and status code
    """
    url = GmsRestURL.API_KEY
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def update_api_key(name, active, expiration, name, permission, description=None, ipList=None, rbacRoles=None, applianceAccessGroup=None):
    """
    Update API key entry

    Endpoint: PUT /apiKey

    Parameters:
        name (string, required): name
        active (boolean, required): Whether or not API key is active or inactive. Inactive keys cannot be used to make requests.
        description (string, optional): Description of API key
        expiration (integer, required): API key's expiration (UNIX timestamp). Key will automatically become inactive on expiration date.
        ipList (array, optional): List of IPs allowed to make requests using the API key. Leave blank to allow all IPs
        name (string, required): API Key Name
        permission (string, required): API key's admin privileges. Can be net_read_write (R/W) or net_read (Read-Only)
        rbacRoles (string, optional): RBAC roles
        applianceAccessGroup (string, optional): Appliance access group

    Returns:
        Response data and status code
    """
    url = GmsRestURL.API_KEY
    query_params = []
    if name is not None:
        query_params.append(f"name={name}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if active is not None:
        data["active"] = active
    if description is not None:
        data["description"] = description
    if expiration is not None:
        data["expiration"] = expiration
    if ipList is not None:
        data["ipList"] = ipList
    if name is not None:
        data["name"] = name
    if permission is not None:
        data["permission"] = permission
    if rbacRoles is not None:
        data["rbacRoles"] = rbacRoles
    if applianceAccessGroup is not None:
        data["applianceAccessGroup"] = applianceAccessGroup

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
