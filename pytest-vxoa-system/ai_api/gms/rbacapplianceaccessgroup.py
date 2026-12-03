"""
REST API functions for rbacapplianceaccessgroup

This module provides functions to interact with the Rbacapplianceaccessgroup REST API endpoints.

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


def get_all_appliance_access(applianceAccessTypeName=None, assigned=None):
    """
    Get all appliance access groups / assets

    Endpoint: GET /rbac/asset

    Parameters:
        applianceAccessTypeName (string, optional): appliance access group/asset name
        assigned (boolean, optional): To get assigned appliance access group / asset provide assigned = true; Otherwise it will return list of all appliance access groups / assets

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ASSET
    query_params = []
    if applianceAccessTypeName is not None:
        query_params.append(f"applianceAccessTypeName={applianceAccessTypeName}")
    if assigned is not None:
        query_params.append(f"assigned={assigned}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_update_appliance(applianceGroups, applianceRegions):
    """
    Create or update appliance access group / asset.

    Endpoint: POST /rbac/asset

    Parameters:
        applianceGroups (array, required): list of accessible Group_Ids
        applianceRegions (array, required): list of accessible Region_Ids

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ASSET
    data = {}
    if applianceGroups is not None:
        data["applianceGroups"] = applianceGroups
    if applianceRegions is not None:
        data["applianceRegions"] = applianceRegions

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_appliance_access(applianceAccessTypeName):
    """
    Delete appliance access group / asset by name

    Endpoint: DELETE /rbac/asset

    Parameters:
        applianceAccessTypeName (string, required): appliance access group/asset name

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ASSET
    query_params = []
    if applianceAccessTypeName is not None:
        query_params.append(f"applianceAccessTypeName={applianceAccessTypeName}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def create_update_appliance_simple(applianceAccessGroupName, applianceGroups, applianceRegions):
    """
    Convenience wrapper for add_update_appliance with individual parameters
    
    Constructs the proper applianceAccessGroupName structure and calls add_update_appliance.
    Uses schema: applianceAccess
    
    Parameters:
        applianceAccessGroupName (str, required): Key for the applianceAccess entry
        applianceGroups (list, required): list of accessible Group_Ids
        applianceRegions (list, required): list of accessible Region_Ids
    
    Returns:
        Response data and status code
    
    Example:
        create_update_appliance_simple("applianceAccessGroupName_value", [], [])
    """
    # Construct the nested data structure
    entry_data = {
        "applianceGroups": applianceGroups,
        "applianceRegions": applianceRegions,
    }

    # Construct the map with the key
    data_map = {applianceAccessGroupName: entry_data}

    return add_update_appliance(data_map)
