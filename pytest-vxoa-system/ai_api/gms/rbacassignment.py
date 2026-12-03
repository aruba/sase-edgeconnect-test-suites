"""
REST API functions for rbacassignment

This module provides functions to interact with the Rbacassignment REST API endpoints.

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


def delete_rbacassignment_username(username):
    """
    Delete rbacAssignment by username

    Endpoint: DELETE /rbac/assignment

    Parameters:
        username (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ASSIGNMENT
    query_params = []
    if username is not None:
        query_params.append(f"username={username}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def get_rbacassignment_username(username=None):
    """
    Get rbacAssignment by username

    Endpoint: GET /rbac/assignment

    Parameters:
        username (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ASSIGNMENT
    query_params = []
    if username is not None:
        query_params.append(f"username={username}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_update_rbacassignment(username, asset=None, roles=None):
    """
    Create or update rbacAssignment.

    Endpoint: POST /rbac/assignment

    Parameters:
        asset (string, optional): appliance access group / asset name. Required if roles value is not provided
        roles (string, optional): Comma separated list of roles. Required if asset value is not provided
        username (string, required): username

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_ASSIGNMENT
    data = {}
    if asset is not None:
        data["asset"] = asset
    if roles is not None:
        data["roles"] = roles
    if username is not None:
        data["username"] = username

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
