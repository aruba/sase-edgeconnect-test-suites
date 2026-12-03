"""
REST API functions for rbaclegacyapi

This module provides functions to interact with the Rbaclegacyapi REST API endpoints.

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


def get_all_list_legacy():
    """
    Get list of all legacy APIs

    Endpoint: GET /rbac/legacyApi

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_LEGACYAPI
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_legacy_api(new_method, new_path, old_method, pattern, params, body):
    """
    Add new legacy API

    Endpoint: POST /rbac/legacyApi

    Parameters:
        new_method (string, required): New HTTP method
        new_path (string, required): New API path
        old_method (string, required): Old HTTP method
        pattern (string, required): URL pattern
        params (string, required): Query parameters
        body (string, required): Request body

    Request Body Schema:
        {
            "newMethod": string (required),
            "newPath": string (required),
            "oldMethod": string (required),
            "pattern": string (required),
            "params": string (required),
            "body": string (required)
        }

    Example:
        add_legacy_api(
            new_method="POST",
            new_path="/api/v2/resource",
            old_method="GET",
            pattern="/legacy/resource",
            params="id={id}",
            body="{}"
        )

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_LEGACYAPI
    
    data = {
        "newMethod": new_method,
        "newPath": new_path,
        "oldMethod": old_method,
        "pattern": pattern,
        "params": params,
        "body": body
    }
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_legacy_api(id, newMethod, newPath, oldMethod, pattern, params, body):
    """
    Update legacy API

    Endpoint: PUT /rbac/legacyApi

    Parameters:
        id (string, required): id
        newMethod (string, required): New method
        newPath (string, required): New path 
        oldMethod (string, required): Old method
        pattern (string, required): Regular expression pattern of old path
        params (string, required): Path parameters and its index in url path
        body (string, required): Whether it has old name of nePks list

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_LEGACYAPI
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if newMethod is not None:
        data["newMethod"] = newMethod
    if newPath is not None:
        data["newPath"] = newPath
    if oldMethod is not None:
        data["oldMethod"] = oldMethod
    if pattern is not None:
        data["pattern"] = pattern
    if params is not None:
        data["params"] = params
    if body is not None:
        data["body"] = body

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_legacy_api(id):
    """
    Delete legacy API

    Endpoint: DELETE /rbac/legacyApi

    Parameters:
        id (string, required): id

    Returns:
        Response data and status code
    """
    url = GmsRestURL.RBAC_LEGACYAPI
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
