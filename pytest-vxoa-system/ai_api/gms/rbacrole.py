"""
REST API functions for rbacrole

This module provides functions to interact with the Rbacrole REST API endpoints.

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


def get_all_roles(menuTypeName=None):
    """
    Get all roles.

    Endpoint: GET /rbac/role

    Parameters:
        menuTypeName (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ROLE
    query_params = []
    if menuTypeName is not None:
        query_params.append(f"menuTypeName={menuTypeName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_role_update(menuTypeItems, net_read):
    """
    Create role or Update existing role.

    Endpoint: POST /rbac/role

    Parameters:
        menuTypeItems (array, required): It should contain at least one menuId. It should not be empty or null
        net_read (boolean, required): assign true value to grant read-write level access

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ROLE
    data = {}
    if menuTypeItems is not None:
        data["menuTypeItems"] = menuTypeItems
    if net_read is not None:
        data["net_read"] = net_read

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_role_name(menuTypeName):
    """
    Delete role By name. If role is assigned to one or more users then API will return HTTP 423

    Endpoint: DELETE /rbac/role

    Parameters:
        menuTypeName (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ROLE
    query_params = []
    if menuTypeName is not None:
        query_params.append(f"menuTypeName={menuTypeName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_all_list_accessible():
    """
    Get list of accessible menus

    It will return no data if user is not customized

    Endpoint: GET /rbac/role/menuAssigned

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ROLE_MENUASSIGNED
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response



# Convenience wrapper functions


def create_role_update_simple(menuTypeName, menuTypeItems, net_read):
    """
    Convenience wrapper for add_role_update with individual parameters
    
    Constructs the proper menuTypeName structure and calls add_role_update.
    Uses schema: Role
    
    Parameters:
        menuTypeName (str, required): Key for the Role entry
        menuTypeItems (list, required): It should contain at least one menuId. It should not be empty or null
        net_read (bool, required): assign true value to grant read-write level access
    
    Returns:
        Response data and status code
    
    Example:
        create_role_update_simple("menuTypeName_value", [], True)
    """
    # Construct the nested data structure
    entry_data = {
        "menuTypeItems": menuTypeItems,
        "net_read": net_read,
    }

    # Construct the map with the key
    data_map = {menuTypeName: entry_data}

    return add_role_update(data_map)
