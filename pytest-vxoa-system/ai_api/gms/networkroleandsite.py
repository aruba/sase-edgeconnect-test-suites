"""
REST API functions for networkroleandsite

This module provides functions to interact with the Networkroleandsite REST API endpoints.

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


def get_to_or_change_network_role_hub_spoke_for_appliances_status(nePk):
    """
    To verify or change a Network Role (hub / spoke) for appliances

    Endpoint: GET /appliance/networkRoleAndSite

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, e.g. '0.NE'.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_NETWORKROLEANDSITE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_verify_change(nePk, id, networkRole, site, sitePriority):
    """
    To verify or change a Network Role (hub / spoke) for appliances and to assign them to a site

    Endpoint: POST /appliance/networkRoleAndSite

    Parameters:
        nePk (string, required): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        id (string, required)
        networkRole (integer, required)
        site (string, required)
        sitePriority (integer, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.APPLIANCE_NETWORKROLEANDSITE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if id is not None:
        data["id"] = id
    if networkRole is not None:
        data["networkRole"] = networkRole
    if site is not None:
        data["site"] = site
    if sitePriority is not None:
        data["sitePriority"] = sitePriority

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
