"""
REST API functions for loopbackorch

This module provides functions to interact with the Loopbackorch REST API endpoints.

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


def get_loopback_orchestration():
    """
    Get loopback orchestration setting

    Endpoint: GET /loopbackOrch

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LOOPBACK_ORCH
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_loopback_orchestration(ipv4=None, ipv6=None, regionSettings=None):
    """
    Set loopback orchestration setting

    Endpoint: POST /loopbackOrch

    Parameters:
        ipv4 (object, optional)
        ipv6 (object, optional)
        regionSettings (string, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LOOPBACK_ORCH
    data = {}
    if ipv4 is not None:
        data["ipv4"] = ipv4
    if ipv6 is not None:
        data["ipv6"] = ipv6
    if regionSettings is not None:
        data["regionSettings"] = regionSettings

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_loopback_pool():
    """
    Get loopback pool allocation info

    Endpoint: GET /loopbackOrch/pool

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LOOPBACKORCH_POOL
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_loopback_pool(seg):
    """
    Get loopback pool history by segment

    Endpoint: GET /loopbackOrch/pool/history

    Parameters:
        seg (number, required): Segment ID

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LOOPBACKORCH_POOL_HISTORY
    query_params = []
    if seg is not None:
        query_params.append(f"seg={seg}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def delete_reclaim_deleted(seg, reg, subnet):
    """
    Reclaim all deleted ip addresses or Reclaim deleted ip address by id

    Endpoint: DELETE /loopbackOrch/pool/reclaimBySegRegSubnet

    Parameters:
        seg (number, required): segment id
        reg (number, required): region id
        subnet (string, required): subnet pool ip

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LOOPBACKORCH_POOL_RECLAIM
    query_params = []
    if seg is not None:
        query_params.append(f"seg={seg}")
    if reg is not None:
        query_params.append(f"reg={reg}")
    if subnet is not None:
        query_params.append(f"subnet={subnet}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
def delete_reclaim_deleted(segId):
    """
    Reclaim deleted ip addresses by Segment ID

    Endpoint: DELETE /loopbackOrch/pool/reclaimBySeg

    Parameters:
        segId (number, required): segment id

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LOOPBACKORCH_POOL_RECLAIMBYSEG
    query_params = []
    if segId is not None:
        query_params.append(f"segId={segId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_reclaim_deleted(seg, reg, subnet):
    """
    Reclaim deleted ip addresses by Segment ID, Region ID and Subnet Pool

    Endpoint: DELETE /loopbackOrch/pool/reclaimBySegRegSubnet

    Parameters:
        seg (number, required): segment id
        reg (number, required): region id
        subnet (string, required): subnet pool ip

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.LOOPBACKORCH_POOL_RECLAIMBYSEGREGSUBNET
    query_params = []
    if seg is not None:
        query_params.append(f"seg={seg}")
    if reg is not None:
        query_params.append(f"reg={reg}")
    if subnet is not None:
        query_params.append(f"subnet={subnet}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response



# Convenience wrapper functions


def modify_loopback_orchestration_simple(segment Id, ipv4=None, ipv6=None, regionSettings=None):
    """
    Convenience wrapper for update_loopback_orchestration with individual parameters
    
    Constructs the proper segment Id structure and calls update_loopback_orchestration.
    Uses schema: segments
    
    Parameters:
        segment Id (str, required): Key for the segments entry
        ipv4 (str, optional):  (Schema: addressFamily)
        ipv6 (str, optional):  (Schema: addressFamily)
        regionSettings (str, optional): 
    
    Returns:
        Response data and status code
    
    Example:
        modify_loopback_orchestration_simple("segment Id_value", "ipv4_value", "ipv6_value", "regionSettings_value")
    """
    # Construct the nested data structure
    entry_data = {
    }

    # Add optional fields if provided
    if ipv4 is not None:
        entry_data["ipv4"] = ipv4
    if ipv6 is not None:
        entry_data["ipv6"] = ipv6
    if regionSettings is not None:
        entry_data["regionSettings"] = regionSettings

    # Construct the map with the key
    data_map = {segment Id: entry_data}

    return update_loopback_orchestration(data_map)
