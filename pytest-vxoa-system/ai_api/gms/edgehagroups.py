"""
REST API functions for edgehagroups

This module provides functions to interact with the Edgehagroups REST API endpoints.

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


def get_collection_appliances():
    """
    Returns a collection of appliances paired in a HA configuration

    Endpoint: GET /edge-ha/groups

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.EDGE_HA_GROUPS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_edgeha_appliance(appliances, mask, subnet, vlanStart):
    """
    Create an EdgeHA appliance paired

    Endpoint: POST /edge-ha/groups

    Parameters:
        appliances (array, required): Appliance pair
        mask (number, required): Mask value to be assigned to internal HA VLAN interfaces. This value will be used to carve out smaller ip blocks from above larger subnet, default is 30
        subnet (string, required): Subnet to be used to allocate IPs to internal HA VLAN interfaces, default is <redacted-ip>/24.
        vlanStart (number, required): Starting VLAN id value to be assigned to internal HA VLAN interfaces. Will increment by 1 for multiple VLAN interfaces, default start value is 100

    Returns:
        Response data and status code
    """
    url = GmsRestURL.EDGE_HA_GROUPS
    data = {}
    if appliances is not None:
        data["appliances"] = appliances
    if mask is not None:
        data["mask"] = mask
    if subnet is not None:
        data["subnet"] = subnet
    if vlanStart is not None:
        data["vlanStart"] = vlanStart

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def update_edgeha_pair(id, appliances, mask, subnet, vlanStart):
    """
    Update an existing EdgeHA pair configuration, cannot be use to change appliance in a group

    Endpoint: PUT /edge-ha/groups

    Parameters:
        id (number, required): id of the haGroup
        appliances (array, required): Appliance pair
        mask (number, required): Mask value to be assigned to internal HA VLAN interfaces. This value will be used to carve out smaller ip blocks from above larger subnet, default is 30
        subnet (string, required): Subnet to be used to allocate IPs to internal HA VLAN interfaces, default is <redacted-ip>/24.
        vlanStart (number, required): Starting VLAN id value to be assigned to internal HA VLAN interfaces. Will increment by 1 for multiple VLAN interfaces, default start value is 100

    Returns:
        Response data and status code
    """
    url = GmsRestURL.EDGE_HA_GROUPS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if appliances is not None:
        data["appliances"] = appliances
    if mask is not None:
        data["mask"] = mask
    if subnet is not None:
        data["subnet"] = subnet
    if vlanStart is not None:
        data["vlanStart"] = vlanStart

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def delete_unpair_edgeha(id):
    """
    Unpair an EdgeHA group appliances

    Endpoint: DELETE /edge-ha/groups

    Parameters:
        id (number, required): id of the haGroup

    Returns:
        Response data and status code
    """
    url = GmsRestURL.EDGE_HA_GROUPS
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
