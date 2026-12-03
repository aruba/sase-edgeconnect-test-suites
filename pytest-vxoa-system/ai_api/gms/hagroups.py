"""
REST API functions for hagroups

This module provides functions to interact with the Hagroups REST API endpoints.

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

    Endpoint: GET /haGroups

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.HAGROUPS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_appliances_paired(appliances, mask, subnet, vlanStart):
    """
    Modify appliances paired in a HA configuration

    Endpoint: POST /haGroups

    Parameters:
        appliances (array, required): Appliance pair
        mask (number, required): Mask value to be assigned to internal HA VLAN interfaces. This value will be used to carve out smaller ip blocks from above larger subnet, default is 30
        subnet (string, required): Subnet to be used to allocate IPs to internal HA VLAN interfaces, default is <redacted-ip>/24.
        vlanStart (number, required): Starting VLAN id value to be assigned to internal HA VLAN interfaces. Will increment by 1 for multiple VLAN interfaces, default start value is 100

    Returns:
        Response data and status code
    """
    url = GmsRestURL.HAGROUPS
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
def modify_appliances_paired_simple(indexNumber, appliances, mask, subnet, vlanStart):
    """
    Convenience wrapper for update_appliances_paired with individual parameters
    
    Constructs the proper indexNumber structure and calls update_appliances_paired.
    Uses schema: HaGroup
    
    Parameters:
        indexNumber (str, required): Key for the HaGroup entry
        appliances (list, required): Appliance pair
        mask (float, required): Mask value to be assigned to internal HA VLAN interfaces. This value will be used to carve out smaller ip blocks from above larger subnet, default is 30
        subnet (str, required): Subnet to be used to allocate IPs to internal HA VLAN interfaces, default is <redacted-ip>/24.
        vlanStart (float, required): Starting VLAN id value to be assigned to internal HA VLAN interfaces. Will increment by 1 for multiple VLAN interfaces, default start value is 100
    
    Returns:
        Response data and status code
    
    Example:
        modify_appliances_paired_simple("indexNumber_value", [], "mask_value", "subnet_value")
    """
    # Construct the nested data structure
    entry_data = {
        "appliances": appliances,
        "mask": mask,
        "subnet": subnet,
        "vlanStart": vlanStart,
    }

    # Construct the map with the key
    data_map = {indexNumber: entry_data}

    return update_appliances_paired(data_map)
