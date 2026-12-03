"""
REST API functions for statsretention

This module provides functions to interact with the Statsretention REST API endpoints.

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


def get_approximate_disk(applianceCount, numberOfSegments, numberOfTunnels=None, numberOfOverlays=None):
    """
    Get Approximate Disk Space for stats.

    Endpoint: GET /gms/stats/approximateDiskSpace

    Parameters:
        applianceCount (string, required): Appliance count
        numberOfSegments (integer, required): DDoS Segments count
        numberOfTunnels (integer, optional): Number Of Tunnels
        numberOfOverlays (integer, optional): Number Of Overlays

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_APPROXIMATEDISKSPACE
    query_params = []
    if applianceCount is not None:
        query_params.append(f"applianceCount={applianceCount}")
    if numberOfSegments is not None:
        query_params.append(f"numberOfSegments={numberOfSegments}")
    if numberOfTunnels is not None:
        query_params.append(f"numberOfTunnels={numberOfTunnels}")
    if numberOfOverlays is not None:
        query_params.append(f"numberOfOverlays={numberOfOverlays}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def set_stats_collection_enable(statType, isEnabled):
    """
    Enable/Disable Stats collection for Statistics

    Endpoint: PUT /gms/stats/collection

    Parameters:
        statType (string, required): Statistics name
        isEnabled (boolean, required): Enable/Disable Stats collection for Statistics

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_COLLECTION
    query_params = []
    if statType is not None:
        query_params.append(f"statType={statType}")
    if isEnabled is not None:
        query_params.append(f"isEnabled={isEnabled}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = putGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def is_stats_collection_enabled():
    """
    Get Stats collection Enable/Disable info.

    Endpoint: GET /gms/stats/collection

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_COLLECTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_non_statistics(statType, partitionDuration=None, retention=None):
    """
    Update Non Statistics Retention details

    Endpoint: PUT /gms/stats/nonStatsTable/retention

    Parameters:
        statType (string, required): Statistics name
        partitionDuration (integer, optional): Database partitions duration/size
        retention (integer, optional): Data retention is seconds

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_NONSTATSTABLE_RETENTIONT
    query_params = []
    if statType is not None:
        query_params.append(f"statType={statType}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if partitionDuration is not None:
        data["partitionDuration"] = partitionDuration
    if retention is not None:
        data["retention"] = retention

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_non_statistics():
    """
    Get all Non Statistics Retention details.

    Endpoint: GET /gms/stats/nonStatsTable/retention

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_NONSTATSTABLE_RETENTIONT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_statistics_retention(retention_info):
    """
    Update Statistics Retention details

    Endpoint: PUT /gms/stats/retention

    Parameters:
        retention_info (list): Array of retention information objects

    Request Body Schema:
        Array of objects containing retention details
        [
            {
                \"statType\": string,
                \"partitionDuration\": integer,
                \"retention\": integer,
                ... (other retention fields)
            }
        ]

    Example:
        update_statistics_retention([
            {
                \"statType\": \"flowStats\",
                \"partitionDuration\": 86400,
                \"retention\": 2592000
            }
        ])

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_RETENTION
    response = putGmsRestSession(url, retention_info)
    
    # Validate response
    return response
def get_all_statistics_retention():
    """
    Get all Statistics Retention details.

    Endpoint: GET /gms/stats/retention

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_RETENTION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_orchestrator_stats():
    """
    Returns Orchestrator Stats Retention notification boolean flag value

    Endpoint: GET /gms/stats/statsRetentionNotification

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_STATSRETENTIONNOTIFICATION
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_orchestrator_stats(isDismissed=None, userName=None):
    """
    Update Orchestrator Stats Retention notification boolean flag value

    Endpoint: POST /gms/stats/statsRetentionNotification

    Parameters:
        isDismissed (boolean, optional): Stats Retention Notification Info notify flag
        userName (string, optional): Orchestrator User Name

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_STATS_STATSRETENTIONNOTIFICATION
    data = {}
    if isDismissed is not None:
        data["isDismissed"] = isDismissed
    if userName is not None:
        data["userName"] = userName

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
